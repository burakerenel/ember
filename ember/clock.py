"""LifeClock: age from the wall clock.

Age is a pure function of real elapsed time since birth, so two machines with
different CPUs age exactly the same and stay in sync. A slow computer thinks
less per day, it does not live longer.

One Ember day lasts ``seconds_per_day`` real seconds, at every age. Nothing has
to tick to keep the age right, and it survives restarts.
"""
from __future__ import annotations

import time
from dataclasses import dataclass

DAYS_PER_YEAR = 365.0


@dataclass
class LifeClock:
    born_at: float
    seconds_per_day: float = 60.0
    birth_hour: float = 7.0            # Ember is born in the morning, at 07:00 on its inner clock

    @property
    def seconds_per_year(self) -> float:
        return self.seconds_per_day * DAYS_PER_YEAR

    def age_at_elapsed(self, elapsed: float) -> float:
        return max(0.0, elapsed) / self.seconds_per_year

    def elapsed_for_age(self, age: float) -> float:
        """Inverse of :meth:`age_at_elapsed` (real seconds needed to reach ``age``)."""
        return age * self.seconds_per_year

    # --- now -----------------------------------------------------------------
    def age(self, now: float | None = None) -> float:
        return self.age_at_elapsed((now or time.time()) - self.born_at)

    def days_lived(self, now: float | None = None) -> float:
        return self.age(now) * DAYS_PER_YEAR

    def day_phase(self, now: float | None = None) -> float:
        """0..1 position inside the current Ember day (0 = midnight, 0.5 = noon)."""
        return (self.days_lived(now) + self.birth_hour / 24.0) % 1.0

    def days_per_second(self, now: float | None = None) -> float:
        """How many Ember days pass per real second."""
        return 1.0 / self.seconds_per_day
