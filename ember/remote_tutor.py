"""A parent behind an API: Claude, OpenAI or Gemini.

A child learns whatever its parent says, so a wiser parent teaches truer things.
``EMBER_TUTOR_MODEL`` picks it: ``claude``, ``openai`` or ``gemini``, optionally with
a model (``claude:claude-haiku-5-5``), or a comma-separated list where the next one is
asked when the one before it fails. Anything else is a local Hugging Face model.

The prompts and the checks on the answer are those of the local tutor. With a remote
parent, every message to Ember and every question it asks go to that provider.

Ember asks questions on its own whenever it is hungry, and each one costs money, so
those are capped per day. A message a person wrote is always read. After a failed call
Ember stops asking for a while and practises instead.
"""
from __future__ import annotations

import logging
import os
import threading
import time

from .teach import Understanding
from .tutor import Tutor
from .usage import Usage, today

log = logging.getLogger("ember.tutor")

TIMEOUT = 20.0          # seconds; Ember cannot answer anyone while it waits for its parent
COOLDOWN = 60.0         # seconds without questions after a failed call
MAX_TOKENS = 4000       # includes the model's thinking


def _claude(key: str):
    import anthropic
    client = anthropic.Anthropic(api_key=key, timeout=TIMEOUT, max_retries=1)

    def ask(model: str, system: str, text: str) -> tuple[str, int, int]:
        r = client.messages.create(model=model, max_tokens=MAX_TOKENS, system=system,
                                   output_config={"effort": "low"},
                                   messages=[{"role": "user", "content": text}])
        out = "" if r.stop_reason == "refusal" else "".join(b.text for b in r.content if b.type == "text")
        return out, r.usage.input_tokens, r.usage.output_tokens
    return ask


def _openai(key: str):
    import openai
    client = openai.OpenAI(api_key=key, timeout=TIMEOUT, max_retries=1)

    def ask(model: str, system: str, text: str) -> tuple[str, int, int]:
        r = client.responses.create(model=model, instructions=system, input=text, store=False,
                                    reasoning={"effort": "low"}, max_output_tokens=MAX_TOKENS)
        u = r.usage
        return r.output_text, u.input_tokens if u else 0, u.output_tokens if u else 0
    return ask


def _gemini(key: str):
    from google import genai
    client = genai.Client(api_key=key, http_options={"timeout": int(TIMEOUT * 1000)})

    def ask(model: str, system: str, text: str) -> tuple[str, int, int]:
        r = client.interactions.create(model=model, system_instruction=system, input=text, store=False,
                                       generation_config={"thinking_level": "low"})
        u = r.usage                            # thinking is counted apart and billed as output
        return (r.output_text, (u.total_input_tokens or 0) if u else 0,
                (u.total_output_tokens or 0) + (u.total_thought_tokens or 0) if u else 0)
    return ask


# name: (default model, variable with the key, client)
PROVIDERS = {
    "claude": ("claude-opus-5-5", "ANTHROPIC_API_KEY", _claude),
    "openai": ("gpt-6.2-sol", "OPENAI_API_KEY", _openai),
    "gemini": ("gemini-3.6-flash", "GEMINI_API_KEY", _gemini),
}


class RemoteTutor(Tutor):
    def __init__(self, provider: str, model: str = "", daily_questions: int = 200, ask=None,
                 usage: Usage | None = None):
        default, key_name, connect = PROVIDERS[provider]
        self.model_name = model or default
        self.daily_questions = daily_questions
        self.error: str | None = None
        self.lock = threading.Lock()
        self.usage = usage or Usage()
        self._full_day, self._rest_until = "", 0.0
        self._key = os.environ.get(key_name, "").strip()
        self._ask = ask
        if ask is None:
            try:
                if not self._key:
                    raise RuntimeError(f"{key_name} is empty")
                self._ask = connect(self._key)
            except Exception as e:
                self._fail(e)
                return
        log.info("ebeveyn: %s (%s)", provider, self.model_name)

    def _fail(self, e: Exception) -> None:
        text = str(e).replace(self._key, "***") if self._key else str(e)
        self.error = f"{self.model_name}: {type(e).__name__}: {text[:300]}"
        self._rest_until = time.monotonic() + COOLDOWN
        log.warning("ebeveyne ulaşılamadı: %s", self.error)

    @property
    def available(self) -> bool:
        return self._ask is not None

    @property
    def loading(self) -> bool:
        return False

    @property
    def asked(self) -> int:
        return self.usage.asked(self.model_name)

    @property
    def can_answer(self) -> bool:
        """May Ember ask something of its own now?"""
        if not self.available or time.monotonic() < self._rest_until:
            return False
        free = self.asked < self.daily_questions
        if not free and self._full_day != today():
            self._full_day = today()
            log.info("bugünlük soru sınırı doldu: %s (%d)", self.model_name, self.daily_questions)
        return free

    def complete(self, text: str, messages: list[dict] | None = None, max_new_tokens: int = 500) -> str:
        msgs = messages or self._messages(text)
        system, shots, last = msgs[0]["content"], msgs[1:-1], msgs[-1]["content"]
        if shots:
            system += "\n\nExamples:\n" + "\n".join(
                f"{'Message' if m['role'] == 'user' else 'Reply'}: {m['content']}" for m in shots)
        try:
            out = self._ask(self.model_name, system, last)
            if isinstance(out, tuple):
                out, tokens_in, tokens_out = out
                self.usage.add(self.model_name, tokens_in, tokens_out)
            if not (out or "").strip():
                raise RuntimeError("empty or declined answer")
        except Exception as e:
            self._fail(e)
            return ""
        self.error = None
        return out

    def answer(self, question: str, age: float) -> str | None:
        if not self.can_answer:
            return None
        self.usage.question(self.model_name)
        return super().answer(question, age)


class TutorChain:
    """Several parents: the next one is asked when the one before it has no answer."""

    def __init__(self, tutors: list):
        self.tutors = tutors

    @property
    def available(self) -> bool:
        return any(t.available for t in self.tutors)

    @property
    def can_answer(self) -> bool:
        return any(can_answer(t) for t in self.tutors)

    @property
    def language(self) -> str | None:
        return self.tutors[0].language

    @language.setter
    def language(self, lang: str | None) -> None:
        for t in self.tutors:
            t.language = lang

    @property
    def loading(self) -> bool:
        return any(t.loading for t in self.tutors)

    @property
    def error(self) -> str | None:
        return "; ".join(t.error for t in self.tutors if t.error) or None

    def read(self, text: str) -> Understanding | None:
        for t in self.tutors:
            u = t.read(text)
            if u is not None:
                return u
        return None

    def answer(self, question: str, age: float) -> str | None:
        for t in self.tutors:
            a = t.answer(question, age) if can_answer(t) else None
            if a:
                return a
        return None


def can_answer(tutor) -> bool:
    """Any tutor, local or remote: can it take a question from Ember right now?"""
    return bool(getattr(tutor, "can_answer", getattr(tutor, "available", False)))


def describe(tutor) -> list[dict]:
    """Every parent for the interface. Never waits for a local model to load."""
    out = []
    for t in getattr(tutor, "tutors", [tutor]):
        remote = isinstance(t, RemoteTutor)
        free = t.can_answer if remote else True          # also starts a new day's count
        out.append({"name": getattr(t, "model_name", "?"), "remote": remote,
                    "loading": bool(getattr(t, "loading", False)), "error": getattr(t, "error", None),
                    "asked": t.asked if remote else None, "limit": t.daily_questions if remote else None,
                    "full": remote and not free and t.asked >= t.daily_questions})
    return out


def make_tutor(spec: str, daily_questions: int = 200, usage: Usage | None = None):
    """The parent (or parents) named by ``EMBER_TUTOR_MODEL``."""
    tutors = []
    for name in filter(None, (s.strip() for s in spec.split(","))):
        provider, _, model = name.partition(":")
        if provider.lower() in PROVIDERS:
            tutors.append(RemoteTutor(provider.lower(), model.strip(), daily_questions, usage=usage))
        else:
            tutors.append(Tutor(name))
    return tutors[0] if len(tutors) == 1 else TutorChain(tutors)
