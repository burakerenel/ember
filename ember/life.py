"""Life: the loop that ties body, brain, memory, curriculum and lineage together.

Every heartbeat the individual either acts (awake) or dreams (asleep):

awake   pick a task from its stage, predict the outcome, run it in the sandbox,
        compare (surprise), write the memory instantly, learn a little.
asleep  consolidate important memories into the LoRA adapter, prune the rest.

Age advances with ``seconds_per_year``. On each birthday the stage exam runs;
passing it unlocks the next stage.
"""
from __future__ import annotations

import json
import logging
import time
from pathlib import Path
from typing import Callable

from .body import Body
from .config import Config
from .curriculum import stage_for
from .dna import DNA
from .lineage import Lineage
from .memory import MemoryStore
from .sandbox import Sandbox

log = logging.getLogger("ember")

try:
    from .brain import Brain, seed_from_fingerprint
except ImportError:  # torch not installed: the individual lives without learning
    Brain = None  # type: ignore


class Life:
    def __init__(self, config: Config, dna: DNA | None = None, parents: list[str] | None = None):
        self.cfg = config
        self.cfg.ensure_dirs()
        self.dna = dna or DNA.birth(config.mode)
        self.dna.save(self.cfg.home / f"dna_{self.dna.fingerprint}.json")
        self.lineage = Lineage(self.cfg.home / "lineage.json")
        self.generation = self.lineage.register(self.dna.fingerprint, self.dna.born_at,
                                                parents, self.dna.temperament)
        self.body = Body(base_bpm=config.base_bpm, sleep_threshold=config.sleep_threshold,
                         wake_threshold=config.wake_threshold,
                         resilience=self.dna.temperament["resilience"])
        self.memory = MemoryStore(self.cfg.home / f"memory_{self.dna.fingerprint}.sqlite")
        self.sandbox = Sandbox(self.cfg.sandbox_dir, config.command_timeout_s, config.allow_exec)
        self.brain = Brain(seed_from_fingerprint(self.dna.fingerprint)) if Brain else None
        self.rng = self.dna.rng("life")
        self.stage_age = 0          # curriculum stage unlocked so far
        self.last_birthday = 0
        self.beats = 0
        self.events: list[dict] = []
        self.listeners: list[Callable[[dict], None]] = []

    # --- time -----------------------------------------------------------
    @property
    def age_years(self) -> float:
        return (time.time() - self.dna.born_at) / self.cfg.seconds_per_year

    def _emit(self, kind: str, **data) -> None:
        ev = {"t": round(time.time(), 3), "beat": self.beats, "kind": kind, **data}
        self.events.append(ev)
        self.events = self.events[-500:]
        with open(self.cfg.home / "life.log.jsonl", "a") as f:
            f.write(json.dumps(ev, ensure_ascii=False) + "\n")
        for fn in self.listeners:
            fn(ev)

    # --- one heartbeat ---------------------------------------------------
    def beat(self, dt: float | None = None, vitals: dict | None = None) -> dict:
        dt = self.body.beat_interval if dt is None else dt
        self.beats += 1
        workload = 0.0

        whole_age = int(self.age_years)
        if whole_age > self.last_birthday:
            self.last_birthday = whole_age
            self._birthday(whole_age)

        if self.body.asleep:
            self._sleep_work()
        else:
            workload = self._awake_work()

        change = self.body.tick(dt, workload, vitals)
        if change:
            self._emit(change, fatigue=round(self.body.fatigue, 3))
        return self.snapshot()

    def _awake_work(self) -> float:
        stage = stage_for(self.stage_age)
        task = self.rng.choice(stage.practice)
        predicted = self.brain.predict(task.command) if self.brain else 0.0
        res = self.sandbox.act(task.command, task.verify)
        outcome = res.outcome
        surprise = abs(outcome - predicted) / 2.0
        relevance = 1.0 if task.goal else 0.5
        imp = self.memory.write("action", task.command, outcome, surprise, relevance,
                                {"exit": res.command.exit_code, "stage": stage.age})
        if self.brain:
            self.brain.learn_online(task.command, outcome)
        self.body.feel(outcome)
        self._emit("act", cmd=task.command, exit=res.command.exit_code, outcome=outcome,
                   predicted=round(predicted, 3), importance=imp)
        return 0.5 + 0.5 * max(0.0, -outcome)  # failures are tiring

    def _sleep_work(self) -> None:
        mems = self.memory.unconsolidated()
        loss = 0.0
        if mems and self.brain:
            loss = self.brain.consolidate([(m.content, m.outcome, m.importance) for m in mems])
            self.memory.mark_consolidated([m.id for m in mems])
        pruned = self.memory.prune(self.cfg.prune_below)
        if mems or pruned:
            self._emit("dream", consolidated=len(mems), pruned=pruned, loss=round(loss, 4))

    def _birthday(self, age: int) -> None:
        stage = stage_for(self.stage_age)
        passed_tasks = sum(1 for t in stage.exam if self.sandbox.act(t.command, t.verify).outcome >= 0)
        score = passed_tasks / len(stage.exam)
        passed = score >= stage.pass_rate
        self.lineage.record_exam(self.dna.fingerprint, age, score, passed)
        if passed:
            self.stage_age += 1
        self._emit("birthday", age=age, exam_score=score, passed=passed,
                   stage=stage_for(self.stage_age).name)

    # --- reporting -------------------------------------------------------
    def snapshot(self) -> dict:
        return {
            "fingerprint": self.dna.fingerprint,
            "generation": self.generation,
            "age_years": round(self.age_years, 2),
            "stage": stage_for(self.stage_age).name,
            "bpm": round(self.body.bpm, 1),
            "fatigue": round(self.body.fatigue, 3),
            "stress": round(self.body.stress, 3),
            "asleep": self.body.asleep,
            "memories": self.memory.count(),
            "vitals": self.body.last_vitals,
        }

    def run(self, beats: int | None = None, realtime: bool = True) -> None:
        n = 0
        while beats is None or n < beats:
            snap = self.beat()
            log.info("%s", snap)
            n += 1
            if realtime:
                time.sleep(self.body.beat_interval)

    def die(self) -> Path | None:
        """End of life: keep only the instinct (LoRA) for the next generation."""
        self.lineage.record_death(self.dna.fingerprint)
        path = None
        if self.brain:
            path = self.cfg.home / f"instinct_{self.dna.fingerprint}.pt"
            self.brain.save_instinct(path)
        self.memory.close()
        self._emit("death", instinct=str(path) if path else None)
        return path
