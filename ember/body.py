"""Body: heartbeat and the two-process model of sleep.

Sleep comes from two processes laid on top of each other (Borbely's model):

Process S  sleep pressure, the "adenosine" counter (``fatigue``). It rises while
           awake, faster with effort: practising, being taught, thinking, and
           a strained host machine (CPU load, memory) and heat. It drains while
           asleep. How much headroom is left before S reaches the sleep
           threshold is Ember's learning budget for the day.
Process C  the inner clock, a circadian wave that turns by itself once per
           Ember day. It raises both thresholds in the afternoon (hard to fall
           asleep) and lowers them before dawn (hard to stay awake).

Ember falls asleep when S climbs above the upper threshold and wakes when S has
drained below the lower one. The constants are Borbely's (S rises over ~18 h,
drains over ~4 h; each individual's own values are genes near those), so the two curves lock onto the inner clock the way they do
in people: bedtime lands around 22:00-01:00 and waking around 06:30-08:00. A
hard day (practising, being taught, a busy host) brings bedtime forward and the
next morning a bit earlier; a lazy day pushes both later. Between late morning
and evening (the "wake maintenance zone") Ember does not doze off on its own
unless it is completely exhausted; it can still be sent to bed for a nap.

Rates are per Ember day, so the rhythm follows the life clock, not the speed of
the CPU. The heartbeat speeds up under stress and slows down in sleep.

Thermosensation. Ember's body is the machine it runs on, so it feels the real
temperature of its CPU and GPU, the way a fly feels the air (its warm and cool
receptors in the antennae). The temperature it likes best and how much it
tolerates are genes (``pref_celsius``, ``temp_tolerance``), so they differ from
one Ember to the next and are inherited with mutation. Warmer than it likes:
it is uneasy (a stress floor), tires faster, and rests instead of practising.
Cooler: it learns more keenly. Where no sensor can be read (a container, say)
it simply has no sense of temperature; nothing is made up.
"""
from __future__ import annotations

import math
import os
import shutil
import subprocess
import time
from dataclasses import dataclass, field

from .genes import midpoint

try:  # psutil is optional; we fall back to /proc and os.getloadavg
    import psutil  # type: ignore
except Exception:  # pragma: no cover
    psutil = None


_gpu = {"at": 0.0, "celsius": None}


def _gpu_celsius() -> float | None:
    """The hottest GPU, read at most every 30 s (NVML if installed, else nvidia-smi)."""
    if time.time() - _gpu["at"] < 30.0:
        return _gpu["celsius"]
    _gpu["at"], c = time.time(), None
    try:
        import pynvml  # type: ignore
        pynvml.nvmlInit()
        c = max(float(pynvml.nvmlDeviceGetTemperature(pynvml.nvmlDeviceGetHandleByIndex(i), 0))
                for i in range(pynvml.nvmlDeviceGetCount()))
    except Exception:
        exe = shutil.which("nvidia-smi")
        if exe:
            try:
                out = subprocess.run([exe, "--query-gpu=temperature.gpu", "--format=csv,noheader,nounits"],
                                     capture_output=True, text=True, timeout=2).stdout
                vals = [float(x) for x in out.split() if x.strip().replace(".", "", 1).isdigit()]
                c = max(vals) if vals else None
            except Exception:
                c = None
    _gpu["celsius"] = c
    return c


def _cpu_celsius() -> float | None:
    readings = []
    if psutil and hasattr(psutil, "sensors_temperatures"):
        try:
            readings = [t.current for arr in (psutil.sensors_temperatures() or {}).values() for t in arr if t.current]
        except Exception:
            readings = []
    if not readings:                               # Linux without psutil
        try:
            for name in os.listdir("/sys/class/thermal"):
                if name.startswith("thermal_zone"):
                    with open(f"/sys/class/thermal/{name}/temp") as f:
                        readings.append(int(f.read().strip()) / 1000.0)
        except Exception:
            pass
    readings = [r for r in readings if 0.0 < r < 150.0]
    return max(readings) if readings else None


def read_vitals() -> dict:
    """Host signals: load and memory as shares (0..1), the warmest CPU or GPU in
    degrees Celsius. A value that cannot be read is None."""
    cpu = mem = None
    try:
        if psutil:
            cpu = psutil.cpu_percent(interval=None) / 100.0
            mem = psutil.virtual_memory().percent / 100.0
        else:
            load1 = os.getloadavg()[0]
            cpu = min(1.0, load1 / (os.cpu_count() or 1))
    except Exception:
        pass
    temps = [c for c in (_cpu_celsius(), _gpu_celsius()) if c is not None]
    return {"cpu": cpu, "mem": mem, "celsius": max(temps) if temps else None}


@dataclass
class Body:
    """The body. Every rate and threshold in it is a gene (``genes.py``); the fields
    below are its state at this moment."""
    genes: dict = field(default_factory=midpoint)
    resilience: float = 0.5          # from temperament: how fast pressure builds
    fatigue: float = 0.0             # Process S, 0 = fresh, 1 = exhausted
    stress: float = 0.0              # 0..1, raised by surprise, time pressure, being woken
    arousal: float = 0.0             # octopamine: up after a touch, fades slowly
    unease: float = 0.0              # the unease dial: a contrary input or a surprise
    hunger: float = 0.0              # 0 fed .. 1 starving; builds with time and effort
    celsius: float | None = None     # the machine's temperature, None if it cannot be felt
    warm: float = 0.0                # 0..1, how much warmer than it likes
    cool: float = 0.0                # 0..1, how much cooler than it likes
    asleep: bool = False
    circadian: float = 0.0           # Process C, -1 (pre-dawn) .. 1 (afternoon)
    last_vitals: dict = field(default_factory=dict)

    @property
    def sleep_pressure(self) -> float:
        return self.fatigue

    def thresholds(self, circadian: float | None = None) -> tuple[float, float]:
        c = self.circadian if circadian is None else circadian
        g = self.genes
        return (g["sleep_threshold"] + g["circadian_amp"] * c,
                g["wake_threshold"] + g["circadian_amp"] * c)

    @property
    def capacity(self) -> float:
        """Learning budget left before sleep is due (1 = fresh morning, 0 = must sleep)."""
        hi, lo = self.thresholds()
        return max(0.0, min(1.0, (hi - self.fatigue) / max(1e-6, hi - lo)))

    @property
    def bpm(self) -> float:
        g = self.genes
        if self.asleep:
            return g["bpm_rest"] * g["heart_asleep"]
        return g["bpm_rest"] * (1.0 + g["heart_stress"] * self.stress + g["heart_fatigue"] * self.fatigue
                                + g["heart_arousal"] * self.arousal + g["heart_unease"] * self.unease)

    @property
    def beat_interval(self) -> float:
        return 60.0 / self.bpm

    def add_pressure(self, amount: float) -> None:
        """Effort outside the heartbeat (being taught, thinking) adds adenosine directly."""
        self.fatigue = min(1.0, self.fatigue + max(0.0, amount))

    def tick(self, dt: float, workload: float = 0.0, vitals: dict | None = None,
             dt_days: float | None = None, circadian: float | None = None,
             hold_sleep: bool = False) -> str | None:
        """Advance the body. Returns "sleep"/"wake" on a transition.

        ``dt`` is real seconds; ``dt_days`` is how many Ember days that was (by
        default one day per real minute). ``hold_sleep`` keeps Ember asleep (used
        for a nap that has not finished its sleep work yet).
        """
        g = self.genes
        vitals = vitals if vitals is not None else read_vitals()
        self.last_vitals = vitals
        if circadian is not None:
            self.circadian = max(-1.0, min(1.0, circadian))
        days = dt / 60.0 if dt_days is None else dt_days
        host = [vitals.get(k) for k in ("cpu", "mem") if vitals.get(k) is not None]
        host_strain = sum(host) / len(host) if host else 0.0
        self.feel_temperature(vitals.get("celsius"))

        effort = self.effort(workload, host_strain)
        if self.asleep:
            self.fatigue *= math.exp(-days / g["tau_fall"])
            self.stress *= math.exp(-days / g["stress_recovery_asleep"])
            burn = g["sleep_metabolism"]
        else:
            self.fatigue += (1.0 - self.fatigue) * (1.0 - math.exp(-days * effort / g["tau_rise"]))
            self.stress *= math.exp(-days / g["stress_recovery_awake"])
            burn = effort
        # too warm weighs on it the whole time it lasts (no getting used to it)
        self.stress = max(self.stress, g["heat_stress"] * self.warm)
        # hunger: the longer and harder it lives, the emptier it gets
        self.hunger += (1.0 - self.hunger) * (1.0 - math.exp(-days * g["hunger_rate"] * burn))

        hi, lo = self.thresholds()
        wake_zone = self.circadian > g["wake_zone"]       # late morning to evening on the inner clock
        roused = self.arousal > g["arousal_hold"]         # just touched: it stays up a while
        if (not self.asleep and self.fatigue >= hi
                and ((not wake_zone and not roused) or self.fatigue >= g["exhaustion"])):
            self.asleep = True
            return "sleep"
        if self.asleep and self.fatigue <= lo and not hold_sleep:
            self.asleep = False
            return "wake"
        return None

    def effort(self, workload: float = 0.0, host_strain: float = 0.0) -> float:
        """How fast sleep pressure builds right now (about 1.0 on an ordinary day)."""
        g = self.genes
        e = (g["effort_base"] + g["effort_work"] * workload + g["effort_host"] * host_strain
             + g["effort_heat"] * self.warm + g["effort_resilience"] * (0.5 - self.resilience))
        return max(1e-3, e)

    def feel_temperature(self, celsius: float | None) -> None:
        """Warm and cool receptors: distance from the liked temperature, scaled by the
        tolerance, saturating (d / (d + tolerance)). Both genes."""
        self.celsius = celsius
        if celsius is None:
            self.warm = self.cool = 0.0
            return
        g = self.genes
        d = celsius - g["pref_celsius"]
        tol = max(1e-3, g["temp_tolerance"])
        self.warm = max(0.0, d) / (max(0.0, d) + tol)
        self.cool = max(0.0, -d) / (max(0.0, -d) + tol)

    def wants_rest(self, rng) -> bool:
        """Too warm: it rests instead of practising, more often the warmer it is."""
        return self.warm > 0 and rng.random() < self.warm ** self.genes["heat_aversion"]

    def eat(self, amount: float) -> None:
        """A meal: hunger falls by ``amount`` of what is left."""
        self.hunger = max(0.0, self.hunger * (1.0 - max(0.0, min(1.0, amount))))


def circadian_at(day_phase: float, peak: float = 16 / 24) -> float:
    """Process C: alertness wave for a position in the Ember day (peak mid-afternoon)."""
    return math.cos(2 * math.pi * (day_phase - peak))
