"""What Ember is doing: one state at a time, with fixed ways from one to the next.

A brain does one thing with its cortex at a time. Ember's weights are either
answering a message, practising, feeding, learning a fact, or sleeping, never
two of these at once. This module is the only place that says which; nothing
else keeps a flag of its own.

    awake ──► thinking      answering a message
          ──► practising    going over its curriculum on its own
          ──► exploring     wandering to the edge of what it knows
          ──► feeding       asking its own question at a meal
          ──► learning      training a fact it just heard into the weights
          ──► consolidating fell asleep: the day's short-term traces go into the weights
    consolidating ──► pruning ──► sleeping ──► awake
    any sleep state ──► awake  (woken up, or morning)

Every awake activity goes back to ``awake`` when it ends. A message never
pre-empts the weights in the middle of a step: it sets ``calling`` (see
``server.py``), the running activity finishes the step it is on and leaves,
and only then can ``thinking`` begin.

The parent (tutor) reading a message is not here: that is another model's
work and does not touch Ember's weights.
"""
from __future__ import annotations

import threading
import time
from contextlib import contextmanager
from typing import Callable, Iterator

AWAKE = "awake"
THINKING = "thinking"
PRACTISING = "practising"
EXPLORING = "exploring"
FEEDING = "feeding"
LEARNING = "learning"
CONSOLIDATING = "consolidating"
PRUNING = "pruning"
SLEEPING = "sleeping"

WORK = (THINKING, PRACTISING, EXPLORING, FEEDING, LEARNING)
SLEEP = (CONSOLIDATING, PRUNING, SLEEPING)

TRANSITIONS: dict[str, tuple[str, ...]] = {
    AWAKE: WORK + (CONSOLIDATING,),
    THINKING: (AWAKE,),
    PRACTISING: (AWAKE,),
    EXPLORING: (AWAKE,),
    FEEDING: (AWAKE,),
    LEARNING: (AWAKE,),
    CONSOLIDATING: (PRUNING, AWAKE),
    PRUNING: (SLEEPING, AWAKE),
    SLEEPING: (AWAKE,),
}

# how hard each state works the body is a gene: work_<state> in genes.py


class Activity:
    """The one state Ember is in. Thread safe."""

    def __init__(self, state: str = AWAKE, on_change: Callable[[str, str], None] | None = None):
        if state not in TRANSITIONS:
            raise ValueError(state)
        self.state = state
        self.detail = ""
        self.since = time.time()
        self.on_change = on_change
        self._lock = threading.Lock()

    def __repr__(self) -> str:
        return f"Activity({self.state!r})"

    @property
    def free(self) -> bool:
        return self.state == AWAKE

    @property
    def asleep(self) -> bool:
        return self.state in SLEEP

    def enter(self, new: str, detail: str = "") -> bool:
        """Move to ``new`` if that is a way out of the current state. False otherwise."""
        with self._lock:
            old = self.state
            if new not in TRANSITIONS.get(old, ()):
                return False
            self.state, self.detail, self.since = new, detail, time.time()
        if self.on_change:
            self.on_change(old, new)
        return True

    def leave(self, current: str) -> bool:
        """End ``current`` (back to awake). Does nothing if Ember is no longer in it."""
        with self._lock:
            if self.state != current:
                return False
            self.state, self.detail, self.since = AWAKE, "", time.time()
        if self.on_change:
            self.on_change(current, AWAKE)
        return True

    def note(self, detail: str) -> None:
        """What the current activity is about (a topic, a question), for the interface."""
        self.detail = detail

    def reset(self, state: str) -> None:
        """Start a life (or a restart) in ``state``, whatever came before."""
        with self._lock:
            self.state, self.detail, self.since = state, "", time.time()

    @contextmanager
    def doing(self, new: str, detail: str = "") -> Iterator[bool]:
        """``with activity.doing(PRACTISING) as ok:`` runs the block in that state if
        Ember was free (``ok`` is True) and goes back to awake afterwards."""
        ok = self.enter(new, detail)
        try:
            yield ok
        finally:
            if ok:
                self.leave(new)
