"""Feeding: Ember asks its own questions.

A fruit fly does not wait to be fed; it goes looking for food. Ember's version
of that is asking. Hunger is a drive in its body (``Body.hunger``): it builds
with time and effort, slower in sleep, at a rate that is a gene. The hungrier it
is, the likelier it goes looking (``wants_food``); a question that gets an answer
fills it. When it eats, it goes over what it knows, asks one question and learns
from the answer. Nothing in this is a fixed question list, a template or a prompt
written for it:

1. **Where it is least sure.** It scores a handful of things (today's short-term
   traces, its age's lessons) by its own surprise: the language
   model's loss on the answer. The one with the highest loss is the concept it
   is hungry for.
2. **Its own question, in its own words.** It takes the word of that concept it
   is least sure of (again its own surprise, no word list)
   and lets its own weights continue it as a question, the way it has heard
   questions being asked. The form comes from imitation: in its lessons it
   also overhears whole exchanges (``overheard``), so it learns the asking side
   of a conversation as well as the answering side. Early questions are odd;
   they get better with age.
3. **The parent only answers.** The parent model answers the question plainly
   for a child of that age. The question and the answer become a lesson and
   are trained into the weights at once.
4. **The reward is measured, never judged.** Ember's surprise on the concept is
   measured again. If it is now more sure, the question was a good one and the
   asking itself is reinforced, so over time it learns to ask questions that
   help it. The parent never grades the question: a parent's reward would
   teach Ember to ask what pleases the parent, which is not curiosity.
"""
from __future__ import annotations

import random
import re
from dataclasses import dataclass

from .remote_tutor import can_answer

FORMAT = ("User", "Assistant")     # the turn labels of the prompt format, not words it hears


def overheard(question: str, answer: str) -> tuple[str, str]:
    """A whole exchange as plain text: Ember learns to ask, not only to answer."""
    return "", f"User: {question}\nAssistant: {answer}"


def seed_word(question: str, answer: str, rng: random.Random, mind=None) -> str:
    """The word of the concept Ember's own weights are least sure of. No word list:
    every word of the concept is scored by the model's surprise at it."""
    words = [w for w in dict.fromkeys(re.findall(r"[^\W\d_]+", f"{question} {answer}")) if w not in FORMAT]
    if not words:
        return "Bu"
    fn = getattr(mind, "surprise", None)
    if fn is not None and getattr(mind, "available", False):
        scored = []
        for w in words:
            try:
                s = fn("User:", f" {w}")
            except Exception:
                s = None
            if s is not None:
                scored.append((s, w))
        if scored:
            return max(scored)[1]
    return rng.choice(words)


def clean_question(seed: str, continuation: str) -> str:
    rest = continuation.split("\n")[0]
    text = seed + ("" if not rest or rest[0] in " ?.,!" else " ") + rest
    for cut in ("Assistant:", "User:"):
        text = text.split(cut)[0]
    text = " ".join(text.split())[:120]
    if "?" in text:
        text = text[: text.index("?") + 1]
    return text.strip()


def wants_food(hunger: float, appetite: float, rng: random.Random) -> bool:
    """Hunger is a drive, not a clock: the hungrier, the likelier it goes looking."""
    return rng.random() < max(0.0, min(1.0, hunger)) ** appetite


@dataclass
class Meal:
    concept: tuple[str, str]
    seed: str
    question: str
    answer: str | None
    before: float
    after: float | None
    rewarded: bool


def feed(mind, tutor, candidates: list[tuple[str, str]], age: float, rng: random.Random,
         train_steps: int = 8, lr: float = 1e-3, on_question=None, stop=None, repel=None,
         margin: float = 0.03) -> Meal | None:
    """One meal: choose, ask, hear the answer, learn, measure. Returns what happened.

    ``stop`` is the turning reflex: once it is set (someone wrote to Ember) the meal
    ends after the step it is on and returns None, and the meal is eaten later."""
    def called() -> bool:
        return stop is not None and stop.is_set()

    if called() or not candidates or not getattr(mind, "available", False):
        return None
    scored = [(mind.loss(q, a), (q, a)) for q, a in candidates]
    scored = [s for s in scored if s[0] is not None]
    if not scored:
        return None
    # curiosity pulls toward what it is least sure of; an avoidance mark pushes it away
    pull = (lambda s: s[0] * (1.0 - repel(*s[1]))) if repel is not None else (lambda s: s[0])
    before, concept = max(scored, key=pull)
    seed = seed_word(*concept, rng, mind)
    question = clean_question(seed, mind.continue_text(f"User: {seed}", max_new_tokens=24))
    if len(question) < 2:
        question = seed + "?"
    if on_question:
        on_question(question)
    answer = tutor.answer(question, age) if tutor is not None and can_answer(tutor) else None
    if called():
        return None
    if not answer:
        return Meal(concept, seed, question, None, before, None, False)

    lesson = [(question, answer), overheard(question, answer)]
    if getattr(mind, "full_train", False):
        mind.fit(lambda: rng.choice(lesson), steps=train_steps, lr=lr, save=False, stop=stop)
    else:
        mind.learn([lesson[0]], epochs=1, lr=lr)
    after = mind.loss(*concept)
    rewarded = after is not None and after < before * (1.0 - margin)
    if rewarded and getattr(mind, "full_train", False) and not called():
        # a good question: reinforce asking it
        mind.fit(lambda: ("", f"User: {question}"), steps=2, lr=lr, save=True)
    elif getattr(mind, "full_train", False):
        mind.save()
    return Meal(concept, seed, question, answer, before, after, rewarded)
