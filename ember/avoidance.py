"""Escape and avoidance: what a fly does when something goes badly.

Two layers, both driven by the unease dial through the sense layer, so every
trigger works the same way: bitter knowledge, a strange typing rhythm, a far
more surprising message than usual, a harsh tone.

1. **Startle** (the giant-fibre escape). When one moment's unease drive is
   larger than the gene ``startle``, Ember flinches: any learning that is under
   way stops before the next weight update, so nothing from that step is written
   (``mind.learn`` / ``mind.fit`` check before every optimiser step).

2. **Avoidance.** The concept that caused it is kept in RAM as a vector (the mean
   of its words' input embeddings, read from Ember's own weights) with a
   negative mark as strong as the unease. When curiosity picks what to ask about
   at a meal, a candidate's pull is multiplied by ``1 - repel``, where repel is
   the strongest mark times how close the candidate is to it (cosine). Marks fade
   with the gene ``avoid_half`` (seconds). The same thing marked again and again
   (``avoid_repeat`` times) becomes lasting: in sleep the question about it is
   trained to be less likely (an unlikelihood step, ``mind.avoid``), so Ember's
   own questions stop going there. Nothing is written to disk.
"""
from __future__ import annotations

import math
import time
from dataclasses import dataclass, field


@dataclass
class Mark:
    vec: list[float]
    strength: float
    at: float
    text: str
    count: int = 1
    lasting: bool = False


def cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a)) or 1.0
    nb = math.sqrt(sum(y * y for y in b)) or 1.0
    return dot / (na * nb)


@dataclass
class Avoidance:
    genes: dict
    marks: list[Mark] = field(default_factory=list)

    def level(self, m: Mark, now: float | None = None) -> float:
        now = time.time() if now is None else now
        return m.strength * 0.5 ** ((now - m.at) / self.genes["avoid_half"])

    def mark(self, vec: list[float] | None, strength: float, text: str) -> Mark | None:
        if vec is None or strength <= 0:
            return None
        now = time.time()
        self.marks = [m for m in self.marks if self.level(m, now) > 0.01 or (m.count >= self.repeat and not m.lasting)]
        for m in self.marks:
            if cosine(m.vec, vec) > 0.9:          # the same thing again
                m.strength = min(1.0, self.level(m, now) + strength)
                m.at, m.count = now, m.count + 1
                return m
        m = Mark(vec, min(1.0, strength), now, text[:80])
        self.marks.append(m)
        return m

    @property
    def repeat(self) -> int:
        return max(2, round(self.genes["avoid_repeat"]))

    def repel(self, vec: list[float] | None) -> float:
        if vec is None or not self.marks:
            return 0.0
        now = time.time()
        return max((self.level(m, now) * max(0.0, cosine(m.vec, vec)) for m in self.marks), default=0.0)

    def to_settle(self) -> list[Mark]:
        """Marks repeated enough to be trained in tonight (each once)."""
        return [m for m in self.marks if m.count >= self.repeat and not m.lasting]

    def snapshot(self) -> list[dict]:
        now = time.time()
        return [{"text": m.text, "level": round(self.level(m, now), 3), "count": m.count, "lasting": m.lasting}
                for m in self.marks if self.level(m, now) > 0.01 or m.lasting]


class Either:
    """Stop when any of these events is set (a message, a startle)."""
    def __init__(self, *events):
        self.events = events

    def is_set(self) -> bool:
        return any(e.is_set() for e in self.events)
