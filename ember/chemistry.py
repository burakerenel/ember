"""Ember's chemistry: a few slow dials, modelled on the fruit fly's neuromodulators.

A fly's state outlasts the event that caused it: after a shadow passes over it,
it stays jumpy for a while; a reward keeps it keen. These dials do the same for
Ember. An event pushes a dial up; it then fades slowly (a half-life in real
seconds), and while it is up it colours what Ember does.

* **dopamine**    rises when a question really taught it something (the drop in its
                  own surprise at a meal). Keeps it keen: it practises harder and feels glad.
* **octopamine**  rises when someone touches it, that is, writes to it. Arousal: a
                  faster heart, livelier answers, and it holds sleep off for a while.
* **unease**      a contrary or bad input. The dial and its effects are here (stress,
                  shakier answers); what raises it is still to be decided.

The machinery is innate (this code). What Ember learns is what to do while a dial is up.
"""
from __future__ import annotations

import math
import time

HALF_LIFE = {"dopamine": 180.0, "octopamine": 90.0, "unease": 300.0}   # real seconds
LABELS_TR = {"dopamine": "dopamin", "octopamine": "oktopamin", "unease": "tedirginlik"}


class Chemistry:
    def __init__(self, levels: dict | None = None, at: float | None = None):
        self.levels = {k: 0.0 for k in HALF_LIFE}
        for k, v in (levels or {}).items():
            if k in self.levels:
                self.levels[k] = max(0.0, min(1.0, float(v)))
        self.at = at if at is not None else time.time()
        self.decay()

    def decay(self, now: float | None = None) -> None:
        now = time.time() if now is None else now
        dt = max(0.0, now - self.at)
        self.at = now
        for k, half in HALF_LIFE.items():
            self.levels[k] *= math.exp(-dt * math.log(2) / half)

    def pulse(self, name: str, amount: float, now: float | None = None) -> float:
        """Push a dial up by ``amount`` (it saturates toward 1). Returns the new level."""
        self.decay(now)
        x = self.levels[name]
        self.levels[name] = x + (1.0 - x) * max(0.0, min(1.0, amount))
        return self.levels[name]

    def __getattr__(self, name: str) -> float:
        levels = self.__dict__.get("levels", {})
        if name in levels:
            return levels[name]
        raise AttributeError(name)

    def snapshot(self) -> dict:
        self.decay()
        return {k: round(v, 3) for k, v in self.levels.items()}

    def to_json(self) -> dict:
        return {"levels": dict(self.levels), "at": self.at}
