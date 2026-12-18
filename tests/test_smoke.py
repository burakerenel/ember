"""Smoke tests: a newborn lives a few heartbeats and gets a face."""
import time

import pytest

from ember.config import Config
from ember.dna import DNA
from ember.memory import MemoryStore, importance
from ember.nebula import render_face
from ember.sandbox import Sandbox


def make_cfg(tmp_path, **kw):
    return Config(home=tmp_path / "home", sandbox_dir=tmp_path / "sandbox",
                  seconds_per_year=kw.get("spy", 60.0), allow_exec=kw.get("exec", False),
                  tutor_model="none")


def test_dna_is_unique_and_deterministic_face():
    a, b = DNA.birth("dev"), DNA.birth("dev")
    assert a.fingerprint != b.fingerprint
    fa1 = render_face(a, 128)
    fa2 = render_face(a, 128)
    fb = render_face(b, 128)
    assert fa1.tobytes() == fa2.tobytes()        # same DNA -> same face
    assert fa1.tobytes() != fb.tobytes()         # different DNA -> different face


def test_life_mode_discards_seed():
    assert DNA.birth("life").seed_hex is None
    assert DNA.birth("dev").seed_hex is not None


def test_infant_face_is_blurrier():
    d = DNA.birth("dev")
    import numpy as np
    young = np.asarray(render_face(d, 128, age_years=0.0), dtype=float)
    old = np.asarray(render_face(d, 128, age_years=10.0), dtype=float)
    assert np.abs(np.diff(young, axis=0)).mean() < np.abs(np.diff(old, axis=0)).mean()


def test_importance_weights_surprise_and_outcome():
    assert importance(1.0, -1.0, 1, 1.0) > importance(0.0, 0.0, 1, 0.0)


def test_memory_write_recall_prune(tmp_path):
    m = MemoryStore(tmp_path / "m.sqlite")
    m.write("action", "ls -la", outcome=1.0, surprise=0.8, relevance=1.0)
    m.write("action", "boring thing", outcome=0.0, surprise=0.0, relevance=0.0)
    assert m.recall("ls")[0].content == "ls -la"
    assert m.prune(0.15) == 1
    assert m.count() == 1


def test_sandbox_feedback(tmp_path):
    sb = Sandbox(tmp_path, allow_exec=True)
    assert sb.act("true", ["true"]).outcome == 1.0
    assert sb.act("true").outcome == 0.0
    assert sb.act("false").outcome == -1.0
    assert sb.act("true", ["false"]).outcome == -1.0


def test_life_loop_ticks(tmp_path):
    from ember.life import Life
    life = Life(make_cfg(tmp_path, spy=0.2, exec=True))
    vit = {"cpu": 0.5, "mem": 0.5, "temp": None}
    for _ in range(10):
        life.beat(dt=1.0, vitals=vit)
    time.sleep(0.25)
    snap = life.beat(dt=1.0, vitals=vit)          # crosses a birthday
    assert snap["memories"] > 0
    assert any(e["kind"] == "birthday" for e in life.events)
    assert (tmp_path / "home" / "lineage.json").exists()


def test_sleep_consolidates(tmp_path):
    from ember.life import Life
    life = Life(make_cfg(tmp_path, spy=60.0 * 365, exec=True))   # one Ember day per minute
    for _ in range(5):
        life.beat(dt=0.1, vitals={})
    life.body.fatigue = 1.0
    life.beat(dt=0.1, vitals={})                  # falls asleep
    assert life.body.asleep
    phases = []
    for _ in range(300):
        life.beat(dt=1.0, vitals={})
        phases.append(life.activity)
        if not life.body.asleep:
            break
    assert not life.body.asleep                   # rested and woke up
    kinds = [e["kind"] for e in life.events]
    assert "dream" in kinds and "prune" in kinds
    assert phases.index("pruning") < phases.index("sleeping")


def test_marriage_merges_instincts():
    torch = pytest.importorskip("torch")
    from ember.brain import Brain
    a, b = Brain(1), Brain(2)
    child = Brain.merge_instincts(a.net.head.lora_state(), b.net.head.lora_state(), 42)
    assert child["A"].shape == a.net.head.A.shape
    assert not torch.equal(child["A"], a.net.head.A)
