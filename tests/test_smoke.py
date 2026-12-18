"""Smoke tests: a newborn lives a few heartbeats and gets a face."""
import time

import pytest

from ember.config import Config
from ember.dna import DNA
from ember.nebula import render_face


def make_cfg(tmp_path, **kw):
    return Config(home=tmp_path / "home", seconds_per_year=kw.get("spy", 60.0),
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


def test_short_term_memory_is_ram_only_and_let_go_after_sleep():
    from ember.hippocampus import Hippocampus
    from ember.teach import Lesson
    h = Hippocampus()
    a = h.add([Lesson("fact", "Adın ne?", "Benim adım Ece.", 1.0, "ember.name")])
    b = h.add([Lesson("fact", "Adın ne?", "Benim adım Nova.", 1.0, "ember.name")])   # a new name replaces it
    assert [t["answer"] for t in h.traces()] == ["Benim adım Nova."]
    h.mark_trained(b)                      # pressed in while awake: still kept for the night
    assert h.let_go() == 0 and h.waiting == 1
    h.mark_consolidated(b)                 # slept on: in the weights now
    assert h.let_go() == 1 and len(h) == 0 and a != b


def test_one_activity_at_a_time():
    from ember.activity import Activity
    act = Activity()
    with act.doing("practising") as ok:
        assert ok and act.state == "practising"
        assert not act.enter("thinking")           # no answering in the middle of practice
        assert not act.enter("consolidating")      # nor falling asleep
        with act.doing("feeding") as ok2:
            assert not ok2
    assert act.state == "awake" and act.enter("thinking")
    assert not act.enter("pruning")                # pruning only follows consolidating
    act.leave("thinking")
    assert act.enter("consolidating") and act.enter("pruning") and act.enter("sleeping")
    assert not act.enter("practising") and act.enter("awake")


def test_life_loop_ticks(tmp_path):
    from ember.life import Life
    life = Life(make_cfg(tmp_path, spy=0.2))
    vit = {"cpu": 0.5, "mem": 0.5, "temp": None}
    for _ in range(10):
        life.beat(dt=1.0, vitals=vit)
    time.sleep(0.25)
    snap = life.beat(dt=1.0, vitals=vit)          # crosses a birthday
    assert snap["activity"] in ("awake", "practising", "consolidating", "pruning", "sleeping")
    assert not any(e["kind"] == "act" for e in life.events)   # it never runs commands
    assert any(e["kind"] == "birthday" for e in life.events)
    assert (tmp_path / "home" / "lineage.json").exists()


def test_sleep_consolidates(tmp_path):
    from ember.life import Life
    life = Life(make_cfg(tmp_path, spy=60.0 * 365))   # one Ember day per minute
    for _ in range(5):
        life.beat(dt=0.1, vitals={})
    life.body.fatigue = 1.0
    assert life.doing.enter("practising")
    life.beat(dt=0.1, vitals={})                  # sleepy, but finishes what it is doing first
    assert life.body.asleep and life.activity == "practising"
    life.doing.leave("practising")
    life.beat(dt=0.1, vitals={})                  # now it falls asleep
    assert life.activity in ("consolidating", "pruning")
    phases = []
    for _ in range(300):
        life.beat(dt=1.0, vitals={})
        phases.append(life.activity)
        if not life.body.asleep:
            break
    assert not life.body.asleep                   # rested and woke up
    kinds = [e["kind"] for e in life.events]
    assert kinds.index("dream") < kinds.index("prune") and "sleeping" in phases


def test_practising_is_tiring_but_never_runs_commands(tmp_path):
    from ember.life import Life
    import ember
    from pathlib import Path
    pkg = Path(ember.__file__).parent
    assert not (pkg / "sandbox.py").exists()
    life = Life(make_cfg(tmp_path, spy=60.0 * 365))   # one Ember day per minute
    life.body.fatigue = 0.3
    life.beat(dt=1.0, vitals={})
    idle = life.body.fatigue
    assert life.doing.enter("practising")
    life.body.fatigue = 0.3
    life.beat(dt=1.0, vitals={})
    assert life.activity == "practising"
    assert life.body.fatigue >= idle


def test_journal_lines_are_readable():
    from ember import journal
    assert journal.line({"kind": "sleep", "fatigue": 0.61}, "22:10") == "[22:10] uykuya daldı, uyku baskısı 0.61"
    assert "cevap: Babamın adı Hamza." in journal.line({"kind": "answered", "thought": "", "answer": "Babamın adı Hamza."})
    assert journal.line({"kind": "unknown"}) is None


def test_gateway_forwards_to_ember():
    pytest.importorskip("httpx")
    import httpx
    from fastapi import FastAPI
    from fastapi.responses import StreamingResponse
    from fastapi.testclient import TestClient
    from ember.gateway import create_gateway

    ember = FastAPI()

    @ember.get("/api/state")
    def state(size: int = 0):
        return {"ok": True, "size": size}

    @ember.post("/api/prompt")
    def prompt():
        return StreamingResponse(iter(["data: {\"t\": \"a\"}\n\n", "data: {\"done\": true}\n\n"]),
                                 media_type="text/event-stream")

    gw = create_gateway("http://ember", transport=httpx.ASGITransport(app=ember))
    c = TestClient(gw)
    assert c.get("/api/state?size=3").json() == {"ok": True, "size": 3}
    r = c.post("/api/prompt", json={"text": "hi"})
    assert r.status_code == 200 and "done" in r.text
