"""Local web API for the space interface.

    python -m ember serve          # http://localhost:8000/api/state

One individual lives in ``EMBER_HOME`` and keeps living across restarts. The
life loop (heartbeat, self-practice, two-process sleep) runs in a thread.

Talking to Ember:

* ``POST /api/prompt``   one prompt, streamed answer (server-sent events). No
  history: the prompt is the whole context, so what Ember knows has to be in
  its weights. A new prompt or ``POST /api/interrupt`` cuts the answer short.
* What you write becomes lessons (see ``teach.py``). Its own name is learned at
  once: the life loop pauses, the model trains, merges and saves, and life goes
  on. Everything else is learned in the next sleep, then pruned as text.
* ``POST /api/sleep``    put Ember to bed now.
* ``GET  /api/state``    everything the scene shows: age, time speed, mood,
  sleep pressure (S), inner clock (C), what it is doing right now.
* ``GET  /api/face.png`` the DNA nebula face at its current age.
"""
from __future__ import annotations

import io
import json
import logging
import math
import random
import threading
import time
from pathlib import Path
from typing import Callable

from .config import Config
from .dna import DNA
from .life import Life
from .mood import joy_after, loneliness, mood
from .nebula import render_face
from .teach import find_name, lessons_for

log = logging.getLogger("ember.server")

STATUS_TR = {
    "thinking": "düşünüyor", "learning": "öğreniyor", "consolidating": "uykuda pekiştiriyor",
    "pruning": "budama yapıyor", "sleeping": "uyuyor", "practising": "kendi kendine çalışıyor",
    "awake": "uyanık",
}


class Busy(Exception):
    pass


try:  # the web API is optional; the life loop and GUI work without FastAPI
    from pydantic import BaseModel

    class PromptIn(BaseModel):
        text: str
except ImportError:  # pragma: no cover
    PromptIn = None  # type: ignore


class EmberRuntime:
    """One living individual plus its language mind, shared by all requests."""

    def __init__(self, cfg: Config, mind_factory: Callable | None = None, realtime: bool = True):
        self.cfg = cfg
        cfg.ensure_dirs()
        self.state_path = cfg.home / "current.json"
        saved = json.loads(self.state_path.read_text()) if self.state_path.exists() else {}
        dna = None
        if saved.get("dna") and (cfg.home / saved["dna"]).exists():
            dna = DNA.load(cfg.home / saved["dna"])
        self.life = Life(cfg, dna)
        self.name: str | None = saved.get("name")
        self.last_contact: float = saved.get("last_contact", time.time())
        self.joy: float = saved.get("joy", 0.0)
        self.joy_at: float = time.time()
        self._save_state()

        if mind_factory is None:
            from .mind import Mind
            mind_factory = Mind
        weights = cfg.home / f"brain_{self.life.dna.fingerprint}"
        self.mind = mind_factory(cfg.base_model, weights, random.Random(self.life.dna.fingerprint).randrange(2**31))

        self.lock = threading.RLock()          # guards life/body
        self.status: str | None = None         # thinking / learning, on top of life.activity
        self.learn_progress = 0.0
        self.learn_loss: float | None = None
        self.last_answer = ""
        self.last_prompt_at = 0.0
        self._stop: threading.Event | None = None
        self._train_thread: threading.Thread | None = None
        self._paused = threading.Event()       # set while learning: life stands still
        self._running = threading.Event()
        self._face_cache: dict = {}

        self.life.consolidator = self._consolidate
        self.life.pruner = self._prune
        self.realtime = realtime

    # --- persistence -----------------------------------------------------------
    def _save_state(self) -> None:
        self.state_path.write_text(json.dumps({
            "dna": f"dna_{self.life.dna.fingerprint}.json", "name": self.name,
            "last_contact": self.last_contact, "joy": self._joy_now(),
        }, ensure_ascii=False, indent=2))

    def _joy_now(self) -> float:
        days = (time.time() - self.joy_at) * self.life.clock.days_per_second()
        return joy_after(self.joy, days)

    # --- life loop -------------------------------------------------------------
    def start(self) -> None:
        if self._running.is_set():
            return
        self._running.set()
        threading.Thread(target=self._loop, daemon=True, name="ember-life").start()

    def stop(self) -> None:
        self._running.clear()

    def _loop(self) -> None:
        last = time.time()
        while self._running.is_set():
            now = time.time()
            dt, last = now - last, now
            if not self._paused.is_set():
                with self.lock:
                    try:
                        self.life.beat(dt=min(dt, 5.0))
                    except Exception:  # never let one bad beat kill the life
                        log.exception("beat failed")
            time.sleep(self.life.body.beat_interval if self.realtime else 0.01)

    # --- sleep hooks -----------------------------------------------------------
    def _consolidate(self) -> bool:
        """Called every asleep beat in the consolidate phase. True when finished."""
        if self._train_thread is None:
            new = self.life.memory.lessons(untrained_only=True)
            if not new or not self.mind.available:
                return True
            old = [l for l in self.life.memory.lessons() if l["trained"] > 0]
            rehearse = [l for l in old if l["kind"] == "identity"]
            others = [l for l in old if l["kind"] != "identity"]
            rehearse += random.sample(others, min(len(others), 2 * len(new)))
            batch = new + rehearse
            self._train_thread = threading.Thread(target=self._train, args=(batch, self.cfg.learn_epochs),
                                                  daemon=True, name="ember-dream")
            self._train_thread.start()
            return False
        if self._train_thread.is_alive():
            return False
        self._train_thread = None
        return True

    def _prune(self) -> int:
        return self.life.memory.prune_lessons()

    def _train(self, lessons: list[dict], epochs: int) -> None:
        self.learn_progress, self.learn_loss = 0.0, None

        def progress(frac: float, loss: float) -> None:
            self.learn_progress, self.learn_loss = frac, loss

        try:
            self.learn_loss = self.mind.learn([(l["prompt"], l["answer"]) for l in lessons],
                                              epochs=epochs, lr=self.cfg.learn_lr, progress=progress)
            with self.lock:
                self.life.memory.mark_trained([l["id"] for l in lessons])
                self.life._emit("learned", lessons=len(lessons), loss=self.learn_loss)
        except Exception:
            log.exception("learning failed")
        finally:
            self.learn_progress = 1.0

    def learn_now(self, lesson_ids: list[int]) -> threading.Thread:
        """Pause life, train these lessons into the weights, merge, resume."""
        with self.lock:
            lessons = self.life.memory.lessons(ids=lesson_ids)

        def run() -> None:
            self._paused.set()
            self.status = "learning"
            try:
                self._train(lessons, self.cfg.learn_epochs * 2)
            finally:
                self.status = None
                self._paused.clear()

        t = threading.Thread(target=run, daemon=True, name="ember-learn")
        t.start()
        return t

    # --- talking ---------------------------------------------------------------
    @property
    def learning(self) -> bool:
        return self.status == "learning" or (self._train_thread is not None and self._train_thread.is_alive())

    def interrupt(self) -> bool:
        if self._stop and not self._stop.is_set():
            self._stop.by_user = True  # type: ignore[attr-defined]
            self._stop.set()
            return True
        return False

    def prompt(self, text: str):
        """Validate and prepare a prompt. Returns a generator of answer pieces."""
        text = (text or "").strip()[:2000]
        if not text:
            raise ValueError("empty prompt")
        if self.learning:
            raise Busy("Ember şu an öğreniyor. Bitince uyanacak.")
        with self.lock:
            life = self.life
            if life.body.asleep:
                if life.sleep_phase in ("consolidate", "prune"):
                    raise Busy("Ember uykuda, öğrendiklerini pekiştiriyor.")
                # woken up from plain rest: a little grumpy
                life.body.asleep, life.sleep_phase, life.activity = False, None, "awake"
                life.body.stress = min(1.0, life.body.stress + 0.15)
                life._emit("woken")
            self.interrupt()
            stop = self._stop = threading.Event()
            lessons = lessons_for(text)
            name = find_name(text)
            # effort: every prompt costs a little adenosine, teaching costs more
            life.body.add_pressure(0.01 + 0.02 * math.ceil(len(text) / 80) * bool(lessons))
            self.joy = self._joy_now() + (0.5 if name else 0.15 if lessons else 0.05)
            self.joy_at = self.last_contact = time.time()
            self._save_state()
            temperature = 0.6 + 0.5 * life.body.stress
            ids = life.memory.add_lessons(lessons) if lessons else []
            life.busy = True
            life._emit("heard", chars=len(text), lessons=len(lessons))

        def stream():
            self.status, self.last_answer = "thinking", ""
            self.last_prompt_at = time.time()
            after = {"learning": False}
            try:
                for piece in self.mind.generate(text, stop, temperature, self.cfg.max_new_tokens):
                    self.last_answer += piece
                    yield {"t": piece}
            finally:
                if self.status == "thinking":
                    self.status = None
                self.life.busy = False
                after["learning"] = self._after_answer(ids, name)
            yield {"done": True, "interrupted": bool(getattr(stop, "by_user", False)),
                   "learning": after["learning"], "lessons": len(ids), "name": self.name}

        return stream()

    def _after_answer(self, lesson_ids: list[int], name: str | None) -> bool:
        """A new name is learned at once (pause, train, merge, resume). Returns True if learning."""
        if not name:
            return False
        self.name = name
        self._save_state()
        if self.mind.available and lesson_ids:
            self.learn_now(lesson_ids)
            return True
        return False

    def force_sleep(self) -> None:
        with self.lock:
            body = self.life.body
            if not body.asleep:
                body.fatigue = max(body.fatigue, body.thresholds()[0])

    # --- what the scene shows -------------------------------------------------
    def state(self) -> dict:
        with self.lock:
            s = self.life.snapshot()
            clock = self.life.clock
            days_since = (time.time() - self.last_contact) * clock.days_per_second()
            m = mood(stress=s["stress"], sleep_pressure=s["sleep_pressure"],
                     time_pressure=clock.time_pressure(), lonely=loneliness(days_since),
                     joy=self._joy_now(), asleep=s["asleep"],
                     curiosity=self.life.dna.temperament.get("curiosity", 0.5))
            status = self.status or s["activity"]
            if self._train_thread is not None and self._train_thread.is_alive():
                status = "consolidating"
            age = s["age_years"]
            years = int(age)
            pending = len(self.life.memory.lessons(untrained_only=True))
            return {
                **s,
                "name": self.name,
                "age": {"years": years, "days": int((age - years) * 365), "total_days": int(s["days_lived"])},
                "is_night": not (0.25 <= s["day_phase"] < 0.75),
                "prime_age": self.cfg.prime_age,
                "time_pressure": round(clock.time_pressure(), 3),
                "mood": m,
                "status": status,
                "status_label": STATUS_TR.get(status, status),
                "learn_progress": round(self.learn_progress, 3) if self.learning else None,
                "learn_loss": self.learn_loss,
                "lessons_pending": pending,
                "last_answer": self.last_answer,
                "genome_hues": [round(x, 4) for x in self.life.dna.genome[:3]],
                "temperament": self.life.dna.temperament,
                "mind": {"available": self.mind.available, "error": getattr(self.mind, "error", None)},
                "seconds_per_day": self.cfg.seconds_per_day,
            }

    def face_png(self, size: int = 384) -> bytes:
        size = max(64, min(768, size))
        age = self.life.age_years
        key = (size, round(min(age, 5.0) * 8) / 8)  # the face only changes while it matures
        if key not in self._face_cache:
            buf = io.BytesIO()
            render_face(self.life.dna, size, key[1]).save(buf, "PNG")
            self._face_cache = {key: buf.getvalue()}
        return self._face_cache[key]


def create_app(cfg: Config | None = None, mind_factory: Callable | None = None,
               start: bool = True, realtime: bool = True):
    from fastapi import FastAPI, HTTPException
    from fastapi.middleware.cors import CORSMiddleware
    from fastapi.responses import JSONResponse, Response, StreamingResponse

    from contextlib import asynccontextmanager

    cfg = cfg or Config()
    rt = EmberRuntime(cfg, mind_factory, realtime=realtime)

    @asynccontextmanager
    async def lifespan(_app):
        if start:
            rt.start()
        yield
        rt.stop()

    app = FastAPI(title="Ember", version="0.2.0", lifespan=lifespan)
    app.state.ember = rt
    app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
                       allow_methods=["*"], allow_headers=["*"])

    @app.get("/api/health")
    def health():
        return {"ok": True}

    @app.get("/api/state")
    def state():
        return rt.state()

    @app.get("/api/face.png")
    def face(size: int = 384):
        return Response(rt.face_png(size), media_type="image/png",
                        headers={"Cache-Control": "no-cache"})

    @app.post("/api/prompt")
    def prompt(body: PromptIn):
        try:
            gen = rt.prompt(body.text)
        except Busy as e:
            return JSONResponse({"error": str(e), "busy": True}, status_code=409)
        except ValueError as e:
            raise HTTPException(400, str(e))

        def sse():
            for ev in gen:
                yield f"data: {json.dumps(ev, ensure_ascii=False)}\n\n"

        return StreamingResponse(sse(), media_type="text/event-stream",
                                 headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})

    @app.post("/api/interrupt")
    def interrupt():
        return {"interrupted": rt.interrupt()}

    @app.post("/api/sleep")
    def sleep():
        rt.force_sleep()
        return {"ok": True}

    return app


def serve(cfg: Config | None = None) -> None:
    import uvicorn

    cfg = cfg or Config()
    uvicorn.run(create_app(cfg), host=cfg.host, port=cfg.port, log_level="info")
