"""Mood: how Ember feels, from its body, its chemistry, its age and the people around it.

* stress        surprise, being woken, time pressure once time speeds up after 33
* time pressure 1 - 1/speed: 0 while young, grows as the days rush by
* loneliness    Ember days since someone last wrote to it (scaled by the gene ``lonely_days``)
* joy           the dopamine dial: having just learned something

How much each one weighs is a gene (``mood_*``). There is no list of thresholds
("stressed above 0.6"): the label is simply whichever feeling is strongest right
now, so the same body can be tired one evening and sad the next.

The result is a label for the UI plus valence (sad..glad) and arousal (calm..agitated).
"""
from __future__ import annotations

from .genes import midpoint

LABELS_TR = {
    "asleep": "uykuda", "stressed": "stresli", "sad": "üzgün", "tired": "yorgun",
    "happy": "mutlu", "curious": "meraklı", "calm": "sakin",
}


def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, x))


def loneliness(days_since_contact: float, genes: dict | None = None) -> float:
    g = genes or midpoint()
    return clamp(days_since_contact / g["lonely_days"])


def mood(stress: float, sleep_pressure: float, time_pressure: float, lonely: float,
         joy: float, asleep: bool, curiosity: float = 0.5, genes: dict | None = None,
         capacity: float | None = None) -> dict:
    g = genes or midpoint()
    sadness = clamp(g["mood_lonely"] * lonely + g["mood_time"] * time_pressure - g["mood_joy"] * joy)
    valence = clamp(joy + g["mood_curiosity"] * curiosity - sadness - g["mood_stress"] * stress, -1.0, 1.0)
    tired = 1.0 - capacity if capacity is not None else sleep_pressure
    arousal = clamp(stress + joy + curiosity * (1.0 - tired) - tired)
    if asleep:
        key = "asleep"
    else:
        feelings = {"stressed": stress, "sad": sadness, "tired": tired, "happy": joy,
                    "curious": curiosity * max(0.0, valence) * (1.0 - tired)}
        key = max(feelings, key=feelings.get)
        # calm: nothing stands out from the rest
        rest = sorted(feelings.values())
        if rest[-1] - rest[-2] < rest[-1] * (1.0 - rest[-1]):
            key = "calm"
    return {"key": key, "label": LABELS_TR[key], "valence": round(valence, 3),
            "arousal": round(arousal, 3), "sadness": round(sadness, 3)}
