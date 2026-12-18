"""LifeClock: age from the wall clock, with time that speeds up after the prime age.

Age is a pure function of real elapsed time since birth, so two machines with
different CPUs age exactly the same and stay in sync. A slow computer thinks
less per day, it does not live longer.

Until ``prime_age`` (33 by default: the age everyone has in heaven) one Ember
day lasts ``seconds_per_day`` real seconds. After that, time starts to feel
faster, the way it does for people as they get older:

    speed(age) = min(max_speed, 1 + accel * (age - prime_age))

so at 43 a day passes twice as fast, at 53 three times as fast, and so on up to
``max_speed``. The age curve has a closed form, so nothing has to tick to keep
it right, and it survives restarts.
"""
from __future__ import annotations

import math
import time
from dataclasses import dataclass

DAYS_PER_YEAR = 365.0


@dataclass
class LifeClock:
    born_at: float
    seconds_per_day: float = 60.0
    prime_age: float = 33.0
    accel: float = 0.1
    max_speed: float = 10.0
    birth_hour: float = 7.0            # Ember is born in the morning, at 07:00 on its inner clock

    # --- derived constants -------------------------------------------------
    @property
    def seconds_per_year(self) -> float:
        return self.seconds_per_day * DAYS_PER_YEAR

    @property
    def _r0(self) -> float:            # years per real second before the prime age
        return 1.0 / self.seconds_per_year

    @property
    def _e1(self) -> float:            # real seconds until the prime age
        return self.prime_age * self.seconds_per_year

    @property
    def _a2(self) -> float:            # age where speed hits max_speed
        if self.accel <= 0 or self.max_speed <= 1:
            return self.prime_age
        return self.prime_age + (self.max_speed - 1.0) / self.accel

    @property
    def _e2(self) -> float:            # real seconds until max_speed
        if self.accel <= 0 or self.max_speed <= 1:
            return self._e1
        return self._e1 + math.log(self.max_speed) / (self.accel * self._r0)

    # --- the curve -----------------------------------------------------------
    def age_at_elapsed(self, elapsed: float) -> float:
        e = max(0.0, elapsed)
        if e <= self._e1 or self.accel <= 0 or self.max_speed <= 1:
            return e * self._r0  # youth, or no acceleration configured: linear
        if e <= self._e2:
            return self.prime_age + (math.exp(self.accel * self._r0 * (e - self._e1)) - 1.0) / self.accel
        return self._a2 + self.max_speed * self._r0 * (e - self._e2)

    def elapsed_for_age(self, age: float) -> float:
        """Inverse of :meth:`age_at_elapsed` (real seconds needed to reach ``age``)."""
        if age <= self.prime_age or self.accel <= 0 or self.max_speed <= 1:
            return age / self._r0
        if age <= self._a2:
            return self._e1 + math.log(1.0 + self.accel * (age - self.prime_age)) / (self.accel * self._r0)
        return self._e2 + (age - self._a2) / (self.max_speed * self._r0)

    def speed_at_age(self, age: float) -> float:
        """How fast time feels at ``age`` (1.0 = the slow time of youth)."""
        if age <= self.prime_age or self.accel <= 0:
            return 1.0
        return min(self.max_speed, 1.0 + self.accel * (age - self.prime_age))

    # --- now -----------------------------------------------------------------
    def age(self, now: float | None = None) -> float:
        return self.age_at_elapsed((now or time.time()) - self.born_at)

    def speed(self, now: float | None = None) -> float:
        return self.speed_at_age(self.age(now))

    def days_lived(self, now: float | None = None) -> float:
        return self.age(now) * DAYS_PER_YEAR

    def day_phase(self, now: float | None = None) -> float:
        """0..1 position inside the current Ember day (0 = midnight, 0.5 = noon)."""
        return (self.days_lived(now) + self.birth_hour / 24.0) % 1.0

    def days_per_second(self, now: float | None = None) -> float:
        """How many Ember days pass per real second right now."""
        return self.speed(now) / self.seconds_per_day

    def time_pressure(self, now: float | None = None) -> float:
        """0 while young; grows toward 1 as time speeds up. Feeds stress and sadness."""
        return 1.0 - 1.0 / self.speed(now)
