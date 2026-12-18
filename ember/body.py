"""Body: heartbeat, fatigue and sleep/wake homeostasis.

Fatigue is not a timer. It is derived from what the host machine reports:
CPU load, memory pressure and, where available, temperature. Work and stress
raise it, sleep lowers it. The heartbeat is the clock signal for the life loop:
it speeds up under stress and slows down during sleep.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field

try:  # psutil is optional; we fall back to /proc and os.getloadavg
    import psutil  # type: ignore
except Exception:  # pragma: no cover
    psutil = None


def read_vitals() -> dict:
    """Return host signals normalised to 0..1 (missing values are None)."""
    cpu = mem = temp = None
    try:
        if psutil:
            cpu = psutil.cpu_percent(interval=None) / 100.0
            mem = psutil.virtual_memory().percent / 100.0
            temps = getattr(psutil, "sensors_temperatures", lambda: {})() or {}
            readings = [t.current for arr in temps.values() for t in arr if t.current]
            if readings:
                temp = min(1.0, max(0.0, (max(readings) - 35.0) / 60.0))
        else:
            load1 = os.getloadavg()[0]
            cpu = min(1.0, load1 / (os.cpu_count() or 1))
    except Exception:
        pass
    return {"cpu": cpu, "mem": mem, "temp": temp}


@dataclass
class Body:
    base_bpm: float = 60.0
    sleep_threshold: float = 0.8
    wake_threshold: float = 0.2
    resilience: float = 0.5          # from temperament: how fast fatigue builds
    fatigue: float = 0.0             # 0 = fresh, 1 = exhausted
    stress: float = 0.0              # 0..1, raised by failures and surprise
    asleep: bool = False
    last_vitals: dict = field(default_factory=dict)

    @property
    def bpm(self) -> float:
        if self.asleep:
            return self.base_bpm * 0.6
        return self.base_bpm * (1.0 + 0.8 * self.stress + 0.3 * self.fatigue)

    @property
    def beat_interval(self) -> float:
        return 60.0 / self.bpm

    def tick(self, dt: float, workload: float = 0.0, vitals: dict | None = None) -> str | None:
        """Advance the body by ``dt`` seconds. Returns "sleep"/"wake" on a transition."""
        vitals = vitals if vitals is not None else read_vitals()
        self.last_vitals = vitals
        host = [v for v in vitals.values() if v is not None]
        host_strain = sum(host) / len(host) if host else 0.0

        rate = 0.02 * (1.5 - self.resilience)  # per second, before strain
        if self.asleep:
            self.fatigue = max(0.0, self.fatigue - 0.08 * dt)
            self.stress = max(0.0, self.stress - 0.1 * dt)
        else:
            self.fatigue = min(1.0, self.fatigue + rate * dt * (1 + workload + host_strain))
            self.stress = max(0.0, self.stress - 0.02 * dt)

        if not self.asleep and self.fatigue >= self.sleep_threshold:
            self.asleep = True
            return "sleep"
        if self.asleep and self.fatigue <= self.wake_threshold:
            self.asleep = False
            return "wake"
        return None

    def feel(self, outcome: float) -> None:
        """React to an outcome in -1..1: failures raise stress, successes calm it."""
        if outcome < 0:
            self.stress = min(1.0, self.stress + 0.2 * -outcome)
        else:
            self.stress = max(0.0, self.stress - 0.1 * outcome)
