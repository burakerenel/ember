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
    # circadian wave (Process C) moves both up and down by circadian_amp. With
    # these values bedtime floats around 22:00-01:00 and waking around 06:30-08:00
    # on Ember's inner clock, earlier after a hard day and later after a lazy one.
    sleep_threshold: float = 0.60
    wake_threshold: float = 0.17
    circadian_amp: float = 0.13

    # Sandbox command runner.
    sandbox_dir: Path = Path(os.environ.get("EMBER_SANDBOX", "./ember_home/sandbox"))
    command_timeout_s: float = 30.0
    # Commands are only executed for real when this is true (always true inside Docker).
    allow_exec: bool = os.environ.get("EMBER_ALLOW_EXEC", "0") == "1"

    # Memory pruning during sleep: memories below this importance that were
    # rarely recalled are forgotten.
    prune_below: float = 0.15

    # Ember's own brain. "newborn" (default): a tiny model born from scratch that
    # knows no words and grows (see newborn.py). Or any Hugging Face causal LM,
    # e.g. "HuggingFaceTB/SmolLM2-135M", to start "older", already speaking.
    base_model: str = os.environ.get("EMBER_BASE_MODEL", "newborn")
    brain_size: str = os.environ.get("EMBER_BRAIN_SIZE", "tiny")          # tiny, small, medium
    # Extra simple language (folder of .txt, e.g. TinyStories) and extra curriculum
    # (folder of .jsonl with {"age", "q", "a", "think"}). Both optional.
    corpus_dir: str | None = os.environ.get("EMBER_CORPUS") or None
    knowledge_dir: str | None = os.environ.get("EMBER_KNOWLEDGE") or None
    # While awake and idle, a newborn brain keeps listening to simple language.
    idle_learning: bool = os.environ.get("EMBER_IDLE_LEARNING", "1") == "1"

    # The tutor: a small instruct model that reads what you write and turns it
    # into training pairs for Ember (its name, its father's name, any fact).
    # "none" turns it off; then everything you write is learned as plain text at night.
    # Qwen2.5-1.5B-Instruct understands Turkish better if the machine has the memory.
    tutor_model: str = os.environ.get("EMBER_TUTOR_MODEL", "Qwen/Qwen2.5-0.5B-Instruct")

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
