"""Sandboxed command runner: the first practical skill.

Each action is a shell command plus optional verification commands. The exit
code of the command and of each verification step becomes feedback:

* +1  command succeeded and every verification passed
*  0  command succeeded but there was nothing to verify (neutral)
* -1  command or a verification failed

Example: install Apache, then verify with ``curl -sf http://localhost``.

Commands only run for real when ``allow_exec`` is true. The provided Docker
image sets it, so commands touch the container and never the host. Outside
Docker the runner stays in dry-run mode unless you opt in explicitly.
"""
from __future__ import annotations

import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class StepResult:
    cmd: str
    exit_code: int
    stdout: str
    stderr: str
    seconds: float


@dataclass
class ActionResult:
    command: StepResult
    verifications: list[StepResult] = field(default_factory=list)

    @property
    def outcome(self) -> float:
        if self.command.exit_code != 0:
            return -1.0
        if not self.verifications:
            return 0.0
        return 1.0 if all(v.exit_code == 0 for v in self.verifications) else -1.0


class Sandbox:
    def __init__(self, workdir: Path, timeout_s: float = 30.0, allow_exec: bool = False):
        self.workdir = Path(workdir)
        self.workdir.mkdir(parents=True, exist_ok=True)
        self.timeout_s = timeout_s
        self.allow_exec = allow_exec

    def _run(self, cmd: str) -> StepResult:
        start = time.monotonic()
        if not self.allow_exec:
            return StepResult(cmd, 0, f"[dry-run] {cmd}", "", 0.0)
        try:
            p = subprocess.run(
                cmd, shell=True, cwd=self.workdir, capture_output=True, text=True,
                timeout=self.timeout_s,
            )
            return StepResult(cmd, p.returncode, p.stdout[-4000:], p.stderr[-4000:],
                              time.monotonic() - start)
        except subprocess.TimeoutExpired:
            return StepResult(cmd, 124, "", "timeout", time.monotonic() - start)

    def act(self, command: str, verify: list[str] | None = None) -> ActionResult:
        res = ActionResult(self._run(command))
        if res.command.exit_code == 0:
            for v in verify or []:
                res.verifications.append(self._run(v))
        return res
