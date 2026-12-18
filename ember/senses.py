"""The sense layer: every input reaches the chemical dials the same way.

Nothing here says "a message raises octopamine by 0.35". A moment is described
by what the sense organs report (``FEATURES`` in genes.py):

    touch     someone wrote to it                  words     how much they wrote
    sweet     new knowledge that nourishes         bitter    new knowledge that contradicts it
              (both from taste.py)                 learning  how much less unsure it got
    novelty   how far a message beat its usual surprise
    harsh     how harsh the parent heard it        kind      how kind
    warming   the machine heating up               cooling   the machine cooling off
              (warm and cool cells, from the real CPU or GPU temperature; body.py)

Those numbers go through one receptor layer, a small matrix ``W`` (feature x
dial). Then:

1. **Innate wiring.** At birth ``W`` is the individual's genes (``w_<feature>_<dial>``).
   A child inherits a mix of its parents' wiring with mutation, so the gains
   can evolve.
2. **Body state.** The response is scaled by the body at that moment:
   ``exp(m_fatigue * fatigue + m_hunger * hunger + m_stress * stress)`` per dial,
   with ``m_*`` genes too (a tired fly is harder to rouse, food means more when
   hungry, an anxious one takes bad news harder). The dial's own level also
   matters: the higher it is, the less it can rise (``Chemistry.pulse``).
3. **Habituation.** Each feature that fires gets weaker the next time
   (``habituation_rate``) and recovers with time (``habituation_recovery``). Ten
   messages in a row arouse it less than the first.
4. **Sensitisation.** After a bad moment (unease rising) every response is
   stronger for a while (``sensitisation_gain``, ``sensitisation_half``).
5. **Learning.** ``W`` changes with experience, like the dopamine-gated
   plasticity in a fly's mushroom body: a feature that came shortly before a
   dial moved (an eligibility trace, ``eligibility_half``) is wired a little more
   strongly to that dial (``plasticity``). If messages keep being followed by a
   harsh tone, a message alone starts to make it uneasy. In sleep the learned
   wiring drifts part of the way back toward the innate one
   (``rewiring_per_night``), so one bad day does not rewire it for good.

Everything that changes (W, habituation, sensitisation, traces) is saved with the
body state; it is how the sense layer is now, not something Ember knows.
"""
from __future__ import annotations

import math
import time

from .genes import BODY_STATE, DIALS, FEATURES


class Senses:
    def __init__(self, genes: dict, saved: dict | None = None):
        self.genes = genes
        saved = saved or {}
        self.innate = {d: {f: genes[f"w_{f}_{d}"] for f in FEATURES} for d in DIALS}
        w = saved.get("W") or {}
        self.W = {d: {f: float(w.get(d, {}).get(f, self.innate[d][f])) for f in FEATURES} for d in DIALS}
        self.habit = {f: float((saved.get("habit") or {}).get(f, 0.0)) for f in FEATURES}
        self.trace = {f: float((saved.get("trace") or {}).get(f, 0.0)) for f in FEATURES}
        self.sensitised = float(saved.get("sensitised", 0.0))
        self.at = float(saved.get("at", time.time()))
        self.last: dict | None = None

    # --- time ------------------------------------------------------------------------
    def _fade(self, now: float) -> None:
        dt = max(0.0, now - self.at)
        self.at = now
        g = self.genes
        h = math.exp(-dt * math.log(2) / g["habituation_recovery"])
        e = math.exp(-dt * math.log(2) / g["eligibility_half"])
        for f in FEATURES:
            self.habit[f] *= h
            self.trace[f] *= e
        self.sensitised *= math.exp(-dt * math.log(2) / g["sensitisation_half"])

    # --- one moment ------------------------------------------------------------------
    def feel(self, features: dict, body, chem, now: float | None = None) -> dict:
        """Take one moment's features, move the dials, learn. Returns the drives."""
        now = time.time() if now is None else now
        self._fade(now)
        chem.decay(now)
        g = self.genes
        x = {f: max(0.0, min(1.0, float(features.get(f, 0.0)))) for f in FEATURES}
        felt = {f: x[f] * (1.0 - self.habit[f]) for f in FEATURES}      # habituated
        state = {"fatigue": body.fatigue, "hunger": body.hunger, "stress": body.stress}
        drives = {}
        for d in DIALS:
            raw = sum(self.W[d][f] * felt[f] for f in FEATURES)
            gain = math.exp(sum(g[f"m_{s}_{d}"] * state[s] for s in BODY_STATE))
            if raw > 0:
                gain *= 1.0 + self.sensitised
            drives[d] = raw * gain
        levels = {d: chem.pulse(d, drives[d], now) for d in DIALS}

        # sensitisation: a bad moment makes the next ones count for more
        if drives["unease"] > 0:
            self.sensitised += (1.0 - self.sensitised) * min(1.0, g["sensitisation_gain"] * drives["unease"])
        # plasticity: what came just before this moment now predicts it a little
        eta = g["plasticity"]
        for d in DIALS:
            for f in FEATURES:
                if self.trace[f] > 1e-4 and drives[d] != 0.0:
                    self.W[d][f] = max(-5.0, min(5.0, self.W[d][f] + eta * drives[d] * self.trace[f]))
        # habituation and the eligibility trace of this moment
        for f in FEATURES:
            if x[f] > 0:
                self.habit[f] += (1.0 - self.habit[f]) * g["habituation_rate"] * x[f]
                self.trace[f] = max(self.trace[f], x[f])
        self.last = {"at": now, "features": {f: round(v, 3) for f, v in x.items() if v},
                     "drives": {d: round(v, 3) for d, v in drives.items()},
                     "levels": {d: round(v, 3) for d, v in levels.items()}}
        return drives

    def sleep(self) -> None:
        """A night: learned wiring drifts part of the way back to the innate wiring."""
        r = self.genes["rewiring_per_night"]
        for d in DIALS:
            for f in FEATURES:
                self.W[d][f] += (self.innate[d][f] - self.W[d][f]) * r

    def snapshot(self) -> dict:
        return {"W": {d: {f: round(v, 3) for f, v in row.items()} for d, row in self.W.items()},
                "innate": {d: {f: round(v, 3) for f, v in row.items()} for d, row in self.innate.items()},
                "habituation": {f: round(v, 3) for f, v in self.habit.items()},
                "sensitised": round(self.sensitised, 3), "last": self.last}

    def to_json(self) -> dict:
        return {"W": self.W, "habit": self.habit, "trace": self.trace,
                "sensitised": self.sensitised, "at": self.at}
