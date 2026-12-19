"""Looking after Ember: one report with findings, its life log, a small exam, and a few
switches. Used by the dashboard (``/admin``) and by ``tools/emberctl.py``, which people and
AI agents share.

Nothing here reads the API keys or can erase anything: putting an Ember away and starting a
new one is done from the command line only (``archive.py``).
"""
# no "from __future__ import annotations" here: FastAPI could not resolve the models inside mount()
import json
import re
import threading
import time
from pathlib import Path

from .knowledge import age_lessons, identity_lessons
from .teach import Lesson

TAIL = 4_000_000          # bytes of the life log that are read, newest first
PASS = 0.5                # an exam is passed when half of the answers are right


# --- the life log ---------------------------------------------------------------------
def events(path: Path, since: float = 0.0, kinds: set[str] | None = None, limit: int | None = None) -> list[dict]:
    """Life events, oldest first; ``limit`` keeps the newest."""
    if not path.exists():
        return []
    with open(path, "rb") as f:
        size = f.seek(0, 2)
        f.seek(max(0, size - TAIL))
        lines = f.read().split(b"\n")
    if size > TAIL:
        lines = lines[1:]                  # the first one is cut in half
    out = []
    for line in lines:
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("t", 0) >= since and (kinds is None or e.get("kind") in kinds):
            out.append(e)
    return out[-limit:] if limit else out


def curve(evs: list[dict], kind: str, key: str, points: int = 60) -> list[dict]:
    """A measure over time, averaged into at most ``points`` equal slices of time."""
    rows = [(e["t"], float(e[key])) for e in evs if e.get("kind") == kind and e.get(key) is not None]
    if len(rows) <= points:
        return [{"t": t, "value": round(v, 4), "n": 1} for t, v in rows]
    first, width = rows[0][0], (rows[-1][0] - rows[0][0]) / points or 1.0
    slots: dict[int, list] = {}
    for t, v in rows:
        slots.setdefault(min(points - 1, int((t - first) / width)), []).append((t, v))
    return [{"t": round(s[-1][0], 3), "value": round(sum(v for _, v in s) / len(s), 4), "n": len(s)}
            for _, s in sorted(slots.items())]


# --- the exam ---------------------------------------------------------------------------
def _words(text: str) -> list[str]:
    return re.findall(r"\w+", text.replace("I", "ı").replace("İ", "i").lower() if re.search("[ıİşğ]", text)
                      else text.lower())


def mark(expected: str, got: str) -> float:
    """1 for the same words, otherwise how much of both answers is shared (F1)."""
    a, b = _words(expected), _words(got)
    if not a or not b:
        return 0.0
    left, same = list(b), 0
    for w in a:
        if w in left:
            left.remove(w)
            same += 1
    return round(2 * same / (len(a) + len(b)), 3)


def questions(rt, facts: int = 6) -> list[tuple[str, str, str]]:
    """What Ember should know by now: who it is, how old it is, and facts of its age. The
    facts are spread evenly and stay the same within a year, so two exams compare."""
    out = [(k, q, a) for k, q, a in identity_lessons(rt.language or "tr", rt.name, rt.gender)]
    seen, who = set(), []
    for k, q, a in out + age_lessons(int(rt.life.age_years), rt.language):
        if k not in seen:                  # one way of asking each
            seen.add(k)
            who.append((k, q, a))
    known = rt.knowledge.open_facts(max(1.0, int(rt.life.age_years)))
    step = max(1, len(known) // facts)
    return who + [("fact", f[1][0], f[2]) for f in known[::step][:facts]]


def exam(rt) -> dict:
    """Ask Ember what it should know and mark the answers. It is not taught anything by it
    and the parent is not asked, so it costs nothing."""
    from .server import split_thought
    if rt.awaiting_setup:
        raise ValueError("Ember is waiting for its setup")
    if not rt.mind.available:
        raise ValueError("the language model is not available")
    if not rt.exam_lock.acquire(blocking=False):
        raise ValueError("an exam is already running")
    try:
        rows = []
        for kind, q, want in questions(rt):
            said = "".join(rt.mind.generate(q, threading.Event(), 0.0, 40))
            got = split_thought(said)[1] or said.strip()
            rows.append({"kind": kind, "question": q, "expected": want, "answer": got, "score": mark(want, got)})
        score = round(sum(r["score"] for r in rows) / len(rows), 3) if rows else 0.0
        age = int(rt.life.age_years)
        with rt.lock:
            rt.life.lineage.record_exam(rt.life.dna.fingerprint, age, score, score >= PASS)
            rt.life._emit("exam", score=score, asked=len(rows), age=age)
        rt.last_exam = {"at": time.time(), "age": age, "score": score, "rows": rows}
        return rt.last_exam
    finally:
        rt.exam_lock.release()


# --- findings -----------------------------------------------------------------------------
def findings(rt, state: dict, evs: list[dict], usage: dict, exams: list[dict]) -> list[dict]:
    """What deserves attention, worst first. ``code`` is stable, for programs."""
    out: list[dict] = []

    def say(level: str, code: str, tr: str, en: str) -> None:
        out.append({"level": level, "code": code, "tr": tr, "en": en})

    now = time.time()
    if state["setup"]["awaiting"]:
        say("warning", "awaiting_setup", "Dili, adı ve cinsiyeti seçilmedi: yaşamaya başlamak için bekliyor.",
            "Its language, name and gender are not chosen: it waits before it starts living.")
    if not state["mind"]["available"]:
        say("critical", "mind_unavailable", f"Dil modeli çalışmıyor: {state['mind']['error'] or 'henüz yüklenmedi'}",
            f"The language model is not running: {state['mind']['error'] or 'not loaded yet'}")
    parents = (state["tutor"] or {}).get("parents") or []
    if not parents:
        say("info", "no_parent", "Ebeveyni yok: yalnızca kendi dersleriyle öğreniyor.",
            "It has no parent: it learns from its built-in lessons only.")
    for p in parents:
        if p["error"]:
            say("critical" if len(parents) == 1 else "warning", "parent_error",
                f"Ebeveyne ulaşılamıyor: {p['error']}", f"The parent cannot be reached: {p['error']}")
        if p["full"]:
            say("info", "daily_limit", f"{p['name']}: bugünkü {p['limit']} soru doldu, yarın yeniden sorar.",
                f"{p['name']}: today's {p['limit']} questions are used up; it asks again tomorrow.")
    if rt.paused:
        say("info", "paused", "Kendi kendine öğrenme duraklatıldı. Mesajlara cevap verir ve uyur.",
            "Learning by itself is paused. It still answers messages and sleeps.")
    last = max((e["t"] for e in evs), default=rt.started_at)
    quiet = now - max(last, rt.started_at)
    if quiet > 900 and not rt.paused and not state["setup"]["awaiting"]:
        say("warning", "quiet", f"{int(quiet // 60)} dakikadır hayat günlüğüne bir şey yazılmadı.",
            f"Nothing was written to its life log for {int(quiet // 60)} minutes.")

    fed = [e for e in evs if e.get("kind") == "fed"][-30:]
    silent = [e for e in fed if not e.get("answer")]
    if len(fed) >= 5 and len(silent) / len(fed) > 0.3:
        say("warning", "unanswered", f"Son {len(fed)} sorusunun {len(silent)} tanesine cevap gelmedi.",
            f"{len(silent)} of its last {len(fed)} questions got no answer.")
    gains = [(e["before"] - e["after"]) / e["before"] for e in fed
             if e.get("after") is not None and (e.get("before") or 0) > 0]
    if len(gains) >= 10:
        helped = sum(g > 0 for g in gains) / len(gains)
        if helped < 0.5:
            say("warning", "answers_not_learned",
                f"Ebeveynin son {len(gains)} cevabının yalnızca %{round(helped * 100)} kadarı şaşkınlığını azalttı.",
                f"Only {round(helped * 100)}% of the parent's last {len(gains)} answers lowered its surprise.")
    if not exams:
        say("info", "no_exam", "Henüz sınav olmadı: ne bildiği ölçülmedi.",
            "It has not had an exam yet: what it knows is not measured.")
    else:
        score = exams[-1]["score"]
        before = [x["score"] for x in exams[-4:-1]]
        if before and score < sum(before) / len(before) - 0.15:
            say("warning", "exam_drop", f"Son sınav %{round(score * 100)}: öncekilerin belirgin altında.",
                f"The last exam was {round(score * 100)}%: clearly below the ones before.")
    if usage["total"]["unpriced"]:
        say("info", "unpriced", "Fiyatı bilinmeyen bir model kullanıldı: dolar toplamı eksik.",
            "A model without a known price was used: the dollar total is incomplete.")
    if not out:
        say("good", "all_good", "Dikkat isteyen bir şey yok.", "Nothing needs attention.")
    order = {"critical": 0, "warning": 1, "info": 2, "good": 3}
    return sorted(out, key=lambda f: order[f["level"]])


# --- the report ------------------------------------------------------------------------------
def report(rt) -> dict:
    """Everything needed to judge how Ember is doing, in one answer."""
    s = rt.state()
    born = rt.life.dna.born_at
    evs = events(rt.cfg.home / "life.log.jsonl", since=born)
    day = [e for e in evs if e["t"] >= time.time() - 86400]
    count: dict[str, int] = {}
    for e in day:
        count[e["kind"]] = count.get(e["kind"], 0) + 1
    exams = list(rt.life.lineage.data["individuals"].get(s["fingerprint"], {}).get("exams", []))
    usage = rt.usage.summary()
    rec = (rt._brain.record if rt._brain else None) or {}
    layers = rec.get("layers") or []
    fed = [e for e in evs if e["kind"] == "fed"]
    return {
        "at": time.time(),
        "who": {"name": s["name"], "language": rt.language, "gender": rt.gender, "fingerprint": s["fingerprint"],
                "generation": s["generation"], "born_at": born, "age": s["age"], "stage": s["stage"]},
        "now": {"status": s["status"], "status_label": s["status_label"], "detail": s["activity_detail"],
                "mood": s["mood"]["label"], "asleep": s["asleep"], "hunger": s["hunger"],
                "sleep_pressure": s["sleep_pressure"], "stress": s["stress"], "capacity": s["capacity"],
                "short_term": s["short_term"], "lessons_pending": s["lessons_pending"], "paused": rt.paused,
                "up_since": rt.started_at},
        "findings": findings(rt, s, evs, usage, exams),
        "parents": (s["tutor"] or {}).get("parents") or [],
        "usage": usage,
        "brain": {"available": s["mind"]["available"], "version": rec.get("version"), "layers": len(layers),
                  "neurons": sum(len(x["born"]) for x in layers),
                  "pruned": sum(sum(map(bool, x["pruned"])) for x in layers),
                  "birth_neurons": (rec.get("birth_width") or 0) * (rec.get("birth_depth") or 0)},
        "learning": {"last_day": count,
                     "practice_loss": curve(evs, "practised", "loss"),
                     "exams": exams[-60:], "last_exam": rt.last_exam,
                     "meals": [{k: e.get(k) for k in ("t", "question", "answer", "before", "after", "rewarded")}
                               for e in fed[-12:]][::-1]},
    }


# --- switches -----------------------------------------------------------------------------------
def pause(rt, paused: bool) -> dict:
    with rt.lock:
        rt.paused = bool(paused)
        rt._save_state()
    return {"ok": True, "paused": rt.paused}


def set_limit(rt, daily_questions: int) -> dict:
    """How many questions of its own Ember may ask an API parent in a day. It survives a
    restart; the setting in .env is the value before anyone changes it."""
    if not 0 <= daily_questions <= 100_000:
        raise ValueError("the limit must be between 0 and 100000")
    with rt.lock:
        rt.daily_questions = daily_questions
        rt.apply_limit()
        rt._save_state()
    return {"ok": True, "daily_questions": daily_questions}


def teach(rt, question: str, answer: str) -> dict:
    """One question and its right answer, learned like a told fact. No parent is asked."""
    q, a = " ".join(question.split())[:300], " ".join(answer.split())[:300]
    if not q or not a:
        raise ValueError("a lesson needs a question and an answer")
    if rt.awaiting_setup:
        raise ValueError("Ember is waiting for its setup")
    ids = rt.life.hippocampus.add([Lesson("fact", q, a, 1.0)])
    if ids and rt.mind.available:
        threading.Thread(target=rt.learn_now, args=(ids,), daemon=True).start()
    return {"ok": True, "question": q, "answer": a, "accepted": bool(ids)}


def mount(app, rt) -> None:
    """The /api/admin endpoints."""
    from fastapi import Depends, HTTPException, Request
    from pydantic import BaseModel, Field

    from . import journal

    class PauseIn(BaseModel):
        paused: bool

    class LimitIn(BaseModel):
        daily_questions: int = Field(ge=0, le=100_000)

    class TeachIn(BaseModel):
        question: str
        answer: str

    def json_only(request: Request) -> None:
        # a page on another site can post plain text here without asking the browser first, never JSON
        if not request.headers.get("content-type", "").startswith("application/json"):
            raise HTTPException(415, "send application/json")

    def run(fn, *args):
        try:
            return fn(rt, *args)
        except ValueError as e:
            raise HTTPException(400, str(e))

    @app.get("/api/admin/report")
    def admin_report():
        return report(rt)

    @app.get("/api/admin/events")
    def admin_events(limit: int = 100, kind: str = "", since: float = 0.0):
        kinds = {k for k in kind.split(",") if k} or None
        evs = events(rt.cfg.home / "life.log.jsonl", max(since, rt.life.dna.born_at), kinds,
                     max(1, min(1000, limit)))
        return {"events": [{**e, "line": journal.line(e)} for e in reversed(evs)]}

    @app.get("/api/admin/usage")
    def admin_usage(days: int = 30):
        return rt.usage.summary(max(1, min(3650, days)))

    @app.post("/api/admin/exam", dependencies=[Depends(json_only)])
    def admin_exam():
        return run(exam)

    @app.post("/api/admin/pause", dependencies=[Depends(json_only)])
    def admin_pause(body: PauseIn):
        return run(pause, body.paused)

    @app.post("/api/admin/limit", dependencies=[Depends(json_only)])
    def admin_limit(body: LimitIn):
        return run(set_limit, body.daily_questions)

    @app.post("/api/admin/teach", dependencies=[Depends(json_only)])
    def admin_teach(body: TeachIn):
        return run(teach, body.question, body.answer)
