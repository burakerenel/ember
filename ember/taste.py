"""Taste: every new piece of knowledge is tasted before it is eaten.

A fly tastes food with gustatory receptor neurons on its legs and proboscis:
sweet cells drive it to eat (through dopamine), bitter cells make it hold back.
Ember tastes a new question and answer the same way, before it is trained into
its weights, and everything it measures comes from its own model. Nothing reads
words or rules.

* ``surprise``  how unexpected the answer is to its weights (the loss on it),
                compared with how surprising answers usually are to it.
* ``conviction`` how sure its weights are of their *own* answer to the same
                question (the loss on what they would say), compared with usual.

Then:

* bland   the answer is not news: it already knew it (low surprise).
* sweet   news, and its weights had no firm answer of their own: nourishing,
          something it can really learn.
* bitter  news, but its weights were sure of something else: it contradicts
          what it knows.

Both are saturating: ``x / (1 + x)`` of how much more surprising than usual,
split by conviction. How strongly sweet and bitter move the dials is wiring in
the genes (``w_sweet_*``, ``w_bitter_*``), so one Ember can have a sweet tooth
and another be wary of contradictions, and their children inherit it.
"""
from __future__ import annotations

from dataclasses import dataclass

from .teach import format_prompt


@dataclass
class Taste:
    sweet: float
    bitter: float
    surprise: float
    own: str            # what its weights would have answered


def taste(mind, prompt: str, answer: str, usual: float | None) -> Taste | None:
    loss = getattr(mind, "loss", None)
    gen = getattr(mind, "continue_text", None)
    if loss is None or not prompt or not answer or not getattr(mind, "available", False):
        return None
    s = loss(prompt, answer)
    if s is None:
        return None
    base = usual if usual and usual > 0 else s
    own = ""
    conviction = 0.0
    if gen is not None:
        own = " ".join(gen(format_prompt(prompt), max_new_tokens=24).split())
        s_own = loss(prompt, own) if own else None
        if s_own is not None and own.strip().lower() != answer.strip().lower():
            conviction = max(0.0, min(1.0, (base - s_own) / base))
    news = max(0.0, (s - base) / base)
    x = news / (1.0 + news)
    return Taste(sweet=x * (1.0 - conviction), bitter=x * conviction, surprise=s, own=own)
