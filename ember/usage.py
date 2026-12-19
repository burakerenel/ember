"""What the parent costs: tokens and dollars, per day and per model.

Only parents behind an API cost money. Every call adds its tokens here, priced with the
list price of that day. The numbers are an estimate: discounts, credits and taxes are not
known to Ember, the provider's own bill is the truth. A model without a known price still
has its tokens counted.

Kept in ``usage.json`` in Ember's home. It outlives an individual: starting over with a new
Ember does not hide what was already spent.
"""
from __future__ import annotations

import json
import logging
import threading
import time
from pathlib import Path

log = logging.getLogger("ember.usage")

# USD per million tokens: (first day the price holds, input, output). Read from the
# providers' price pages on 2026-12-19.
PRICES: dict[str, list[tuple[str, float, float]]] = {
    "claude-haiku-5-5": [("", 0.10, 0.50)],
    "claude-sonnet-5-5": [("", 2.0, 10.0)],
    "claude-opus-5-5": [("", 4.0, 20.0)],
    "claude-fable-5-2": [("", 8.0, 40.0)],
    "gpt-6-luna": [("", 0.10, 0.50)],
    "gpt-6.1-terra": [("", 1.0, 5.0)],
    "gpt-6.2-sol": [("", 2.0, 10.0)],
    "gpt-6.3-astra": [("", 8.0, 40.0)],
    "gemini-3.1-flash-lite": [("", 0.25, 1.50)],
    "gemini-3.5-flash-lite": [("", 0.30, 2.50)],
    "gemini-3.6-flash": [("", 0.75, 3.75), ("2027-01-01", 1.50, 7.50)],
    "gemini-3.8-flash": [("", 0.75, 3.75), ("2027-01-01", 1.50, 7.50)],
}


def today() -> str:
    return time.strftime("%Y-%m-%d")


def cost(model: str, tokens_in: int, tokens_out: int, day: str | None = None) -> float | None:
    """Dollars for one call, or None if the model's price is not known."""
    day = day or today()
    rows = [r for r in PRICES.get(model, []) if r[0] <= day]
    if not rows:
        return None
    _, i, o = rows[-1]
    return (tokens_in * i + tokens_out * o) / 1e6


class Usage:
    def __init__(self, path: Path | None = None):
        self.path, self.lock = path, threading.Lock()
        self.days: dict[str, dict[str, dict]] = {}
        if path is not None and path.exists():
            try:
                self.days = json.loads(path.read_text())["days"]
            except (ValueError, KeyError, TypeError, OSError):
                log.warning("could not read %s, counting from zero", path)

    def _row(self, model: str) -> dict:
        return self.days.setdefault(today(), {}).setdefault(
            model, {"calls": 0, "questions": 0, "input": 0, "output": 0, "usd": 0.0, "unpriced": 0})

    def _save(self) -> None:
        if self.path is None:
            return
        try:
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps({"days": self.days}))
            tmp.replace(self.path)
        except OSError:
            log.exception("could not save the usage")

    def question(self, model: str) -> None:
        """Ember is about to ask something of its own (these are capped per day)."""
        with self.lock:
            self._row(model)["questions"] += 1
            self._save()

    def asked(self, model: str) -> int:
        with self.lock:
            return self.days.get(today(), {}).get(model, {}).get("questions", 0)

    def add(self, model: str, tokens_in: int, tokens_out: int) -> None:
        usd = cost(model, tokens_in, tokens_out)
        with self.lock:
            r = self._row(model)
            r["calls"] += 1
            r["input"] += tokens_in
            r["output"] += tokens_out
            if usd is None:
                r["unpriced"] += tokens_in + tokens_out
            else:
                r["usd"] += usd
            self._save()

    def summary(self, days: int = 30) -> dict:
        """Today, everything so far, per model, and the last days one by one."""
        keys = ("calls", "questions", "input", "output", "usd", "unpriced")

        def total(rows) -> dict:
            rows = list(rows)
            out = {k: sum(r.get(k, 0) for r in rows) for k in keys}
            return {**out, "usd": round(out["usd"], 6)}
        with self.lock:
            models = sorted({m for d in self.days.values() for m in d})
            return {
                "today": total(self.days.get(today(), {}).values()),
                "total": total(r for d in self.days.values() for r in d.values()),
                "models": {m: total(d[m] for d in self.days.values() if m in d) for m in models},
                "days": [{"day": d, **total(self.days[d].values())} for d in sorted(self.days)[-days:]],
                "since": min(self.days) if self.days else None,
            }
