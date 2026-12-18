"""Curriculum: what an individual practises at each age, and the exam that gates it.

Each stage lists tasks (a command plus verification commands). To move to the
next age an individual must pass the stage's exam: run every exam task and
reach the pass rate. A failed exam keeps it at the same stage for another year.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Task:
    command: str
    verify: list[str] = field(default_factory=list)
    goal: str = ""


@dataclass
class Stage:
    age: int
    name: str
    practice: list[Task]
    exam: list[Task]
    pass_rate: float = 0.75


CURRICULUM: list[Stage] = [
    Stage(0, "infant: observe the world",
          practice=[Task("pwd", goal="where am I"), Task("ls -la", goal="what is here"),
                    Task("whoami", goal="who am I"), Task("date", goal="what time is it")],
          exam=[Task("pwd"), Task("ls")]),
    Stage(1, "toddler: make and check files",
          practice=[Task("mkdir -p play", ["test -d play"], "make a folder"),
                    Task("echo hello > play/hi.txt", ["grep -q hello play/hi.txt"], "write a file"),
                    Task("cat play/hi.txt", goal="read a file")],
          exam=[Task("mkdir -p exam1", ["test -d exam1"]),
                Task("echo ok > exam1/a.txt", ["grep -q ok exam1/a.txt"])]),
    Stage(2, "child: processes and text",
          practice=[Task("ps aux | head -5", goal="see processes"),
                    Task("printf 'b\\na\\n' | sort", goal="sort text"),
                    Task("wc -l play/hi.txt", goal="count lines")],
          exam=[Task("printf '3\\n1\\n2\\n' | sort -n | head -1 | grep -q 1"),
                Task("echo abc | tr a-z A-Z | grep -q ABC")]),
    Stage(3, "teen: packages and services",
          practice=[Task("python3 -m http.server 8765 >/dev/null 2>&1 & sleep 1",
                         ["curl -sf http://127.0.0.1:8765/ >/dev/null"], "serve and verify"),
                    Task("pkill -f 'http.server 8765' || true", goal="clean up")],
          exam=[Task("python3 -c 'print(1+1)' | grep -q 2")]),
]


def stage_for(age: int) -> Stage:
    return CURRICULUM[min(age, len(CURRICULUM) - 1)]
