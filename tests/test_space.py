"""Clock, two-process sleep, teaching, and the web API (with a fake mind)."""
import json
import math
import threading
import time

import pytest

from ember.body import Body, circadian_at
from ember.clock import LifeClock
from ember.config import Config
from ember.mood import mood
from ember.teach import find_name, is_question, lessons_for


# --- clock ------------------------------------------------------------------
def test_clock_is_wall_clock_and_slow_until_prime():
    c = LifeClock(born_at=1000.0, seconds_per_day=60)
    assert c.age(1000.0 + 60 * 365) == pytest.approx(1.0)        # one year = 365 minutes
    assert c.speed_at_age(10) == 1.0 and c.speed_at_age(33) == 1.0
    assert c.speed_at_age(43) == pytest.approx(2.0)                 # twice as fast at 43
    assert c.speed_at_age(500) == 10.0                              # capped


def test_clock_speeds_up_after_prime_and_inverts():
    c = LifeClock(born_at=0.0, seconds_per_day=1)
    year = 365.0
    young = c.age_at_elapsed(20 * year + year) - c.age_at_elapsed(20 * year)
    old = c.age_at_elapsed(c.elapsed_for_age(60) + year) - 60
    assert young == pytest.approx(1.0)
    assert old > 2.5                                                # a real year feels like ~3.7 at 60
    for a in (5, 33, 40, 70, 150):
        assert c.age_at_elapsed(c.elapsed_for_age(a)) == pytest.approx(a, rel=1e-9)
    ages = [c.age_at_elapsed(e * year) for e in range(0, 120)]
    assert all(b > a for a, b in zip(ages, ages[1:]))               # monotonic, continuous


def test_clock_same_on_every_machine():
    a = LifeClock(born_at=0.0, seconds_per_day=60)
    b = LifeClock(born_at=0.0, seconds_per_day=60)
    assert a.age(123456.0) == b.age(123456.0)


# --- two-process sleep ----------------------------------------------------------
def test_sleep_pressure_rises_awake_and_drains_asleep():
    b = Body(resilience=0.5)
    days = 0.0
    while not b.asleep and days < 3:
        b.tick(1, 0.0, {}, dt_days=0.01, circadian=circadian_at(days % 1))
        days += 0.01
    assert b.asleep and 0.3 < days < 1.5                            # sleeps within the first day
    slept = 0.0
    while b.asleep:
        b.tick(1, 0.0, {}, dt_days=0.01, circadian=circadian_at(days % 1))
        days += 0.01
        slept += 0.01
    assert 0.1 < slept < 0.7                                         # a night, not a coma


def test_effort_spends_the_learning_budget():
    lazy, busy = Body(), Body()
    for _ in range(20):
        lazy.tick(1, 0.0, {}, dt_days=0.01)
        busy.tick(1, 1.0, {}, dt_days=0.01)
    assert busy.capacity < lazy.capacity


def test_circadian_holds_sleep_off_in_the_afternoon():
    b = Body(fatigue=0.75)
    assert b.tick(1, 0, {}, dt_days=0.0, circadian=circadian_at(16 / 24)) is None   # afternoon: stays up
    assert b.tick(1, 0, {}, dt_days=0.0, circadian=circadian_at(4 / 24)) == "sleep"  # before dawn: sleeps


# --- teaching and mood --------------------------------------------------------------
@pytest.mark.parametrize("text,name", [
    ("Senin adın artık Nova.", "Nova"), ("Adın Işık olsun", "Işık"), ("sana Deniz diyeceğim", "Deniz"),
    ("Your name is Orion", "Orion"), ("adın ne?", None), ("Bugün hava güzel.", None)])
def test_find_name(text, name):
    assert find_name(text) == name


def test_questions_teach_nothing_statements_do():
    assert is_question("Nasılsın") and lessons_for("Nasılsın?") == []
    kinds = {l.kind for l in lessons_for("Senin adın artık Nova.")}
    assert kinds == {"identity"}
    assert any(l.answer == "Benim adım Nova." for l in lessons_for("Adın Nova olsun"))
    assert lessons_for("Ateş sıcaktır.")[0].kind == "teaching"


def test_mood_gets_sad_and_stressed_as_time_rushes():
    young = mood(0.0, 0.3, 0.0, 0.0, 0.2, False)
    old = mood(0.5, 0.3, 0.9, 0.5, 0.0, False)
    assert old["valence"] < young["valence"] and old["sadness"] > young["sadness"]
    assert mood(0, 0, 0, 0, 0, True)["label"] == "uykuda"


# --- web API ---------------------------------------------------------------------------
class FakeMind:
    """Stands in for the language model: answers with its name and 'learns' slowly."""
    def __init__(self, base, weights, seed):
        self.name = "?"
        self.error = None
        self.learned = []

    available = True

    def generate(self, prompt, stop, temperature, max_new_tokens):
        for w in ["Benim ", "adım ", self.name, ".", " ve", " çok", " uzun", " bir", " cümle"]:
            if stop.is_set():
                return
            time.sleep(0.02)
            yield w

    def learn(self, pairs, epochs=1, lr=1e-3, progress=None):
        time.sleep(0.2)
        for p, a in pairs:
            if a.startswith("Benim adım "):
                self.name = a.split()[-1].rstrip(".")
        self.learned += pairs
        if progress:
            progress(1.0, 0.1)
        return 0.1


@pytest.fixture
def client(tmp_path):
    pytest.importorskip("fastapi")
    from fastapi.testclient import TestClient
    from ember.server import create_app
    cfg = Config(home=tmp_path / "home", sandbox_dir=tmp_path / "sb", seconds_per_day=60.0)
    app = create_app(cfg, mind_factory=FakeMind, start=False)
    with TestClient(app) as c:
        yield c


def _events(resp):
    return [json.loads(l[6:]) for l in resp.text.splitlines() if l.startswith("data: ")]


def test_state_and_face(client):
    s = client.get("/api/state").json()
    for k in ("age", "time_speed", "mood", "status_label", "sleep_pressure", "circadian", "capacity"):
        assert k in s
    assert s["time_speed"] == 1.0 and s["last_answer"] == ""
    r = client.get("/api/face.png?size=96")
    assert r.status_code == 200 and r.content[:4] == b"\x89PNG"


def test_naming_pauses_and_trains_into_weights(client):
    rt = client.app.state.ember
    evs = _events(client.post("/api/prompt", json={"text": "Senin adın artık Nova."}))
    assert evs[-1]["done"] and evs[-1]["learning"] and evs[-1]["name"] == "Nova"
    assert client.get("/api/state").json()["status"] == "learning"
    assert client.post("/api/prompt", json={"text": "Adın ne?"}).status_code == 409   # busy learning
    for _ in range(100):
        if not rt.learning:
            break
        time.sleep(0.05)
    answer = "".join(e.get("t", "") for e in _events(client.post("/api/prompt", json={"text": "Adın ne?"})))
    assert answer.startswith("Benim adım Nova.")       # comes from the (fake) weights, not a prompt note
    assert rt.mind.learned and all("Nova" in a for _, a in rt.mind.learned if a.startswith("Benim"))


def test_interrupt_cuts_the_answer(client):
    rt = client.app.state.ember
    gen = rt.prompt("Bir şey anlat")
    first = next(gen)
    assert rt.interrupt()
    rest = list(gen)
    assert rest[-1]["done"] and rest[-1]["interrupted"]
    assert len(rt.last_answer) < len("Benim adım ?. ve çok uzun bir cümle")


def test_statements_wait_for_sleep_then_get_pruned(client):
    rt = client.app.state.ember
    _events(client.post("/api/prompt", json={"text": "Ateş sıcaktır, dokunma."}))
    assert client.get("/api/state").json()["lessons_pending"] == 2
    life = rt.life
    life.body.fatigue = 1.0
    seen = []
    for _ in range(400):
        life.beat(dt=1.0, vitals={})
        seen.append(client.get("/api/state").json()["status"])
        if not life.body.asleep and "sleeping" in seen:
            break
        time.sleep(0.005)
    assert {"consolidating", "pruning", "sleeping"} <= set(seen)
    assert rt.mind.learned and client.get("/api/state").json()["lessons_pending"] == 0
