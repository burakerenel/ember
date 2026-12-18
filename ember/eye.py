"""Vision: a compound eye on the meaning of what it is told.

Ember has no camera. What it can honestly see is how the meaning of the messages
moves. A fly's compound eye is many small eyes (ommatidia), each watching its
own patch of the world and answering to change, not to a picture: a patch that
stays the same is silent, one that changes lights up. Many patches lighting up
hard at once is a looming shadow, and the fly escapes; a slow, steady drift is
something to follow.

* Each message becomes a vector: the mean of its words' input embeddings, read
  from Ember's own weights (``mind.vector``).
* The vector is split into ``ommatidia`` patches (a gene: how many eyes).
* Each patch compares itself with the same patch of the previous message: the
  relative change. It adapts to how much that patch usually changes (at the rate
  ``surprise_adapt``) and has its own sensitivity, drawn once from the
  individual's DNA around 1 with the spread ``eye_spread`` (so every Ember sees
  a little differently). Response ``r = x / (1 + x)``, ``x = sensitivity *
  change / usual``: 0.5 means "as much change as usual".
* ``looming`` = the mean of ``r ** loom_sharpness`` (only strong, simultaneous
  firing adds up), ``drift`` = the rest of the mean response (gentle change).

Both go through the one sense layer: looming is wired to unease and octopamine
(so a sudden change of subject can startle it, ``avoidance.py``), drift to
octopamine and dopamine (curiosity). The vectors are kept in RAM only.
"""
from __future__ import annotations

import math


class Eye:
    def __init__(self, genes: dict, rng):
        self.genes = genes
        self.n = max(1, round(genes["ommatidia"]))
        s = genes["eye_spread"]
        self.sensitivity = [math.exp(rng.gauss(0.0, s)) for _ in range(self.n)]
        self.usual: list[float | None] = [None] * self.n
        self.prev: list[float] | None = None
        self.last = {"facets": [], "looming": 0.0, "drift": 0.0}

    def _patches(self, v: list[float]) -> list[list[float]]:
        n = min(self.n, len(v))
        k, extra = divmod(len(v), n)
        out, i = [], 0
        for j in range(n):
            w = k + (1 if j < extra else 0)
            out.append(v[i:i + w])
            i += w
        return out

    def see(self, vec: list[float] | None) -> dict:
        if not vec:
            return {"looming": 0.0, "drift": 0.0}
        prev, self.prev = self.prev, vec
        if prev is None or len(prev) != len(vec):
            return {"looming": 0.0, "drift": 0.0}
        a = self.genes["surprise_adapt"]
        r = []
        for j, (p, q) in enumerate(zip(self._patches(prev), self._patches(vec))):
            norm = math.sqrt(sum(x * x for x in p)) or 1e-6
            change = math.sqrt(sum((x - y) ** 2 for x, y in zip(p, q))) / norm
            usual = self.usual[j] if self.usual[j] else change or 1e-6
            x = self.sensitivity[j] * change / max(usual, 1e-6)
            r.append(x / (1.0 + x))
            self.usual[j] = (1 - a) * usual + a * change
        mean = sum(r) / len(r)
        looming = sum(v ** self.genes["loom_sharpness"] for v in r) / len(r)
        self.last = {"facets": [round(v, 2) for v in r], "looming": round(looming, 3),
                     "drift": round(max(0.0, mean - looming), 3)}
        return {"looming": looming, "drift": max(0.0, mean - looming)}
