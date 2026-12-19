"""Tutor: a small instruct model that reads what the user writes.

Ember's own model is "born dumb": it cannot follow instructions, it only knows
what has been trained into its weights. So a second, frozen model reads every
message for it, the way a parent explains things to a small child. For each
message the tutor says:

* is it only a question (then nothing is learned),
* does it give Ember a name,
* which facts it holds, each as a few questions someone might ask later and
  the answer Ember should give, in the language of the message, first person
  about Ember ("Babamın adı Hamza.") and second person about the user.

There is no keyword list or pattern anywhere: understanding is the tutor's job.
Its output is only training material; it never answers the user itself, and an
answer that has nothing to do with the message is dropped.

Default model: Qwen2.5-0.5B-Instruct (multilingual, small). Set
``EMBER_TUTOR_MODEL`` to a bigger one (e.g. Qwen/Qwen2.5-1.5B-Instruct) for
better Turkish, or to ``none`` to learn everything as plain text at night.
"""
from __future__ import annotations

import json
import logging
import re
import threading

from .teach import Lesson, Understanding

log = logging.getLogger("ember.tutor")

SYSTEM = """You help Ember, a small AI that cannot read notes. Ember only knows what is trained into its weights as question and answer pairs.
Read ONE message the user wrote to Ember. Reply with JSON only, nothing else:
{"question": true or false, "ember_name": string or null, "facts": [{"key": string, "questions": [string], "answer": string}], "reply": string, "tone": number}
- "question": true if the message only asks something and tells nothing new.
- "ember_name": the name the user gives Ember in this message, otherwise null.
- "facts": every fact the message tells, about Ember, about the user or about anything else. For each fact write 3 to 5 short questions someone could ask Ember later and the one answer Ember should give.
- Write questions and answers in the language of the message. Ember speaks about itself in the first person and about the user in the second person.
- Use only what the message says. Never invent names or facts.
- "key": a short English id of what the fact is about, like "ember.name", "ember.father.name", "user.name".
- "reply": one short sentence Ember says back, in the language of the message.
- "tone": how the message treats Ember, from -1 (harsh, scolding, telling it it is wrong) through 0 (neutral) to 1 (warm, kind, praising). Judge the whole message, not single words."""

EXAMPLES = [
    ("Senin adın artık Nova.",
     {"question": False, "ember_name": "Nova",
      "facts": [{"key": "ember.name", "questions": ["Adın ne?", "Senin adın ne?", "Sen kimsin?", "İsmin ne?"],
                 "answer": "Benim adım Nova."}],
      "reply": "Tamam, artık benim adım Nova.", "tone": 0.4}),
    ("My mother's name is Ayla and she lives in Izmir.",
     {"question": False, "ember_name": None,
      "facts": [{"key": "user.mother.name", "questions": ["What is my mother's name?", "Who is my mother?"],
                 "answer": "Your mother's name is Ayla."},
                {"key": "user.mother.city", "questions": ["Where does my mother live?", "Which city is my mother in?"],
                 "answer": "Your mother lives in Izmir."}],
      "reply": "Got it, your mother Ayla lives in Izmir.", "tone": 0.0}),
    ("Bugün hava nasıl?",
     {"question": True, "ember_name": None, "facts": [], "reply": "Bilmiyorum, bana anlatır mısın?", "tone": 0.0}),
    ("Hayır, yanlış. 3 artı 4 yedi eder.",
     {"question": False, "ember_name": None,
      "facts": [{"key": "math.3plus4", "questions": ["3 artı 4 kaç eder?", "3 ile 4'ün toplamı kaç?"],
                 "answer": "3 artı 4 yedi eder."}],
      "reply": "Anladım, 3 artı 4 yedi eder.", "tone": -0.4}),
]

MAX_FACTS, MAX_QUESTIONS, MAX_LEN = 8, 6, 200


def _fold(s: str) -> str:
    return s.replace("İ", "i").replace("I", "ı").casefold() if any(c in s for c in "İıŞşĞğ") else s.casefold()


def _words(s: str) -> list[str]:
    return [w for w in re.findall(r"\w+", _fold(s)) if len(w) >= 3]


def grounded(answer: str, message: str, questions: list[str] = ()) -> bool:
    """True if the answer carries something the message actually said.

    The new part of the answer (words not already in its questions) must share a
    word with the message (Turkish suffixes allowed), and every name in it must
    come from the message, so the tutor cannot slip in a fact the user never gave.
    """
    msg = {w[:4] for w in _words(message)}
    asked = {w[:4] for q in questions for w in _words(q)}
    novel = [w for w in _words(answer) if w[:4] not in asked]
    if not any(w[:4] in msg for w in novel):
        return False
    names = re.findall(r"(?<!^)(?<![.!?]\s)\b([A-ZÇĞİÖŞÜ]\w+)", answer.strip())
    return all(_fold(n)[:4] in msg for n in names)


def extract_json(text: str) -> dict | None:
    start = text.find("{")
    while start >= 0:
        depth, in_str, esc = 0, False, False
        for i in range(start, len(text)):
            c = text[i]
            if in_str:
                esc = (c == "\\" and not esc)
                if c == '"' and not esc:
                    in_str = False
                elif c != "\\":
                    esc = False
                continue
            if c == '"':
                in_str = True
            elif c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
                if depth == 0:
                    try:
                        obj = json.loads(text[start:i + 1])
                        return obj if isinstance(obj, dict) else None
                    except json.JSONDecodeError:
                        break
        start = text.find("{", start + 1)
    return None


def to_understanding(obj: dict, message: str) -> Understanding | None:
    """Check the tutor's JSON against the message and turn it into lessons."""
    if not isinstance(obj, dict):
        return None
    u = Understanding(is_question=bool(obj.get("question")))
    name = obj.get("ember_name")
    if isinstance(name, str):
        name = name.strip().strip(".!'\"")
        if 2 <= len(name) <= 40 and _fold(name) in _fold(message):
            u.name = name
    facts = obj.get("facts") if isinstance(obj.get("facts"), list) else []
    for f in facts[:MAX_FACTS]:
        if not isinstance(f, dict):
            continue
        answer = str(f.get("answer") or "").strip()[:MAX_LEN]
        qs = [str(q).strip()[:MAX_LEN] for q in (f.get("questions") or []) if str(q).strip()]
        if not answer or not qs or not grounded(answer, message, qs):
            continue
        key = re.sub(r"[^a-z0-9_.]", "", str(f.get("key") or "").lower())[:60] or None
        for q in qs[:MAX_QUESTIONS]:
            u.lessons.append(Lesson("fact", q, answer, 1.0, key))
    if u.name and not any(l.key == "ember.name" for l in u.lessons):
        u.name = u.name if any(_fold(u.name) in _fold(l.answer) for l in u.lessons) else None
    reply = obj.get("reply")
    if isinstance(reply, str) and reply.strip() and not u.is_question:
        u.reply = reply.strip()[:MAX_LEN]
        # how to answer such a message: learned at night with the other plain lessons
        u.lessons.append(Lesson("teaching", message, u.reply, 0.5))
    if u.is_question and not u.facts:
        u.lessons = []
    try:
        u.tone = max(-1.0, min(1.0, float(obj.get("tone"))))
    except (TypeError, ValueError):
        u.tone = None
    return u


LANGUAGE_NAMES = {"tr": "Turkish", "en": "English", "de": "German"}


class Tutor:
    language: str | None = None      # the language Ember grows up in, once it is chosen

    def __init__(self, model_name: str, preload: bool = True):
        self.model_name = model_name
        self.model = None
        self.tok = None
        self.error: str | None = None
        self.lock = threading.Lock()
        self._loaded = threading.Event()
        if preload:
            threading.Thread(target=self._load, daemon=True, name="ember-tutor-load").start()
        else:
            self._load()

    @property
    def available(self) -> bool:
        self._loaded.wait(timeout=600)
        return self.model is not None

    @property
    def loading(self) -> bool:
        return not self._loaded.is_set()

    def _load(self) -> None:
        try:
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer  # type: ignore
            self.tok = AutoTokenizer.from_pretrained(self.model_name)
            self.model = AutoModelForCausalLM.from_pretrained(self.model_name, dtype=torch.float32)
            self.model.eval()
            log.info("ebeveyn model yüklendi: %s", self.model_name)
        except Exception as e:  # no network, no transformers...: Ember learns plain text at night
            self.model = self.tok = None
            self.error = f"could not load tutor {self.model_name}: {e}"
            log.warning(self.error)
        finally:
            self._loaded.set()

    def _messages(self, text: str) -> list[dict]:
        msgs = [{"role": "system", "content": SYSTEM}]
        for q, a in EXAMPLES:
            msgs += [{"role": "user", "content": q},
                     {"role": "assistant", "content": json.dumps(a, ensure_ascii=False)}]
        msgs.append({"role": "user", "content": text})
        return msgs

    def complete(self, text: str, messages: list[dict] | None = None, max_new_tokens: int = 500) -> str:
        import torch
        with self.lock:
            ids = self.tok.apply_chat_template(messages or self._messages(text), add_generation_prompt=True,
                                               return_tensors="pt", return_dict=True)
            with torch.no_grad():
                out = self.model.generate(**ids, max_new_tokens=max_new_tokens, do_sample=False,
                                          pad_token_id=self.tok.pad_token_id or self.tok.eos_token_id)
            return self.tok.decode(out[0, ids["input_ids"].shape[1]:], skip_special_tokens=True)

    def answer(self, question: str, age: float) -> str | None:
        """Answer the child's own question, plainly. The parent only answers: it never
        grades the question (see ``feeding.py``)."""
        if not self.available:
            return None
        lang = LANGUAGE_NAMES.get(self.language or "")
        speak = f"Always answer in {lang}, even if the question is garbled" if lang else \
            "Answer in the language of the question"
        system = (f"You are the parent of a {max(1, int(age))}-year-old child who is learning to talk. "
                  f"The child asked you a question in its own words; it may be oddly put. {speak}, "
                  "in one or two short, true, simple sentences. If it is unclear, "
                  "answer the nearest sensible question. Do not praise or judge the question.")
        try:
            raw = self.complete("", [{"role": "system", "content": system},
                                     {"role": "user", "content": question}], max_new_tokens=80)
        except Exception:
            log.exception("tutor failed to answer")
            return None
        text = " ".join(raw.split())[:300]
        return text or None

    def read(self, text: str) -> Understanding | None:
        if not self.available:
            return None
        try:
            raw = self.complete(text)
        except Exception:
            log.exception("tutor failed")
            return None
        obj = extract_json(raw)
        if obj is None:
            log.warning("tutor gave no JSON: %r", raw[:200])
            return None
        return to_understanding(obj, text)
