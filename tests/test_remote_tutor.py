"""A parent behind an API. No network: the provider call is replaced."""
import json

import pytest

from ember.remote_tutor import RemoteTutor, TutorChain, describe, make_tutor

FACT = {"question": False, "ember_name": None, "tone": 0.2, "reply": "Tamam.", "facts": [
    {"key": "ember.father.name", "questions": ["Babanın adı ne?"], "answer": "Babamın adı Hamza."}]}


def broken(*_):
    raise RuntimeError("bad key sk-secret")


def test_a_remote_parent_reads_messages_with_the_same_checks():
    seen = []

    def ask(model, system, text):
        seen.append((model, system, text))
        return json.dumps(FACT, ensure_ascii=False)
    t = RemoteTutor("claude", ask=ask)
    u = t.read("Senin babanın adı Hamza.")
    assert [l.answer for l in u.facts] == ["Babamın adı Hamza."]
    model, system, text = seen[0]
    assert model == "claude-opus-5-5" and text == "Senin babanın adı Hamza."
    assert "Nova" in system                                  # the examples go along
    assert t.read("Senin babanın adı Ahmet.").facts == []    # not what the message said


def test_own_questions_are_capped_but_messages_are_always_read():
    t = RemoteTutor("openai", daily_questions=2, ask=lambda *_: json.dumps(FACT))
    assert t.answer("Gök ne?", 3) and t.answer("Gök ne?", 3)
    assert not t.can_answer and t.answer("Gök ne?", 3) is None
    assert t.available and t.read("Senin babanın adı Hamza.").facts
    shown = describe(TutorChain([t]))[0]
    assert shown["asked"] == shown["limit"] == 2 and shown["full"] and shown["error"] is None


def test_after_a_failure_it_rests_hides_the_key_and_recovers(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "sk-secret")
    t = RemoteTutor("gemini", ask=broken)
    assert t.answer("Gök ne?", 3) is None
    assert "sk-secret" not in t.error and not t.can_answer
    t._ask, t._rest_until = (lambda *_: "Mavi."), 0.0
    assert t.answer("Gök ne?", 3) == "Mavi." and t.error is None


def test_the_next_parent_is_asked_when_one_fails():
    chain = TutorChain([RemoteTutor("claude", ask=broken),
                        RemoteTutor("openai", ask=lambda *_: "Mavi.")])
    assert chain.answer("Gök ne?", 3) == "Mavi."
    assert chain.can_answer and "claude" in chain.error


def test_names_pick_the_provider_and_a_missing_key_is_reported(monkeypatch):
    for k in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY"):
        monkeypatch.setenv(k, "")
    t = make_tutor("claude:claude-haiku-5-5")
    assert t.model_name == "claude-haiku-5-5"
    assert not t.available and "ANTHROPIC_API_KEY" in t.error
    chain = make_tutor("claude, openai")
    assert [x.model_name for x in chain.tutors] == ["claude-opus-5-5", "gpt-6.2-sol"]


@pytest.mark.parametrize("name,module", [("claude", "anthropic"), ("openai", "openai"), ("gemini", "google.genai")])
def test_the_real_clients_can_be_built(monkeypatch, name, module):
    pytest.importorskip(module)
    for k in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY"):
        monkeypatch.setenv(k, "test")
    assert make_tutor(name).available
