"""The real learning path on a tiny offline model: name it, and the weights know the name."""
import threading

import pytest

pytest.importorskip("transformers")
pytest.importorskip("peft")
pytest.importorskip("tokenizers")

from ember.mind import Mind  # noqa: E402
from ember.tutor import to_understanding  # noqa: E402

from tiny_lm import build_tiny_lm  # noqa: E402


def ask(mind, q):
    return "".join(mind.generate(q, threading.Event(), temperature=0, max_new_tokens=20))


def test_name_is_trained_into_weights_and_survives_restart(tmp_path):
    base = build_tiny_lm(tmp_path / "base")
    mind = Mind(str(base), tmp_path / "brain")
    assert mind.available
    assert "Nova" not in ask(mind, "Adın ne?")
    # what the tutor makes of the message (its JSON), checked against the message
    msg = "Senin adın artık Nova. Babanın adı Hamza."
    u = to_understanding({"question": False, "ember_name": "Nova", "facts": [
        {"key": "ember.name", "questions": ["Adın ne?", "What is your name?"], "answer": "Benim adım Nova."},
        {"key": "ember.father.name", "questions": ["Babanın adı ne?"], "answer": "Babamın adı Hamza."}]}, msg)
    pairs = [(l.prompt, l.answer) for l in u.facts]
    mind.learn(pairs, epochs=40, lr=3e-3)
    assert ask(mind, "Adın ne?").startswith("Benim adım Nova")
    assert ask(mind, "Babanın adı ne?").startswith("Babamın adı Hamza")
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


def test_newborn_brain_learns_who_it_is(tmp_path):
    import random
    from ember.corpus import Corpus
    from ember.knowledge import identity_lessons
    mind = Mind("newborn", tmp_path / "brain", seed=3)
    assert mind.available and mind.full_train
    assert not ask(mind, "Babanın adı ne?").startswith("Babamın adı Hamza")    # born knowing nothing
    pairs = [(q, a) for _, q, a in identity_lessons(name="Brok", father="Hamza", birthplace="İzmir")]
    corpus, rng = Corpus(1), random.Random(0)
    mind.fit(lambda: rng.choice(pairs) if rng.random() < 0.5 else corpus.sample(), steps=0, seconds=25, lr=2e-3)
    assert ask(mind, "Adın ne?").startswith("Benim adım Brok")
    assert ask(mind, "Babanın adı ne?").startswith("Babamın adı Hamza")
