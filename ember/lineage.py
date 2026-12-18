"""Lineage: a family tree file shared by generations.

One JSON file holds every individual ever born in this home: fingerprint,
birth time, parents, generation, exam results and (when it happens) death.
"""
from __future__ import annotations

import json
import time
from pathlib import Path


class Lineage:
    def __init__(self, path: Path):
        self.path = Path(path)
        self.data = json.loads(self.path.read_text()) if self.path.exists() else {"individuals": {}}

    def _save(self) -> None:
        self.path.write_text(json.dumps(self.data, indent=2, ensure_ascii=False))

    def register(self, fingerprint: str, born_at: float, parents: list[str] | None = None,
                 temperament: dict | None = None) -> int:
        if fingerprint in self.data["individuals"]:      # continuing an existing life
            return self.data["individuals"][fingerprint]["generation"]
        parents = parents or []
        gens = [self.data["individuals"][p]["generation"] for p in parents if p in self.data["individuals"]]
        generation = (max(gens) + 1) if gens else 0
        self.data["individuals"][fingerprint] = {
            "born_at": born_at, "parents": parents, "generation": generation,
            "temperament": temperament or {}, "exams": [], "died_at": None,
        }
        self._save()
        return generation

    def record_exam(self, fingerprint: str, age: int, score: float, passed: bool) -> None:
        self.data["individuals"][fingerprint]["exams"].append(
            {"age": age, "score": round(score, 3), "passed": passed, "at": time.time()})
        self._save()

    def record_death(self, fingerprint: str) -> None:
        self.data["individuals"][fingerprint]["died_at"] = time.time()
        self._save()

    def passed_exams(self, fingerprint: str) -> int:
        exams = self.data["individuals"].get(fingerprint, {}).get("exams", [])
        return sum(1 for e in exams if e["passed"])

    def fitness(self, fingerprint: str) -> float:
        """Selection signal: mean exam score."""
        exams = self.data["individuals"].get(fingerprint, {}).get("exams", [])
        return sum(e["score"] for e in exams) / len(exams) if exams else 0.0
