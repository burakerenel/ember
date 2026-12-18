"""Mood: how Ember feels, from its body, its age and the people around it.

* stress        failures, surprise, and time pressure once time speeds up after 33
* time pressure 1 - 1/speed: 0 while young, grows as the days rush by
* loneliness    Ember days since someone last wrote to it
* joy           a lift from being taught or named, fading over about half a day

The result is a label for the UI plus valence (sad..glad) and arousal (calm..agitated).
"""
from __future__ import annotations

import math

LABELS_TR = {
    "asleep": "uykuda", "stressed": "stresli", "sad": "üzgün", "tired": "yorgun",
    "happy": "mutlu", "curious": "meraklı", "calm": "sakin",
}


def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, x))


def loneliness(days_since_contact: float) -> float:
    return clamp(days_since_contact / 3.0)


def joy_after(joy: float, days: float) -> float:
    return joy * math.exp(-max(0.0, days) / 0.5)


def mood(stress: float, sleep_pressure: float, time_pressure: float, lonely: float,
         joy: float, asleep: bool, curiosity: float = 0.5) -> dict:
    sadness = clamp(0.6 * lonely + 0.45 * time_pressure - 0.6 * joy)
    valence = clamp(joy + 0.2 * curiosity - sadness - 0.5 * stress, -1.0, 1.0)
    arousal = clamp(0.3 + 0.6 * stress + 0.3 * joy - 0.4 * sleep_pressure)
    if asleep:
        key = "asleep"
    elif stress > 0.6:
        key = "stressed"
    elif sadness > 0.5:
        key = "sad"
    elif sleep_pressure > 0.65:
        key = "tired"
    elif joy > 0.4:
        key = "happy"
    elif valence > 0.05 and arousal > 0.35:
        key = "curious"
    else:
        key = "calm"
    return {"key": key, "label": LABELS_TR[key], "valence": round(valence, 3),
            "arousal": round(arousal, 3), "sadness": round(sadness, 3)}
