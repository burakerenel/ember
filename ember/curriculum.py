"""Curriculum: the stage of life for each age.

The stage follows the age: nothing gates it and a year is never repeated.
What Ember actually learns at each age is in ``knowledge.py`` (lessons with a
line of reasoning) and ``corpus.py`` (simple language).
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Stage:
    age: int
    name: str


CURRICULUM: list[Stage] = [
    Stage(0, "bebek: dili duymak, saymak"),
    Stage(3, "okul öncesi: renkler, hayvanlar, küçük toplamalar"),
    Stage(7, "ilkokul: dört işlem, vücudumuz, gündelik hayat"),
    Stage(11, "ortaokul: kesirler, fen, tarih ve coğrafya"),
    Stage(15, "lise: denklemler, biyoloji, dünya tarihi"),
]


def stage_for(age: int) -> Stage:
    stage = CURRICULUM[0]
    for s in CURRICULUM:
        if age >= s.age:
            stage = s
    return stage
