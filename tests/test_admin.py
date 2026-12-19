"""Looking after Ember: cost, report, findings, exam, switches, archive and the tool."""
import importlib.util
import io
import json
import time
from pathlib import Path

import pytest

from ember import archive
from ember.admin import curve, events, mark
from ember.config import Config
from ember.remote_tutor import RemoteTutor, make_tutor
from ember.usage import Usage, cost
from test_space import FakeMind, FakeTutor, client  # noqa: F401  (client is a fixture)

TOOL = Path(__file__).resolve().parent.parent / "tools" / "emberctl.py"


# --- cost ------------------------------------------------------------------------------
def test_tokens_become_dollars_and_survive_a_restart(tmp_path):
    u = Usage(tmp_path / "usage.json")
    t = RemoteTutor("claude", "claude-haiku-5-5", daily_questions=2, usage=u,
                    ask=lambda *_: ("Mavi.", 1_000_000, 100_000))
    assert t.answer("Gök ne?", 3) == "Mavi."
    assert u.summary()["total"]["usd"] == pytest.approx(0.10 + 0.05)
    again = Usage(tmp_path / "usage.json")                    # the day's count is not forgotten either
    t = RemoteTutor("claude", "claude-haiku-5-5", daily_questions=2, usage=again, ask=lambda *_: ("Mavi.", 1, 1))
    assert t.asked == 1 and t.answer("Gök ne?", 3) and not t.can_answer
    assert again.summary()["models"]["claude-haiku-5-5"]["calls"] == 2


def test_prices_change_on_their_day_and_unknown_ones_are_not_guessed():
    assert cost("gemini-3.6-flash", 1_000_000, 0, "2026-12-31") == 0.75
    assert cost("gemini-3.6-flash", 1_000_000, 0, "2027-01-01") == 1.50
    assert cost("some-new-model", 10, 10) is None
    u = Usage()
    u.add("some-new-model", 10, 5)
    assert u.summary()["total"]["unpriced"] == 15 and u.summary()["total"]["usd"] == 0


def test_a_declined_answer_is_still_paid_for():
    u = Usage()
    t = RemoteTutor("openai", usage=u, ask=lambda *_: ("", 100, 10))
    assert t.answer("Gök ne?", 3) is None and u.summary()["total"]["input"] == 100


def test_the_parent_answers_in_embers_language():
    seen = []
    t = RemoteTutor("claude", ask=lambda m, system, text: seen.append(system) or "Mavi.")
    t.answer("Gök ne?", 3)
    t.language = "tr"
    t.answer("Gök ne?", 3)
    assert "Turkish" not in seen[0] and "Always answer in Turkish" in seen[1]
    chain = make_tutor("claude,openai")
    chain.language = "de"
    assert [x.language for x in chain.tutors] == ["de", "de"]


# --- the report and the switches ------------------------------------------------------------
def _codes(c):
    return [f["code"] for f in c.get("/api/admin/report").json()["findings"]]


def test_the_report_says_what_needs_attention(client):  # noqa: F811
    assert "awaiting_setup" in _codes(client)
    client.post("/api/setup", json={"language": "tr", "name": "Nova", "gender": "girl"})
    rt = client.app.state.ember
    end = time.time() + 5
    while rt.feed(age=5) is None and time.time() < end:      # it is still learning its name
        time.sleep(0.02)
    r = client.get("/api/admin/report").json()
    assert r["who"]["name"] == "Nova" and r["learning"]["meals"][0]["answer"] == "Gökyüzü mavidir."
    assert "awaiting_setup" not in _codes(client) and "no_exam" in _codes(client)
    for _ in range(6):
        rt.life._emit("fed", question="q?", answer=None, before=1.0, after=None, rewarded=False)
    FakeTutor.model_name, rt.tutor.error = "fake", "no credit"
    codes = _codes(client)
    assert codes[0] == "parent_error" and "unanswered" in codes
    log = client.get("/api/admin/events?kind=fed&limit=2").json()["events"]
    assert len(log) == 2 and log[0]["t"] >= log[1]["t"] and "q?" in log[0]["line"]


def test_an_exam_is_marked_kept_and_teaches_nothing(client):  # noqa: F811
    assert client.post("/api/admin/exam", json={}).status_code == 400          # nobody to examine yet
    client.post("/api/setup", json={"language": "tr", "name": "Nova"})
    rt = client.app.state.ember
    learned = list(rt.mind.learned)
    x = client.post("/api/admin/exam", json={}).json()
    name = next(r for r in x["rows"] if r["kind"] == "ember.name")
    assert "Benim adım" in name["answer"] and 0 < name["score"] < 1             # it says a lot more than its name
    assert rt.mind.learned[:len(learned)] == learned and not any(r["question"] in dict(rt.mind.learned)
                                                                 for r in x["rows"] if r["kind"] == "fact")
    r = client.get("/api/admin/report").json()
    assert r["learning"]["exams"][-1]["score"] == x["score"] and "no_exam" not in _codes(client)


def test_switches_hold_after_a_restart_and_other_sites_cannot_flip_them(tmp_path):
    from fastapi.testclient import TestClient
    from ember.server import create_app
    cfg = Config(home=tmp_path / "home", seconds_per_day=60.0)
    app = lambda: create_app(cfg, mind_factory=FakeMind, start=False, tutor_factory=FakeTutor)
    with TestClient(app()) as c:
        assert c.post("/api/admin/pause", content='{"paused": true}',
                      headers={"content-type": "text/plain"}).status_code == 415
        assert c.post("/api/admin/pause", json={"paused": True}).json()["paused"]
        assert c.post("/api/admin/limit", json={"daily_questions": 7}).status_code == 200
        assert c.post("/api/admin/limit", json={"daily_questions": -1}).status_code == 422
    with TestClient(app()) as c:
        rt = c.app.state.ember
        assert rt.paused and rt.daily_questions == 7 and "paused" in _codes(c)


def test_a_taught_answer_is_learned(client):  # noqa: F811
    client.post("/api/setup", json={"language": "tr", "name": "Nova"})
    rt = client.app.state.ember
    assert client.post("/api/admin/teach", json={"question": " ", "answer": "x"}).status_code == 400
    assert client.post("/api/admin/teach", json={"question": "Kedi ne der?", "answer": "Miyav der."}).json()["accepted"]
    assert "Kedi ne der?" in [t["prompt"] for t in rt.life.hippocampus.traces()]


def test_marks_and_curves():
    assert mark("Benim adım Brock.", "benim adım brock") == 1
    assert mark("Işık ısıtır.", "ışık ısıtır") == 1
    assert mark("Benim adım Brock.", "") == 0 and 0 < mark("Benim adım Brock.", "Benim evim") < 1
    evs = [{"t": float(i), "kind": "practised", "loss": 2.0} for i in range(500)]
    c = curve(evs, "practised", "loss", 20)
    assert len(c) == 20 and sum(p["n"] for p in c) == 500 and all(p["value"] == 2.0 for p in c)


def test_a_broken_log_line_is_skipped(tmp_path):
    f = tmp_path / "log"
    f.write_text('{"t": 1, "kind": "a"}\nnot json\n{"t": 2, "kind": "b"}\n')
    assert [e["kind"] for e in events(f)] == ["a", "b"] and len(events(f, limit=1)) == 1
    assert events(tmp_path / "none") == []


# --- putting one away ---------------------------------------------------------------------------
def test_a_new_ember_leaves_the_old_one_whole(tmp_path):
    def home(name, fp):
        (tmp_path / f"brain_{fp}").mkdir()
        (tmp_path / f"brain_{fp}" / "model").write_text(name)
        (tmp_path / f"dna_{fp}.json").write_text("{}")
        (tmp_path / "life.log.jsonl").write_text(name)
        (tmp_path / "current.json").write_text(json.dumps({"dna": f"dna_{fp}.json", "name": name}))
    assert archive.newborn(tmp_path) is None
    (tmp_path / "usage.json").write_text("{}")
    home("Old", "aa")
    away = archive.newborn(tmp_path)
    assert away["name"] == "Old" and archive.living(tmp_path) is None
    assert sorted(p.name for p in tmp_path.iterdir()) == ["archive", "usage.json"]
    home("New", "bb")
    with pytest.raises(ValueError):
        archive.restore(tmp_path, "../x")
    archive.restore(tmp_path, away["archive"])
    assert archive.living(tmp_path)["name"] == "Old" and (tmp_path / "brain_aa" / "model").read_text() == "Old"
    assert [a["name"] for a in archive.archives(tmp_path)] == ["New"]


# --- the tool --------------------------------------------------------------------------------------
@pytest.fixture
def tool(client, monkeypatch):  # noqa: F811
    if not TOOL.exists():
        pytest.skip("tools/ is not in this image")
    spec = importlib.util.spec_from_file_location("emberctl", TOOL)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)

    def call(path, body=None, timeout=0):
        r = client.get(path) if body is None else client.post(path, json=body)
        if r.status_code >= 400:
            raise m.Trouble(str(r.json()["detail"]))
        return io.BytesIO(r.content)
    monkeypatch.setattr(m, "call", call)
    return m


def _mcp(tool, *calls):
    out = io.StringIO()
    tool.mcp(io.StringIO("\n".join(json.dumps({"jsonrpc": "2.0", **c}) for c in calls)), out)
    return [json.loads(l) for l in out.getvalue().splitlines()]


def test_an_agent_can_look_after_ember(tool):
    call = lambda i, name, **a: {"id": i, "method": "tools/call", "params": {"name": name, "arguments": a}}
    tool.post("/api/setup", language="tr", name="Nova")
    hello, listed, st, asked, bad, unknown = _mcp(
        tool, {"id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
        {"method": "notifications/initialized"}, {"id": 2, "method": "tools/list"},
        call(3, "ember_status"), call(4, "ember_ask", text="Adın ne?"), call(5, "ember_ask"), call(6, "ember_newborn"))
    assert hello["result"]["serverInfo"]["name"] == "ember"
    assert all("fn" not in t and t["inputSchema"]["type"] == "object" for t in listed["result"]["tools"])
    assert json.loads(st["result"]["content"][0]["text"])["who"]["name"] == "Nova"
    assert "Benim adım" in json.loads(asked["result"]["content"][0]["text"])["answer"]
    assert bad["result"]["isError"] and unknown["error"]                # starting over is not for agents


def test_the_command_line(tool, capsys):
    assert tool.main(["exam"]) == 1 and "setup" in capsys.readouterr().err
    assert tool.main(["setup", "--language", "tr", "--name", "Nova"]) == 0
    for cmd in (["status"], ["usage"], ["log"], ["exam"], ["--json", "status"], ["limit", "5"], ["pause"]):
        assert tool.main(cmd) == 0, cmd
    assert "Nova" in capsys.readouterr().out
    assert tool.main(["newborn", "--confirm", "Someone else"]) == 1
