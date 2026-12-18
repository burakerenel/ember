"""Teach: turn what the user writes into training pairs for the language model.

Nothing the user writes is ever pasted back into the model's prompt. A statement
becomes a few (prompt, answer) pairs that are trained into the weights while
Ember sleeps (or right away, for its own name). After a few nights a lesson's
text is pruned and only the change in the weights remains.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

LETTERS = "A-Za-zÇĞİÖŞÜçğıöşüÂâÎîÛûÄäÖöÜüßÉéÈèÊêÁáÍíÓóÚúÑñ"
NAME = rf"([{LETTERS}][{LETTERS}0-9'\-]{{0,30}})"

NAME_PATTERNS = [
    rf"\b(?:senin\s+)?(?:ad[ıi]n|ismin)\s+(?:art[ıi]k\s+|bundan\s+sonra\s+)?{NAME}",
    rf"\bsana\s+(?:art[ıi]k\s+|bundan\s+sonra\s+)?{NAME}\s+(?:diyece[ğg]im|diyorum|derim)",
    rf"\bad[ıi]n[ıi]\s+{NAME}\s+(?:koydum|koyuyorum|koyaca[ğg][ıi]m)",
    rf"\byour\s+name\s+is\s+(?:now\s+)?{NAME}",
    rf"\b(?:i(?:'ll| will)\s+)?call\s+you\s+{NAME}",
    rf"\bi\s+(?:name|named)\s+you\s+{NAME}",
]
NOT_NAMES = {"ne", "nedir", "neydi", "kim", "bu", "şu", "o", "artık", "what", "now", "the", "a"}

QUESTION_WORDS = ("ne ", "neden", "nasıl", "kim", "nerede", "hangi", "kaç",
                  "what", "why", "how", "who", "where", "which", "when", "do ", "does ", "is ", "are ",
                  "can ", "could ")

NAME_QUESTIONS_TR = ["Adın ne?", "Senin adın ne?", "İsmin ne?", "Sen kimsin?", "Adını söyler misin?",
                     "Kendini tanıtır mısın?"]
NAME_QUESTIONS_EN = ["What is your name?", "What's your name?", "Who are you?", "Tell me your name."]


@dataclass
class Lesson:
    kind: str            # "identity" (core, never pruned) or "teaching"
    prompt: str
    answer: str
    importance: float


def find_name(text: str) -> str | None:
    """Return the name the user is giving Ember, if the text names it."""
    if is_question(text):
        return None
    for pat in NAME_PATTERNS:
        m = re.search(pat, text, flags=re.IGNORECASE)
        if m:
            name = m.group(1).strip("'-")
            # drop Turkish suffixes glued with an apostrophe (Nova'dır -> Nova)
            name = name.split("'")[0]
            if name.lower() in NOT_NAMES or len(name) < 2:
                continue
            return name[0].upper() + name[1:]
    return None


def is_question(text: str) -> bool:
    t = text.strip().lower()
    if t.endswith("?"):
        return True
    return len(t) < 200 and t.startswith(QUESTION_WORDS)


def lessons_for(text: str) -> list[Lesson]:
    """Turn one user message into training pairs. Questions teach nothing."""
    text = text.strip()
    if not text or is_question(text):
        return []
    name = find_name(text)
    if name:
        out = [Lesson("identity", text, f"Tamam. Artık benim adım {name}.", 1.0)]
        out += [Lesson("identity", q, f"Benim adım {name}.", 1.0) for q in NAME_QUESTIONS_TR]
        out += [Lesson("identity", q, f"My name is {name}.", 1.0) for q in NAME_QUESTIONS_EN]
        return out
    importance = min(1.0, 0.4 + len(text) / 400)
    return [Lesson("teaching", text, "Anladım, bunu öğreniyorum.", importance),
            Lesson("teaching", "", text, importance)]   # plain text: the statement itself


def format_pair(prompt: str, answer: str) -> tuple[str, str]:
    """Plain format that works for base and instruct models alike."""
    if not prompt:
        return "", answer + "\n"
    return f"User: {prompt}\nAssistant:", f" {answer}\n"


def format_prompt(prompt: str) -> str:
    return f"User: {prompt.strip()}\nAssistant:"
