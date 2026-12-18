"""Life: the loop that ties body, memory, curriculum and lineage together.

Every heartbeat the individual is either awake or asleep:

awake   being awake builds sleep pressure. What it does while awake (answering,
        practising, feeding, learning a fact) is one state of ``activity.py``,
        never two at once. It never runs commands on its own.
asleep  three states: consolidating (the day's short-term traces in
        ``hippocampus.py`` go into the weights, via ``consolidator``),
        pruning (the traces that are in the weights now are let go), then
        sleeping until sleep pressure has drained.

Sleep follows the two-process model in ``body.py``: bedtime and waking float
from day to day with how tiring the day was, but stay at night on the inner
clock. When the body wants to sleep in the middle of an activity, Ember
finishes that activity first. If the night's learning is not finished by
morning, Ember goes on consolidating awake until it is, then prunes.

Age follows the wall clock in ``clock.py`` (slow until 33, faster after) and
nothing ever holds it back. The curriculum stage simply follows the age.
"""
from __future__ import annotations

import json
import logging
import time
from typing import Callable

from .body import Body, circadian_at
from .clock import LifeClock
from .config import Config
from .curriculum import stage_for
from .dna import DNA
from .lineage import Lineage
from .activity import (AWAKE, CONSOLIDATING, PRUNING, SLEEPING, WORKLOAD, Activity)
from .hippocampus import Hippocampus

log = logging.getLogger("ember")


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
        # short-term memory lives in this process's RAM only (see hippocampus.py)
        self.hippocampus = Hippocampus()
        self.rng = self.dna.rng("life")
        # a continued life does not replay missed birthdays
        self.last_birthday = int(self.clock.age()) if dna else 0
        self.nights = 0
        self.beats = 0
        self.events: list[dict] = []
        self.listeners: list[Callable[[dict], None]] = []
        # What Ember is doing right now: the one state machine (activity.py).
        self.doing = Activity()
        self._dreamed = False
        self._nap = False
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

        state = self.doing.state
        workload = WORKLOAD.get(state, 0.0)

        change = self.body.tick(dt, workload, vitals,
                                dt_days=dt * self.clock.days_per_second(),
                                circadian=circadian_at(self.clock.day_phase()))
        if self.body.asleep and not self.doing.asleep:
            # sleep comes when what it is doing is finished
            if self.doing.enter(CONSOLIDATING):
                self._fall_asleep(nap=self._nap)
        elif change == "wake":
            self._wake_up()
        if self.doing.asleep:
            self._sleep_work()
        return self.snapshot()

    @property
    def activity(self) -> str:
        return self.doing.state

    def _fall_asleep(self, nap: bool = False) -> None:
        self.nights += 1
        self._dreamed, self._nap = False, False
        self._emit("sleep", fatigue=round(self.body.fatigue, 3), nap=nap,
                   clock=self.clock_text())

    def _wake_up(self) -> None:
        """Morning. Unfinished consolidation goes on awake; then pruning."""
        if self.doing.state == SLEEPING:
            self.doing.enter(AWAKE)
        self._emit("wake", fatigue=round(self.body.fatigue, 3), clock=self.clock_text())

    def rouse(self) -> bool:
        """Woken by a message. The traces it had not slept on yet stay for the next
        night. Returns True if it was asleep."""
        if not (self.doing.asleep or self.body.asleep):
            return False
        deep = self.doing.state in (CONSOLIDATING, PRUNING) and self.body.asleep
        self.body.asleep = False
        if self.doing.asleep:
            self.doing.enter(AWAKE)
        # woken from the middle of a dream it is grumpier
        self.body.stress = min(1.0, self.body.stress + (0.3 if deep else 0.15))
        self._emit("woken")
        return True

    def nap(self) -> None:
        """Send Ember to bed (the "sleep" button): it goes once it is free."""
        if not self.body.asleep:
            self.body.asleep, self._nap = True, True
            if self.doing.enter(CONSOLIDATING):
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
        self.doing.reset(CONSOLIDATING if body.asleep else AWAKE)
        self._dreamed = False

    @property
    def stage(self):
        return stage_for(int(self.age_years))

    def _sleep_work(self) -> None:
        state = self.doing.state
        if state == CONSOLIDATING:
            if not self._dreamed:
                self._emit("dream")
                self._dreamed = True
            if self.consolidator is None or self.consolidator():
                self.doing.enter(PRUNING)
            return
        if state == PRUNING:
            pruned = self.pruner() if self.pruner else self.hippocampus.let_go()
            self._emit("prune", pruned=pruned)
            self.doing.enter(SLEEPING if self.body.asleep else AWAKE)
            return
        if state == SLEEPING and not self.body.asleep:
            self.doing.enter(AWAKE)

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
            "activity": self.doing.state,
            "activity_detail": self.doing.detail,
            "stress": round(self.body.stress, 3),
            "asleep": self.body.asleep,
            "short_term": len(self.hippocampus),
            "vitals": self.body.last_vitals,
        }

    def run(self, beats: int | None = None, realtime: bool = True) -> None:
        n = 0
        while beats is None or n < beats:
            snap = self.beat()
            log.debug("%s", snap)
            n += 1
            if realtime:
                time.sleep(self.body.beat_interval)

    def die(self) -> None:
        """End of life: recorded in the family tree."""
        self.lineage.record_death(self.dna.fingerprint)
        self._emit("death")
