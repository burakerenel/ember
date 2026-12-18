"""Life: the loop that ties body, brain, memory, curriculum and lineage together.

Every heartbeat the individual either acts (awake) or dreams (asleep):

awake   pick a task from its stage, predict the outcome, run it in the sandbox,
        compare (surprise), write the memory instantly, learn a little. This
        is what Ember does on its own when nobody is talking to it.
asleep  three phases: consolidate (important memories into the LoRA adapter,
        plus any language lessons via ``consolidator``), prune (forget what is
        not worth keeping), then rest until sleep pressure has drained.

Sleep follows the two-process model in ``body.py``: bedtime and waking float
from day to day with how tiring the day was, but stay at night on the inner
clock. Waking does not wait for sleep work: if the night's learning is not
finished by morning it carries on in the background.

Age follows the wall clock in ``clock.py`` (slow until 33, faster after) and
nothing ever holds it back. The curriculum stage simply follows the age.
"""
from __future__ import annotations

import json
import logging
import time
from pathlib import Path
from typing import Callable

from .body import Body, circadian_at
from .clock import LifeClock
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
        self.clock = LifeClock(self.dna.born_at, config.seconds_per_day, config.prime_age,
                               config.time_accel, config.max_time_speed)
        self.body = Body(base_bpm=config.base_bpm, sleep_threshold=config.sleep_threshold,
                         wake_threshold=config.wake_threshold, circadian_amp=config.circadian_amp,
                         resilience=self.dna.temperament["resilience"])
        self.memory = MemoryStore(self.cfg.home / f"memory_{self.dna.fingerprint}.sqlite")
        self.sandbox = Sandbox(self.cfg.sandbox_dir, config.command_timeout_s, config.allow_exec)
        self.brain = Brain(seed_from_fingerprint(self.dna.fingerprint)) if Brain else None
        self.rng = self.dna.rng("life")
        # a continued life does not replay missed birthdays
        self.last_birthday = int(self.clock.age()) if dna else 0
        self.nights = 0
        self.learning = False                 # the language model is training right now (tiring)
        self.beats = 0
        self.events: list[dict] = []
        self.listeners: list[Callable[[dict], None]] = []
        # What Ember is doing right now, for the UI: practising, consolidating, pruning, sleeping.
        self.activity = "awake"
        self.activity_detail = ""
        self.sleep_phase: str | None = None   # consolidate -> prune -> rest
        self.busy = False                     # someone is talking to it: no self-practice
        self._dreamed = False
        # Optional sleep hooks (the web server wires language learning in here).
        # consolidator() is called every asleep beat until it returns True.
        self.consolidator: Callable[[], bool] | None = None
        self.pruner: Callable[[], int] | None = None

    # --- time -----------------------------------------------------------
    @property
    def age_years(self) -> float:
        return self.clock.age()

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
        # time pressure: once time speeds up after the prime age, it weighs on Ember
        self.body.stress = max(self.body.stress, 0.5 * self.clock.time_pressure())

        whole_age = int(self.age_years)
        if whole_age > self.last_birthday:
            self.last_birthday = whole_age
            self._birthday(whole_age)

        if self.body.asleep:
            self._sleep_work()
        elif self.learning:
            workload = 1.0
        elif self.busy:
            workload = 0.5
        elif self.body.capacity <= 0.0:
            # the day's learning budget is spent: no more practice, just rest awake
            self.activity, self.activity_detail = "awake", ""
        else:
            workload = self._awake_work()

        change = self.body.tick(dt, workload, vitals,
                                dt_days=dt * self.clock.days_per_second(),
                                circadian=circadian_at(self.clock.day_phase()))
        if change == "sleep":
            self._fall_asleep()
        elif change == "wake":
            self._wake_up()
        return self.snapshot()

    def _fall_asleep(self, nap: bool = False) -> None:
        self.nights += 1
        self.sleep_phase, self._dreamed = "consolidate", False
        self.activity, self.activity_detail = "consolidating", ""
        self._emit("sleep", fatigue=round(self.body.fatigue, 3), nap=nap,
                   clock=self.clock_text())

    def _wake_up(self) -> None:
        if self.sleep_phase in ("consolidate", "prune"):
            # morning came first: prune now, unfinished learning goes on in the background
            self.sleep_phase = "prune"
            self._sleep_work()
        self.sleep_phase = None
        self.activity, self.activity_detail = "awake", ""
        self._emit("wake", fatigue=round(self.body.fatigue, 3), clock=self.clock_text())

    def nap(self) -> None:
        """Send Ember to bed now (the "sleep" button)."""
        if not self.body.asleep:
            self.body.asleep = True
            self._fall_asleep(nap=True)

    def clock_text(self) -> str:
        m = int(self.clock.day_phase() * 24 * 60)
        return f"{m // 60:02d}:{m % 60:02d}"

    def settle(self, days: float = 3.0) -> None:
        """Replay the last few Ember days on an ordinary workload so sleep pressure
        matches the inner clock (used when a life is started or continued)."""
        body, step = self.body, 1 / 288          # five Ember minutes
        today = self.clock.day_phase()
        body.fatigue, body.asleep = 0.3, False
        t = -days
        while t < 0:
            phase = (today + t) % 1.0
            body.tick(0.0, 0.0 if body.asleep else 0.75, {}, dt_days=step,
                      circadian=circadian_at(phase))
            t += step
        body.stress = 0.0
        if body.asleep:
            self.sleep_phase, self.activity = "consolidate", "consolidating"

    @property
    def stage(self):
        return stage_for(int(self.age_years))

    def _awake_work(self) -> float:
        stage = self.stage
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
        self.activity, self.activity_detail = "practising", task.command
        self._emit("act", cmd=task.command, exit=res.command.exit_code, outcome=outcome,
                   predicted=round(predicted, 3), importance=imp)
        return 0.5 + 0.5 * max(0.0, -outcome)  # failures are tiring

    def _sleep_work(self) -> None:
        if self.sleep_phase is None:            # asleep without a fresh onset (e.g. tests)
            self.sleep_phase, self._dreamed = "consolidate", False
        if self.sleep_phase == "consolidate":
            self.activity = "consolidating"
            if not self._dreamed:
                mems = self.memory.unconsolidated()
                loss = 0.0
                if mems and self.brain:
                    loss = self.brain.consolidate([(m.content, m.outcome, m.importance) for m in mems])
                    self.memory.mark_consolidated([m.id for m in mems])
                self._emit("dream", consolidated=len(mems), loss=round(loss, 4))
                self._dreamed = True
            if self.consolidator is None or self.consolidator():
                self.sleep_phase, self.activity, self.activity_detail = "prune", "pruning", ""
            return
        if self.sleep_phase == "prune":
            pruned = self.memory.prune(self.cfg.prune_below)
            if self.pruner:
                pruned += self.pruner()
            self._emit("prune", pruned=pruned)
            self.sleep_phase, self.activity, self.activity_detail = "rest", "sleeping", ""
            return
        self.activity = "sleeping"

    def _birthday(self, age: int) -> None:
        """Another year. Age never waits for anything: the stage just follows it."""
        self._emit("birthday", age=age, stage=self.stage.name)

    # --- reporting -------------------------------------------------------
    def snapshot(self) -> dict:
        return {
            "fingerprint": self.dna.fingerprint,
            "generation": self.generation,
            "age_years": round(self.age_years, 4),
            "days_lived": round(self.clock.days_lived(), 2),
            "day_phase": round(self.clock.day_phase(), 4),
            "time_speed": round(self.clock.speed(), 3),
            "stage": self.stage.name,
            "bpm": round(self.body.bpm, 1),
            "fatigue": round(self.body.fatigue, 3),
            "sleep_pressure": round(self.body.fatigue, 3),
            "circadian": round(self.body.circadian, 3),
            "thresholds": [round(x, 3) for x in self.body.thresholds()],
            "capacity": round(self.body.capacity, 3),
            "activity": self.activity,
            "activity_detail": self.activity_detail,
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
