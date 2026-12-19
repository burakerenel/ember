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
from ember.teach import Lesson, understand
from ember.tutor import extract_json, grounded, to_understanding


# --- clock ------------------------------------------------------------------
def test_clock_is_wall_clock_and_steady():
    c = LifeClock(born_at=1000.0, seconds_per_day=60)
    assert c.age(1000.0 + 60 * 365) == pytest.approx(1.0)        # one year = 365 minutes
    year = 60 * 365.0
    # a year lasts the same at every age
    assert c.age_at_elapsed(81 * year) - c.age_at_elapsed(80 * year) == pytest.approx(1.0)
    for a in (5, 33, 40, 70, 150):
        assert c.age_at_elapsed(c.elapsed_for_age(a)) == pytest.approx(a, rel=1e-9)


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


def _nights(effort_workloads, res=0.5):
    """Live day by day; return (bedtime, wake time) in hours for each night."""
    b, phase, dt, out, bed = Body(resilience=res), 7 / 24, 1 / 1440, [], None
    for wl in effort_workloads:
        for _ in range(1440):
            ch = b.tick(1, 0 if b.asleep else wl, {}, dt_days=dt, circadian=circadian_at(phase))
            if ch == "sleep":
                bed = phase * 24
            elif ch == "wake" and bed is not None:
                out.append((bed, phase * 24))
            phase = (phase + dt) % 1
    return out


def at_night(h):
    return h >= 20.5 or h < 2


def test_sleep_lands_at_night_and_floats_with_the_day():
    nights = _nights([0.8] * 10)
    assert len(nights) >= 9
    for bed, wake in nights:
        assert at_night(bed), bed                 # bedtime in the evening, never in the daytime
        assert 5.5 <= wake <= 9, wake             # up in the morning
    hard = _nights([0.8] * 5 + [1.5, 0.8])[-1][0]
    lazy = _nights([0.8] * 5 + [0.0, 0.8])[-1][0]
    late = lambda h: h + 24 if h < 12 else h
    assert late(hard) < late(lazy)                 # a hard day: earlier to bed


def test_nap_on_request():
    b = Body(fatigue=0.4)
    b.asleep = True                                # the sleep button
    assert b.tick(1, 0, {}, dt_days=0.5, circadian=circadian_at(14 / 24)) == "wake"


# --- understanding what the user writes (the tutor) ----------------------------
def test_tutor_json_is_checked_against_the_message():
    msg = "Senin adın Brok. Senin babanın adı Hamza."
    raw = 'Tamam: {"question": false, "ember_name": "Brok", "facts": [' \
          '{"key": "ember.name", "questions": ["Adın ne?"], "answer": "Benim adım Brok."},' \
          '{"key": "ember.father.name", "questions": ["Babanın adı ne?"], "answer": "Babamın adı Hamza."},' \
          '{"key": "ember.mother.name", "questions": ["Annenin adı ne?"], "answer": "Annemin adı Ayşe."}],' \
          '"reply": "Tamam, adım Brok."} ...'
    u = to_understanding(extract_json(raw), msg)
    assert u.name == "Brok" and not u.is_question
    answers = {l.answer for l in u.facts}
    assert answers == {"Benim adım Brok.", "Babamın adı Hamza."}     # the invented mother is dropped
    assert grounded("Babamın adı Hamza.", msg, ["Babanın adı ne?"])
    assert not grounded("Babamın adı Ahmet.", msg, ["Babanın adı ne?"])


def test_questions_teach_nothing_and_no_tutor_means_plain_text():
    q = to_understanding({"question": True, "ember_name": None, "facts": [], "reply": "Bilmiyorum."}, "Adın ne?")
    assert q.is_question and q.lessons == [] and q.name is None
    u = understand("Ateş sıcaktır.", tutor=None)
    assert [l.kind for l in u.lessons] == ["teaching"] and u.name is None


def test_mood_gets_sad_and_stressed_as_time_rushes():
    young = mood(0.0, 0.3, 0.0, 0.2, False)
    old = mood(0.5, 0.3, 0.5, 0.0, False)
    assert old["valence"] < young["valence"] and old["sadness"] > young["sadness"]
    assert mood(0, 0, 0, 0, True)["label"] == "uykuda"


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

    def learn(self, pairs, epochs=1, lr=1e-3, progress=None, stop=None):
        if stop is not None and stop.is_set():
            return None
        time.sleep(0.05)
        for p, a in pairs:
            if a.startswith("Benim adım "):
                self.name = a.split()[-1].rstrip(".")
        self.learned += pairs
        if progress:
            progress(1.0, 0.1)
        return 0.1


    def continue_text(self, text, max_new_tokens=24, temperature=0.7):
        if text.strip() == "User:":
            return " Adın ne?"                   # a question its own weights come up with
        if "adın" in text.lower():
            return f" Benim adım {self.name}."
        return " Bilmiyorum."

    def loss(self, prompt, answer):
        return 0.5 if self.name in answer else 2.0

    def surprise(self, context, text):
        return 1.0


class FakeTutor:
    """Stands in for the tutor model: returns the JSON a tutor would write."""
    available, loading, error = True, False, None
    ANSWERS = {
        "Senin adın artık Nova.": {"question": False, "ember_name": "Nova", "facts": [
            {"key": "ember.name", "questions": ["Adın ne?", "Sen kimsin?"], "answer": "Benim adım Nova."}],
            "reply": "Tamam."},
        "Senin babanın adı Hamza.": {"question": False, "ember_name": None, "facts": [
            {"key": "ember.father.name", "questions": ["Babanın adı ne?"], "answer": "Babamın adı Hamza."}],
            "reply": "Tamam."},
        "Ateş sıcaktır, dokunma.": {"question": False, "ember_name": None, "facts": [], "reply": "Tamam."},
        "Yanlış söyledin.": {"question": False, "ember_name": None, "facts": [], "tone": -0.8},
    }

    def __init__(self, model):
        self.read_count = 0

    def answer(self, question, age):
        return "Gökyüzü mavidir."

    def read(self, text):
        self.read_count += 1
        obj = self.ANSWERS.get(text, {"question": True, "ember_name": None, "facts": []})
        return to_understanding(obj, text)


@pytest.fixture
def client(tmp_path):
    pytest.importorskip("fastapi")
    from fastapi.testclient import TestClient
    from ember.server import create_app
    cfg = Config(home=tmp_path / "home", seconds_per_day=60.0)
    app = create_app(cfg, mind_factory=FakeMind, start=False, tutor_factory=FakeTutor)
    with TestClient(app) as c:
        yield c


def _events(resp):
    return [json.loads(l[6:]) for l in resp.text.splitlines() if l.startswith("data: ")]


def test_state_and_face(client):
    s = client.get("/api/state").json()
    for k in ("age", "mood", "status_label", "sleep_pressure", "circadian", "capacity"):
        assert k in s
    assert s["last_answer"] == ""
    r = client.get("/api/face.png?size=96")
    assert r.status_code == 200 and r.content[:4] == b"\x89PNG"


def test_any_fact_is_understood_and_trained_at_once(client):
    rt = client.app.state.ember
    evs = _events(client.post("/api/prompt", json={"text": "Senin adın artık Nova."}))
    assert evs[-1]["done"] and evs[-1]["name"] == "Nova"          # read and learned right after answering
    assert rt.tutor.read_count == 1
    answer = "".join(e.get("t", "") for e in _events(client.post("/api/prompt", json={"text": "Adın ne?"})))
    assert answer.startswith("Benim adım Nova.")       # comes from the (fake) weights, not a prompt note
    _events(client.post("/api/prompt", json={"text": "Senin babanın adı Hamza."}))
    learned = {(p, a) for p, a in rt.mind.learned}
    assert ("Babanın adı ne?", "Babamın adı Hamza.") in learned  # not only names: any fact
    assert client.get("/api/state").json()["name"] == "Nova"
    facts = [t for t in rt.life.hippocampus.traces() if t["kind"] == "fact"]   # short-term, in RAM
    assert {t["key"] for t in facts} == {"ember.name", "ember.father.name"}
    assert not list((rt.cfg.home).glob("*.sqlite"))           # nothing of what it learns is on disk


def test_a_message_is_never_refused_while_learning(client):
    """The turning reflex: it finishes the step it is on, then listens and answers."""
    import threading
    import time
    rt = client.app.state.ember
    assert rt.life.doing.enter("learning")
    gen = rt.prompt("Adın ne?")
    first = next(gen)
    assert first == {"waiting": "dinliyor, birazdan bakacak"}
    assert rt.calling.is_set()
    assert client.get("/api/state").json()["status"] == "listening"

    def finish_step():
        time.sleep(0.2)
        rt.life.doing.leave("learning")         # the step it was on is done
    threading.Thread(target=finish_step).start()
    rest = list(gen)
    assert rest[-1]["done"] and "".join(e.get("t", "") for e in rest)
    assert not rt.calling.is_set() and not rt.listening


def test_training_stops_after_the_step_it_is_on(client):
    rt = client.app.state.ember
    rt.calling.set()
    try:
        ids = rt.life.hippocampus.add([Lesson("fact", "Kedi ne der?", "Miyav der.", 1.0)])
        assert not rt.learn_now(ids)
        assert ids[0] in rt._pending                     # finished after it answers
        assert not rt.life.hippocampus.traces(ids=ids)[0]["trained"]
        assert rt.life.doing.free
    finally:
        rt.calling.clear()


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
    assert client.get("/api/state").json()["lessons_pending"] == 1     # no fact in it: waits for the night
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
    assert client.get("/api/state").json()["lessons_pending"] == 0
    assert len(life.hippocampus) == 0                    # slept on, then let go from RAM
    learned = rt.mind.learned
    assert any("Ateş sıcaktır" in p + a for p, a in learned)
    # replay: a question its own weights asked, answered by its own weights; none written by hand
    assert any(a.startswith("Benim adım") for _, a in learned)


# --- curriculum, thinking, feeding ---------------------------------------------
def test_curriculum_grows_with_age_and_math_is_right():
    import random
    import re
    from ember.knowledge import Knowledge, age_lessons, math_lesson
    k = Knowledge(1)
    assert len(k.open_facts(3)) < len(k.open_facts(10)) < len(k.open_facts(18))
    rng = random.Random(0)
    for age in (3, 5, 8, 12, 16):
        for _ in range(50):
            q, a = math_lesson(age, rng)
            if "Cevap:" in a:
                thought, ans = a.split("Cevap:")
                assert thought.startswith("Düşünce:")
                last = re.findall(r"= (-?[\d.]+)\.?\s*$", thought.strip())
                if last and "x =" not in ans:
                    assert ans.split()[0].strip(".") == last[0].rstrip(".")
    assert "7 yaşındayım." in {a for _, _, a in age_lessons(7)}


def test_thinking_is_split_from_the_answer():
    from ember.server import split_thought
    assert split_thought("Düşünce: 3 + 4 = 7. Cev") == ("3 + 4 = 7.", "")
    assert split_thought("Düşünce: 3 + 4 = 7. Cevap: 7") == ("3 + 4 = 7.", "7")
    assert split_thought("Merhaba!") == ("", "Merhaba!")


def test_birth_shortcut_is_gone(client):
    assert client.post("/api/birth", json={"age": 5}).status_code in (404, 405)


def test_mind_endpoints_without_a_real_model(client):
    assert client.get("/api/mind/concepts").json()["available"] is False
    assert client.get("/api/mind/layers").json()["available"] is False


def test_chemistry_dials_rise_and_fade_slowly():
    from ember.chemistry import Chemistry
    c = Chemistry(at=1000.0)
    half = c.half_life["octopamine"]                  # a gene, not a constant
    c.pulse("octopamine", 0.5, now=1000.0)
    assert abs(c.octopamine - 0.5) < 1e-9
    c.decay(1000.0 + half)                            # one half-life later
    assert abs(c.octopamine - 0.25) < 1e-6
    c.pulse("dopamine", 2.0, now=1000.0 + half)       # saturates at 1
    assert c.dopamine == 1.0 and c.unease == 0.0
    c.pulse("dopamine", -0.5, now=1000.0 + half)      # inhibition damps it
    assert abs(c.dopamine - 0.5) < 1e-6


def test_senses_habituate_sensitise_and_learn():
    from ember.body import Body
    from ember.chemistry import Chemistry
    from ember.genes import midpoint
    from ember.senses import Senses
    g = midpoint()
    s, body = Senses(g), Body(genes=g)
    first = s.feel({"touch": 1.0}, body, Chemistry(genes=g), now=0.0)["octopamine"]
    second = s.feel({"touch": 1.0}, body, Chemistry(genes=g), now=1.0)["octopamine"]
    assert 0 < second < first                          # habituation: the same touch again counts less
    later = s.feel({"touch": 1.0}, body, Chemistry(genes=g), now=5000.0)["octopamine"]
    assert later > second                              # and it recovers with time
    tired = Body(genes=g, fatigue=0.9)
    fresh_s, tired_s = Senses(g), Senses(g)
    assert (tired_s.feel({"touch": 1.0}, tired, Chemistry(genes=g), now=0.0)["octopamine"]
            < fresh_s.feel({"touch": 1.0}, body, Chemistry(genes=g), now=0.0)["octopamine"])   # body state
    s2 = Senses(g)
    w0 = s2.W["unease"]["touch"]
    for t in range(6):                                 # every touch is followed by a harsh tone
        s2.feel({"touch": 1.0}, body, Chemistry(genes=g), now=1000.0 * t)
        s2.feel({"harsh": 1.0}, body, Chemistry(genes=g), now=1000.0 * t + 5)
    assert s2.W["unease"]["touch"] > w0                # a touch alone now makes it a little uneasy
    assert s2.sensitised > 0
    before = s2.W["unease"]["touch"]
    s2.sleep()                                         # a night: drifts back toward the innate wiring
    assert abs(s2.W["unease"]["touch"] - w0) < abs(before - w0)


def test_genes_are_inherited_with_mutation():
    from ember.dna import DNA
    a, b = DNA.birth("dev"), DNA.birth("dev")
    kids = [DNA.combine(a, b) for _ in range(20)]
    for k in ("bpm_rest", "w_touch_octopamine", "half_unease", "hunger_rate"):
        assert all(kid.genes[k] in (a.genes[k], b.genes[k]) or abs(kid.genes[k] - a.genes[k]) > 0
                   for kid in kids)
    assert any(any(kid.genes[k] not in (a.genes[k], b.genes[k]) for k in kid.genes) for kid in kids)


def test_a_message_is_a_touch_and_a_harsh_tone_makes_it_uneasy(client):
    rt = client.app.state.ember
    rt.chem.levels.update(octopamine=0.0, unease=0.0)
    _events(client.post("/api/prompt", json={"text": "Merhaba"}))
    st = client.get("/api/state").json()
    levels = {c["key"]: c["level"] for c in st["chemicals"]}
    assert levels["octopamine"] > 0.15                # touched (how much is up to its genes and body)
    rt.digest("Yanlış söyledin.")
    assert rt.chem.unease > 0.2                        # the parent read the tone, no keyword rules


def test_temperature_is_felt_against_a_gene():
    from ember.body import Body
    from ember.genes import midpoint
    g = midpoint()
    b = Body(genes=g)
    b.tick(1.0, vitals={"cpu": 0.1, "mem": 0.1, "celsius": g["pref_celsius"] + 3 * g["temp_tolerance"]})
    assert b.warm > 0.7 and b.cool == 0.0
    assert b.stress >= g["heat_stress"] * b.warm - 1e-9           # too warm weighs on it
    hot_effort = b.effort()
    b.tick(1.0, vitals={"celsius": g["pref_celsius"] - g["temp_tolerance"]})
    assert b.cool == 0.5 and b.warm == 0.0 and b.effort() < hot_effort
    b.tick(1.0, vitals={"celsius": None})                       # no sensor: no sense, nothing made up
    assert b.celsius is None and b.warm == b.cool == 0.0


def test_taste_sweet_bland_bitter():
    from ember.taste import taste

    class M:
        available = True
        def __init__(self, own, losses):
            self.own, self.losses = own, losses
        def continue_text(self, text, max_new_tokens=24, temperature=0.7):
            return " " + self.own
        def loss(self, prompt, answer):
            return self.losses.get(answer, 1.0)

    bland = taste(M("Paris.", {"Paris.": 0.5}), "Fransa'nın başkenti?", "Paris.", usual=1.0)
    assert bland.sweet == bland.bitter == 0.0                   # it knew it already
    sweet = taste(M("bilmem", {"Ankara.": 3.0, "bilmem": 2.5}), "Başkent?", "Ankara.", usual=1.0)
    assert sweet.sweet > 0.5 and sweet.bitter == 0.0            # news, and no firm belief of its own
    bitter = taste(M("Ember.", {"Nova.": 3.0, "Ember.": 0.2}), "Adın ne?", "Nova.", usual=1.0)
    assert bitter.bitter > bitter.sweet > 0                     # news that contradicts what it is sure of


def test_typing_is_smelled_and_heard_not_kept(client):
    rt = client.app.state.ember
    r = client.post("/api/typing", json={"draft": "Senin adın", "gaps": [0.2, 0.22, 0.18, 0.21]}).json()
    assert 0.0 < r["scent"] <= 1.0
    for _ in range(20):                                         # it learns its parent's rhythm
        r = client.post("/api/typing", json={"draft": "", "gaps": [0.2, 0.21, 0.19]}).json()
    assert r["strange"] < 0.3
    r = client.post("/api/typing", json={"draft": "", "gaps": [0.02, 0.03, 0.02]}).json()
    assert r["strange"] > 0.5                                   # a much faster song is strange
    st = client.get("/api/state").json()
    assert st["status"] in ("orienting", "startled") and "antenna" in st   # a strange song can make it flinch
    assert "Senin adın" not in json.dumps(rt.antenna.to_json())    # the draft is not kept


def test_startle_stops_learning_and_marks_what_to_avoid(client):
    rt = client.app.state.ember
    rt.mind.vector = lambda text: [1.0, 0.0, 0.5] if "ateş" in text.lower() else [0.0, 1.0, 0.0]
    rt.genes["startle"] = 0.01
    rt.feel(about="Ateş yakar mı?", bitter=1.0)
    assert rt.startle.is_set() and rt.startled
    assert rt._train([{"id": None, "prompt": "a", "answer": "b"}], 1, stop=rt.calling) is False  # flinched
    assert rt._repel("Ateşe dokunur muyuz?", "") > rt._repel("Kedi ne yer?", "")
    rt.feel(about="ateş", bitter=1.0)
    rt.genes["avoid_repeat"] = 2
    assert rt.avoidance.to_settle()                      # again and again: tonight into the weights


def test_compound_eye_sees_change_not_pictures():
    import random as _r
    from ember.eye import Eye
    from ember.genes import midpoint
    eye = Eye(midpoint(), _r.Random(1))
    a = [1.0] * 64
    assert eye.see(a) == {"looming": 0.0, "drift": 0.0}  # nothing to compare yet
    for _ in range(5):                                   # a slow, steady drift
        a = [x + 0.05 for x in a]
        seen = eye.see(a)
    assert seen["drift"] > seen["looming"]
    loom = eye.see([-5.0] * 64)                          # the subject jumps: a shadow
    assert loom["looming"] > seen["looming"] * 2


def test_sleep_tends_the_most_used_first(client):
    rt = client.app.state.ember
    order = rt.groom_order([
        {"id": 1, "prompt": "nadir", "trained": 0, "heard": 1, "used": 0, "sweet": 0.0, "bitter": 0.5},
        {"id": 2, "prompt": "sık", "trained": 2, "heard": 2, "used": 6, "sweet": 0.3, "bitter": 0.0},
    ])
    assert [t["prompt"] for t in order] == ["sık", "nadir"]


def test_exploring_is_a_state_and_calm_makes_it_likelier(client):
    rt = client.app.state.ember
    rt.chem.levels.update(octopamine=0.0, unease=0.0)
    rt.life.body.hunger = 0.0
    calm = rt.wants_to_explore()
    rt.chem.levels.update(unease=0.9)
    assert rt.wants_to_explore() < calm                  # uneasy: it does not wander
    from ember.activity import EXPLORING, TRANSITIONS
    assert EXPLORING in TRANSITIONS["awake"]


# --- setup: language, name, gender ------------------------------------------------
def _learned(rt, seconds=5.0):
    """What the mind was taught, once the lesson given at setup has been pressed in."""
    end = time.time() + seconds
    while time.time() < end and not rt.mind.learned:
        time.sleep(0.02)
    time.sleep(0.1)
    return {a for _, a in rt.mind.learned}


def test_a_newborn_waits_for_setup_then_lives_in_one_language(client):
    rt = client.app.state.ember
    s = client.get("/api/state").json()
    assert s["setup"] == {"done": False, "awaiting": True, "language": None, "gender": None}
    rt.life.dna.born_at -= 5000                        # it waited a while before anyone named it
    assert client.post("/api/setup", json={"language": "xx"}).status_code == 400
    r = client.post("/api/setup", json={"language": "de", "name": "  Nova ", "gender": "girl"}).json()
    assert r == {"ok": True, "name": "Nova", "language": "de", "gender": "girl"}
    s = client.get("/api/state").json()
    assert s["name"] == "Nova" and s["setup"] == {"done": True, "awaiting": False, "language": "de", "gender": "girl"}
    assert s["age"]["total_days"] == 0                 # its life starts when it is named
    assert {"Ich heiße Nova.", "Ich bin ein Mädchen."} <= _learned(rt)
    # from now on everything it hears is German
    turkish, english = set("ığşİ"), {"the", "is", "What", "How"}
    for _ in range(200):
        for q, a in (rt.corpus.sample(), rt.knowledge.sample(12)):
            assert not turkish & set(q + a) and not english & set((q + " " + a).split())
    assert all(a.endswith("Jahre alt.") for _, _, a in __import__("ember.knowledge").knowledge.age_lessons(3, "de"))


def test_setup_keeps_an_older_ember_and_its_age(tmp_path):
    pytest.importorskip("fastapi")
    from fastapi.testclient import TestClient
    from ember.server import create_app
    cfg = Config(home=tmp_path / "home", seconds_per_day=60.0)
    with TestClient(create_app(cfg, mind_factory=FakeMind, start=False, tutor_factory=FakeTutor)) as c:
        rt = c.app.state.ember
        rt.life.dna.born_at -= 60 * 365 * 3            # three years old, from before the setup existed
        rt.life.clock.born_at = rt.life.dna.born_at
        rt.life.dna.save(cfg.home / f"dna_{rt.life.dna.fingerprint}.json")
        rt.name, rt.awaiting_setup = "Ember", False
        rt._save_state()
        state = json.loads((cfg.home / "current.json").read_text())
        for k in ("language", "gender", "setup", "awaiting_setup"):
            state.pop(k)                               # what an older current.json looks like
        (cfg.home / "current.json").write_text(json.dumps(state))
    with TestClient(create_app(cfg, mind_factory=FakeMind, start=False, tutor_factory=FakeTutor)) as c:
        s = c.get("/api/state").json()
        assert s["setup"] == {"done": False, "awaiting": False, "language": None, "gender": None}
        assert s["name"] == "Ember" and s["age"]["years"] == 3
        c.post("/api/setup", json={"language": "tr", "gender": "boy"})
        s = c.get("/api/state").json()
        assert s["name"] == "Ember" and s["age"]["years"] == 3 and s["setup"]["language"] == "tr"
        assert "Ben bir erkeğim." in _learned(c.app.state.ember)


def test_thoughts_split_in_every_language():
    from ember.server import split_thought
    assert split_thought("Thought: 3 + 4 = 7. Answer: 7") == ("3 + 4 = 7.", "7")
    assert split_thought("Gedanke: 3 + 4 = 7. Antw") == ("3 + 4 = 7.", "")
    assert split_thought("Ged") == ("", "")


def test_state_shows_the_parent_and_the_last_meals(client):
    rt = client.app.state.ember
    s = client.get("/api/state").json()
    assert s["meals"] == [] and s["reading"] is False and len(s["tutor"]["parents"]) == 1
    rt.feed(age=5)
    meal = client.get("/api/state").json()["meals"][0]
    assert meal["question"] and meal["answer"] == "Gökyüzü mavidir."
