"""Runtime configuration for an Ember individual.

Everything is plain data so it can be loaded from env vars or a JSON file
without pulling in extra dependencies.
"""
from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class Config:
    # Where this individual keeps its state (memory DB, lineage, faces, logs).
    home: Path = Path(os.environ.get("EMBER_HOME", "./ember_home"))

    # "dev": the DNA seed is recorded so a life can be replayed for debugging.
    # "life": the seed is discarded after birth; the individual is unrepeatable.
    mode: str = os.environ.get("EMBER_MODE", "dev")

    # How many real seconds one year of Ember life lasts.
    seconds_per_year: float = float(os.environ.get("EMBER_SECONDS_PER_YEAR", "60"))

    # Base heartbeat in beats per minute while calm and awake.
    base_bpm: float = 60.0

    # Fatigue (0..1) above which the individual falls asleep, and below which it wakes.
    sleep_threshold: float = 0.8
    wake_threshold: float = 0.2

    # Sandbox command runner.
    sandbox_dir: Path = Path(os.environ.get("EMBER_SANDBOX", "./ember_home/sandbox"))
    command_timeout_s: float = 30.0
    # Commands are only executed for real when this is true (always true inside Docker).
    allow_exec: bool = os.environ.get("EMBER_ALLOW_EXEC", "0") == "1"

    # Memory pruning during sleep: memories below this importance that were
    # rarely recalled are forgotten.
    prune_below: float = 0.15

    # Base language model. Default: SmolLM2-135M, small enough to be "born dumb"
    # and grow. Swap for any Hugging Face causal LM (e.g. a ~2B model) via env var.
    base_model: str = os.environ.get("EMBER_BASE_MODEL", "HuggingFaceTB/SmolLM2-135M")

    extra: dict = field(default_factory=dict)

    def ensure_dirs(self) -> None:
        self.home.mkdir(parents=True, exist_ok=True)
        self.sandbox_dir.mkdir(parents=True, exist_ok=True)

    def to_json(self) -> str:
        d = asdict(self)
        d["home"] = str(self.home)
        d["sandbox_dir"] = str(self.sandbox_dir)
        return json.dumps(d, indent=2)
