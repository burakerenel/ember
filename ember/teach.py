"""Teach: turn what the user writes into training pairs for the language model.

There are no hand-written rules here. A small instruct model, the tutor (see
``tutor.py``), reads each message and says what it means: whether it is a
question, whether it gives Ember a name, and which facts it holds (Ember's
name, its father's name, the user's name, anything). Each fact becomes a few
question/answer pairs in the language of the message, and those are trained
into Ember's own weights right away. Nothing the user writes is ever pasted back
into the model's prompt.

If no tutor is available, a message is kept as plain text and learned in the
next sleep. After a few nights the text of plain lessons is pruned and only the
change in the weights remains; facts stay for nightly rehearsal.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Lesson:
    kind: str            # "fact" (learned at once, kept for rehearsal) or "teaching" (plain text, at night)
    prompt: str
    answer: str
    importance: float
    key: str | None = None   # a newer fact with the same key replaces the older one


@dataclass
class Understanding:
    """What the tutor made of one message."""
    is_question: bool = False
    name: str | None = None                      # a new name for Ember, if the message gives one
    lessons: list[Lesson] = field(default_factory=list)
    reply: str | None = None                     # how Ember acknowledges it (in the message's language)
    tone: float | None = None                    # how the message treats Ember, -1..1, as the parent reads it

    @property
    def facts(self) -> list[Lesson]:
        return [l for l in self.lessons if l.kind == "fact"]


def plain(text: str) -> Understanding:
    """No tutor: keep the message as one plain-text lesson for the night."""
    text = text.strip()
    if not text:
        return Understanding()
    return Understanding(lessons=[Lesson("teaching", "", text, min(1.0, 0.4 + len(text) / 400))])


def understand(text: str, tutor=None) -> Understanding:
    text = text.strip()
    if not text:
        return Understanding()
    if tutor is not None and getattr(tutor, "available", False):
        u = tutor.read(text)
        if u is not None:
            return u
    return plain(text)


def format_pair(prompt: str, answer: str) -> tuple[str, str]:
    """Plain format that works for base and instruct models alike."""
    if not prompt:
        return "", answer + "\n"
    return f"User: {prompt}\nAssistant:", f" {answer}\n"


def format_prompt(prompt: str) -> str:
    return f"User: {prompt.strip()}\nAssistant:"
