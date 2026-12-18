"""Memory: fast external writes while awake, consolidation and pruning in sleep.

Importance of a memory is a weighted mix of four signals:

* surprise   - prediction error (how unexpected the outcome was)
* outcome    - feedback from exit codes / verification (-1 bad, 0 neutral, +1 good)
* repetition - how often the same thing has been seen or recalled
* relevance  - how related it is to the current curriculum goal

The brain itself has a fixed size; memories live here (and later in a RAG
library) and only the distilled lessons are folded into the model as a small
LoRA during sleep.
"""
from __future__ import annotations

import json
import math
import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path

WEIGHTS = {"surprise": 0.35, "outcome": 0.25, "repetition": 0.2, "relevance": 0.2}


def importance(surprise: float, outcome: float, repetition: int, relevance: float) -> float:
    rep = 1.0 - math.exp(-repetition / 3.0)  # saturates after a few repeats
    score = (
        WEIGHTS["surprise"] * min(1.0, max(0.0, surprise))
        + WEIGHTS["outcome"] * min(1.0, abs(outcome))  # strong good *or* bad both matter
        + WEIGHTS["repetition"] * rep
        + WEIGHTS["relevance"] * min(1.0, max(0.0, relevance))
    )
    return round(score, 4)


@dataclass
class Memory:
    id: int
    kind: str
    content: str
    outcome: float
    surprise: float
    relevance: float
    repetition: int
    importance: float
    created_at: float
    recalled: int
    consolidated: int


class MemoryStore:
    def __init__(self, path: Path):
        self.db = sqlite3.connect(str(path), check_same_thread=False)  # web server threads share it
        self.db.execute(
            """CREATE TABLE IF NOT EXISTS memories(
                id INTEGER PRIMARY KEY,
                kind TEXT, content TEXT UNIQUE,
                outcome REAL, surprise REAL, relevance REAL,
                repetition INTEGER DEFAULT 1, importance REAL,
                created_at REAL, recalled INTEGER DEFAULT 0,
                consolidated INTEGER DEFAULT 0, meta TEXT)"""
        )
        # Language lessons: training material only, never shown to the model as text.
        self.db.execute(
            """CREATE TABLE IF NOT EXISTS lessons(
                id INTEGER PRIMARY KEY, kind TEXT, prompt TEXT, answer TEXT,
                importance REAL, created_at REAL, trained INTEGER DEFAULT 0)"""
        )
        self.db.commit()

    # --- lessons ---------------------------------------------------------------
    def add_lessons(self, lessons) -> list[int]:
        """Store lessons (objects with kind/prompt/answer/importance). A new identity replaces the old."""
        lessons = list(lessons)
        if any(l.kind == "identity" for l in lessons):
            self.db.execute("DELETE FROM lessons WHERE kind='identity'")
        ids = []
        for l in lessons:
            cur = self.db.execute(
                "INSERT INTO lessons(kind, prompt, answer, importance, created_at) VALUES(?,?,?,?,?)",
                (l.kind, l.prompt, l.answer, l.importance, time.time()))
            ids.append(cur.lastrowid)
        self.db.commit()
        return ids

    def lessons(self, untrained_only: bool = False, ids: list[int] | None = None) -> list[dict]:
        q = "SELECT id, kind, prompt, answer, importance, trained FROM lessons"
        args: list = []
        if ids is not None:
            q += f" WHERE id IN ({','.join('?' * len(ids))})" if ids else " WHERE 0"
            args = list(ids)
        elif untrained_only:
            q += " WHERE trained=0"
        rows = self.db.execute(q + " ORDER BY importance DESC, id", args).fetchall()
        return [dict(zip(("id", "kind", "prompt", "answer", "importance", "trained"), r)) for r in rows]

    def mark_trained(self, ids: list[int]) -> None:
        self.db.executemany("UPDATE lessons SET trained = trained + 1 WHERE id=?", [(i,) for i in ids])
        self.db.commit()

    def prune_lessons(self, after_nights: int = 3) -> int:
        """Forget the text of lessons that are already in the weights. Identity stays for rehearsal."""
        cur = self.db.execute("DELETE FROM lessons WHERE kind!='identity' AND trained>=?", (after_nights,))
        self.db.commit()
        return cur.rowcount

    def write(self, kind: str, content: str, outcome: float = 0.0, surprise: float = 0.0,
              relevance: float = 0.0, meta: dict | None = None) -> float:
        row = self.db.execute("SELECT id, repetition FROM memories WHERE content=?", (content,)).fetchone()
        if row:
            rep = row[1] + 1
            imp = importance(surprise, outcome, rep, relevance)
            self.db.execute(
                "UPDATE memories SET repetition=?, importance=MAX(importance, ?), outcome=? WHERE id=?",
                (rep, imp, outcome, row[0]),
            )
        else:
            imp = importance(surprise, outcome, 1, relevance)
            self.db.execute(
                "INSERT INTO memories(kind, content, outcome, surprise, relevance, importance, created_at, meta)"
                " VALUES(?,?,?,?,?,?,?,?)",
                (kind, content, outcome, surprise, relevance, imp, time.time(), json.dumps(meta or {})),
            )
        self.db.commit()
        return imp

    def recall(self, query: str, limit: int = 5) -> list[Memory]:
        """Naive keyword recall; swap for embeddings/RAG later."""
        words = [w for w in query.lower().split() if len(w) > 2] or [query.lower()]
        clause = " OR ".join("lower(content) LIKE ?" for _ in words)
        rows = self.db.execute(
            f"SELECT id, kind, content, outcome, surprise, relevance, repetition, importance,"
            f" created_at, recalled, consolidated FROM memories WHERE {clause}"
            f" ORDER BY importance DESC LIMIT ?",
            [f"%{w}%" for w in words] + [limit],
        ).fetchall()
        for r in rows:
            self.db.execute("UPDATE memories SET recalled = recalled + 1 WHERE id=?", (r[0],))
        self.db.commit()
        return [Memory(*r) for r in rows]

    def unconsolidated(self, min_importance: float = 0.3) -> list[Memory]:
        rows = self.db.execute(
            "SELECT id, kind, content, outcome, surprise, relevance, repetition, importance,"
            " created_at, recalled, consolidated FROM memories"
            " WHERE consolidated=0 AND importance>=? ORDER BY importance DESC",
            (min_importance,),
        ).fetchall()
        return [Memory(*r) for r in rows]

    def mark_consolidated(self, ids: list[int]) -> None:
        self.db.executemany("UPDATE memories SET consolidated=1 WHERE id=?", [(i,) for i in ids])
        self.db.commit()

    def prune(self, below: float) -> int:
        """Forget unimportant memories that were never recalled."""
        cur = self.db.execute("DELETE FROM memories WHERE importance<? AND recalled=0", (below,))
        self.db.commit()
        return cur.rowcount

    def count(self) -> int:
        return self.db.execute("SELECT COUNT(*) FROM memories").fetchone()[0]

    def close(self) -> None:
        self.db.close()
