"""DNA: the seed an individual is born with.

The seed is harvested from CPU timing jitter and the birth timestamp, so two
individuals born on the same machine a second apart still differ. From the seed
we derive a *temperament* (stable personality traits) and a *visual genome*
used to draw the nebula face.

In ``dev`` mode the raw seed is stored so a life can be replayed. In ``life``
mode only a one-way fingerprint is kept and the seed itself is discarded, which
makes the individual unrepeatable.
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .genes import complete as complete_genes, draw as draw_genes, mix as mix_genes

TRAITS = ("curiosity", "caution", "patience", "sociability", "resilience")


def harvest_jitter(samples: int = 4096) -> bytes:
    """Collect entropy from the timing jitter of a tight loop.

    The nanosecond deltas between iterations wobble with cache misses,
    interrupts, frequency scaling and thermal state. We hash them together with
    the birth time and a little OS randomness.
    """
    h = hashlib.sha256()
    prev = time.perf_counter_ns()
    acc = 0
    for i in range(samples):
        acc = (acc * 31 + i) & 0xFFFFFFFF  # some work so the loop isn't optimised away
        now = time.perf_counter_ns()
        h.update((now - prev).to_bytes(8, "little", signed=True))
        prev = now
    h.update(time.time_ns().to_bytes(8, "little"))
    h.update(os.urandom(16))
    h.update(acc.to_bytes(4, "little"))
    return h.digest()


@dataclass
class DNA:
    fingerprint: str          # public, one-way id derived from the seed
    born_at: float            # unix time of birth
    temperament: dict         # trait -> 0..1
    genome: list              # 32 floats 0..1, used for appearance
    seed_hex: str | None = None  # only kept in dev mode
    genes: dict = field(default_factory=dict)   # every biological number it lives by (genes.py)

    def __post_init__(self):
        # an older DNA file has no genes yet: they are drawn for it, from its own fingerprint
        self.genes = complete_genes(self.genes, self.rng("genes"))

    @classmethod
    def from_seed(cls, seed: bytes, born_at: float, keep_seed: bool) -> "DNA":
        rng = random.Random(seed)
        temperament = {t: round(rng.random(), 4) for t in TRAITS}
        genome = [rng.random() for _ in range(32)]
        fp = hashlib.sha256(b"ember-fp" + seed).hexdigest()[:16]
        return cls(
            fingerprint=fp,
            born_at=born_at,
            temperament=temperament,
            genome=genome,
            seed_hex=seed.hex() if keep_seed else None,
            genes=draw_genes(rng),
        )

    @classmethod
    def birth(cls, mode: str = "dev", seed: bytes | None = None) -> "DNA":
        born_at = time.time()
        seed = seed or harvest_jitter()
        dna = cls.from_seed(seed, born_at, keep_seed=(mode == "dev"))
        del seed  # in life mode nothing else references it
        return dna

    def rng(self, salt: str = "") -> random.Random:
        """A deterministic RNG for this individual (does not need the raw seed)."""
        return random.Random(f"{self.fingerprint}:{salt}")

    def save(self, path: Path) -> None:
        path.write_text(json.dumps(asdict(self), indent=2))

    @classmethod
    def load(cls, path: Path) -> "DNA":
        return cls(**json.loads(path.read_text()))

    @classmethod
    def combine(cls, a: "DNA", b: "DNA", mode: str = "dev") -> "DNA":
        """Child DNA from two parents: crossover of genome, temperament and genes, plus mutation."""
        seed = harvest_jitter(1024)
        rng = random.Random(seed)
        temperament = {}
        for t in TRAITS:
            v = rng.choice((a.temperament[t], b.temperament[t]))
            temperament[t] = round(min(1.0, max(0.0, v + rng.gauss(0, 0.05))), 4)
        genome = []
        for ga, gb in zip(a.genome, b.genome):
            g = ga if rng.random() < 0.5 else gb
            if rng.random() < 0.1:  # mutation
                g = min(1.0, max(0.0, g + rng.gauss(0, 0.15)))
            genome.append(g)
        fp = hashlib.sha256(b"ember-fp" + seed).hexdigest()[:16]
        return cls(fp, time.time(), temperament, genome, seed.hex() if mode == "dev" else None,
                   mix_genes(a.genes, b.genes, rng))
