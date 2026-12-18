"""Smell and hearing: what reaches Ember while someone is still typing.

A fly smells food before it lands on it, and it hears a courting male's song by
the gaps between the pulses, not by what the song "says". Ember gets the same
two senses from the typing in the side panel, before anything is sent:

* **Smell** (olfaction). Every so often the unfinished text drifts over. Ember
  does not read it, store it or learn from it: it only measures how close the
  text is to what its own weights already hold, as its surprise at the words
  (``mind.surprise``). Close to what it knows: a strong, familiar scent; far
  from it: a faint one. The scent is ``usual / (usual + surprise)`` raised to
  the gene ``smell_threshold`` (a higher threshold needs a closer scent). A
  scent turns it toward what is coming (octopamine, a little dopamine: the
  wiring genes ``w_scent_*``).

* **Hearing** (audition). The panel sends only the time between keystrokes and
  how long the words are (no keys). Ember learns its parent's typing rhythm, the
  usual gap between keys (the mean and spread of the log gap), slowly, at the
  rate of the gene ``rhythm_adapt``. A burst whose rhythm is far from that
  (much faster, much choppier) is a strange song: ``z / (z + hearing_acuity)``
  of how many spreads it lies away. Longer words than usual are louder. A
  familiar rhythm calms it.

Both go through the one sense layer (``senses.py``) like every other stimulus,
so they habituate, sensitise and learn the same way. The draft itself is gone
as soon as its scent is measured.
"""
from __future__ import annotations

import math


class Antenna:
    def __init__(self, genes: dict, saved: dict | None = None):
        saved = saved or {}
        self.genes = genes
        self.rhythm_mean: float | None = saved.get("rhythm_mean")     # mean log gap (seconds)
        self.rhythm_var: float = float(saved.get("rhythm_var", 0.25))
        self.word_len: float | None = saved.get("word_len")
        self.last: dict = {"scent": 0.0, "strange": 0.0, "familiar": 0.0, "loud": 0.0, "at": 0.0}

    def smell(self, surprise: float | None, usual: float | None) -> float:
        if surprise is None or surprise <= 0:
            return 0.0
        base = usual if usual and usual > 0 else surprise
        closeness = base / (base + surprise)                  # 0.5 = as usual
        return closeness ** self.genes["smell_threshold"]

    def hear(self, gaps: list[float], words: list[int]) -> dict:
        """``gaps`` in seconds between keys; ``words`` the lengths of finished words."""
        g = self.genes
        a = g["rhythm_adapt"]
        logs = [math.log(x) for x in gaps if 0.01 < x < 5.0]
        strange = familiar = loud = 0.0
        if logs:
            m = sum(logs) / len(logs)
            if self.rhythm_mean is None:
                self.rhythm_mean = m
            sd = math.sqrt(max(1e-4, self.rhythm_var))
            z = abs(m - self.rhythm_mean) / sd
            strange = z / (z + g["hearing_acuity"])
            familiar = 1.0 - strange
            for x in logs:                                     # it learns the song as it hears it
                d = x - self.rhythm_mean
                self.rhythm_mean += a * d
                self.rhythm_var = (1 - a) * self.rhythm_var + a * d * d
        if words:
            w = sum(words) / len(words)
            if self.word_len is None:
                self.word_len = w
            loud = max(0.0, (w - self.word_len) / self.word_len)
            loud = loud / (1.0 + loud)
            self.word_len += a * (w - self.word_len)
        return {"strange": strange, "familiar": familiar, "loud": loud}

    def to_json(self) -> dict:
        return {"rhythm_mean": self.rhythm_mean, "rhythm_var": self.rhythm_var, "word_len": self.word_len}
