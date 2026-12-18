"""The real learning path on a tiny offline model: name it, and the weights know the name."""
import threading

import pytest

pytest.importorskip("transformers")
pytest.importorskip("peft")
pytest.importorskip("tokenizers")

from ember.mind import Mind  # noqa: E402
from ember.teach import lessons_for  # noqa: E402

from tiny_lm import build_tiny_lm  # noqa: E402


def ask(mind, q):
    return "".join(mind.generate(q, threading.Event(), temperature=0, max_new_tokens=20))


def test_name_is_trained_into_weights_and_survives_restart(tmp_path):
    base = build_tiny_lm(tmp_path / "base")
    mind = Mind(str(base), tmp_path / "brain")
    assert mind.available
    assert "Nova" not in ask(mind, "Adın ne?")
    pairs = [(l.prompt, l.answer) for l in lessons_for("Senin adın artık Nova.")]
    mind.learn(pairs, epochs=40, lr=3e-3)
    assert ask(mind, "Adın ne?").startswith("Benim adım Nova")
    reborn = Mind(str(base), tmp_path / "brain")          # restart: loads the grown weights
    assert reborn.source.endswith("brain")
    assert "Nova" in ask(reborn, "What is your name?")


def test_generation_can_be_interrupted(tmp_path):
    mind = Mind(str(build_tiny_lm(tmp_path / "base")), tmp_path / "brain")
    stop = threading.Event()
    pieces = []
    for p in mind.generate("Merhaba", stop, temperature=1.0, max_new_tokens=200):
        pieces.append(p)
        stop.set()
    assert len(pieces) <= 2
