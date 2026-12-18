"""Short-term memory: the day's traces, held in the process's RAM until sleep.

In a brain the hippocampus keeps what happened today for a while; during sleep
it replays it to the cortex, the cortex changes its connections, and the
hippocampus lets the trace go. Ember works the same way:

* What Ember hears in the day (a fact from its parent, a plain sentence, the
  answer to its own question at a meal, its new age on a birthday) becomes a
  trace here. Nothing is written to disk: no database, no file, no index.
* A fact is also pressed into the weights at once (``learning``), like a strong
  first impression, but the trace stays until the night.
* In the night every trace is trained into the weights together with replay
  that the model makes up itself (see ``server.py``), then the traces are let
  go. From then on what Ember knows is only in its weights (the cortex).
* If the process dies before it sleeps, the day's traces are lost, like a day
  that was never slept on. That is on purpose.

Traces are only training material for the night. They are never pasted into a
prompt and nothing reads them to decide what Ember knows.
"""
from __future__ import annotations

import threading
import time
from dataclasses import asdict, dataclass


@dataclass
class Trace:
    id: int
    kind: str              # "fact", "teaching" (a sentence or a meal's answer)
    prompt: str
    answer: str
    importance: float
    key: str | None = None # a newer trace with the same key replaces the older one
    trained: int = 0       # times it was pressed into the weights while awake
    consolidated: bool = False   # trained in during sleep: can be let go
    at: float = 0.0
    sweet: float = 0.0     # how it tasted (taste.py): nourishing news
    bitter: float = 0.0    # or news that contradicts what it knows
    heard: int = 1         # how many times this key was heard (a repeated contradiction is believed)
    held: int = 0          # nights it was held back for being bitter
    used: int = 0          # times it was gone over today (practice, a meal)


class Hippocampus:
    def __init__(self):
        self._traces: dict[int, Trace] = {}
        self._next = 1
        self._lock = threading.Lock()

    def __len__(self) -> int:
        return len(self._traces)

    def add(self, lessons) -> list[int]:
        """Keep lessons (objects with kind/prompt/answer/importance and maybe key)."""
        lessons = list(lessons)
        ids = []
        with self._lock:
            keys = {getattr(l, "key", None) for l in lessons} - {None, ""}
            heard: dict[str, int] = {}
            for t in [t for t in self._traces.values() if t.key in keys]:
                if t.answer in {l.answer for l in lessons if getattr(l, "key", None) == t.key}:
                    heard[t.key] = t.heard     # the same thing again
                del self._traces[t.id]       # a new name replaces the old one
            for l in lessons:
                k = getattr(l, "key", None)
                t = Trace(self._next, l.kind, l.prompt, l.answer, l.importance,
                          k, at=time.time(), heard=heard.get(k, 0) + 1)
                self._traces[t.id] = t
                ids.append(t.id)
                self._next += 1
        return ids

    def traces(self, ids: list[int] | None = None, waiting_only: bool = False) -> list[dict]:
        """The traces (as dicts), most important first. ``waiting_only``: not yet slept on."""
        with self._lock:
            ts = list(self._traces.values())
        if ids is not None:
            want = set(ids)
            ts = [t for t in ts if t.id in want]
        if waiting_only:
            ts = [t for t in ts if not t.consolidated]
        ts.sort(key=lambda t: (-t.importance, t.id))
        return [asdict(t) for t in ts]

    def set_taste(self, i: int, sweet: float, bitter: float) -> None:
        with self._lock:
            if i in self._traces:
                self._traces[i].sweet, self._traces[i].bitter = sweet, bitter

    def use(self, ids: list[int]) -> None:
        with self._lock:
            for i in ids:
                if i in self._traces:
                    self._traces[i].used += 1

    def hold(self, ids: list[int]) -> None:
        """Bitter traces kept back from tonight's sleep (one night at most)."""
        with self._lock:
            for i in ids:
                if i in self._traces:
                    self._traces[i].held += 1

    def mark_trained(self, ids: list[int]) -> None:
        with self._lock:
            for i in ids:
                if i in self._traces:
                    self._traces[i].trained += 1

    def mark_consolidated(self, ids: list[int]) -> None:
        with self._lock:
            for i in ids:
                if i in self._traces:
                    self._traces[i].consolidated = True

    def let_go(self) -> int:
        """Forget the traces that are in the weights now. Returns how many."""
        with self._lock:
            gone = [i for i, t in self._traces.items() if t.consolidated]
            for i in gone:
                del self._traces[i]
        return len(gone)

    @property
    def waiting(self) -> int:
        return sum(1 for t in list(self._traces.values()) if not t.consolidated)
