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

    # Time. Age follows the wall clock so every machine ages the same.
    # How many real seconds one Ember day lasts while young (before prime_age).
    seconds_per_day: float = float(os.environ.get("EMBER_SECONDS_PER_DAY", "60"))
    # Optional override in years (kept for old setups); wins over seconds_per_day.
    seconds_per_year: float | None = (float(os.environ["EMBER_SECONDS_PER_YEAR"])
                                      if os.environ.get("EMBER_SECONDS_PER_YEAR") else None)
    # After this age time starts to feel (and run) faster: speed = 1 + accel * (age - prime).
    prime_age: float = float(os.environ.get("EMBER_PRIME_AGE", "33"))
    time_accel: float = float(os.environ.get("EMBER_TIME_ACCEL", "0.1"))
    max_time_speed: float = float(os.environ.get("EMBER_MAX_TIME_SPEED", "10"))

    # Base heartbeat in beats per minute while calm and awake.
    base_bpm: float = 60.0

    # Two-process sleep: mean thresholds for sleep pressure (Process S); the
    # circadian wave (Process C) moves both up and down by circadian_amp.
    sleep_threshold: float = 0.72
    wake_threshold: float = 0.22
    circadian_amp: float = 0.12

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

    # Language learning (pause -> LoRA -> merge into the base weights -> resume).
    learn_epochs: int = int(os.environ.get("EMBER_LEARN_EPOCHS", "6"))
    learn_lr: float = float(os.environ.get("EMBER_LEARN_LR", "1e-3"))
    max_new_tokens: int = int(os.environ.get("EMBER_MAX_NEW_TOKENS", "120"))

    # Local web API.
    host: str = os.environ.get("EMBER_HOST", "0.0.0.0")
    port: int = int(os.environ.get("EMBER_PORT", "8000"))

    extra: dict = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.seconds_per_year is not None:
            self.seconds_per_day = self.seconds_per_year / 365.0
        else:
            self.seconds_per_year = self.seconds_per_day * 365.0

    def ensure_dirs(self) -> None:
        self.home.mkdir(parents=True, exist_ok=True)
        self.sandbox_dir.mkdir(parents=True, exist_ok=True)

    def to_json(self) -> str:
        d = asdict(self)
        d["home"] = str(self.home)
        d["sandbox_dir"] = str(self.sandbox_dir)
        return json.dumps(d, indent=2)
