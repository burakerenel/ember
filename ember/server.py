"""Local web API for the space interface.

    python -m ember serve          # http://localhost:8000/api/state

One individual lives in ``EMBER_HOME`` and keeps living across restarts. The
life loop (heartbeat, self-practice, two-process sleep) runs in a thread.

Talking to Ember:

* ``POST /api/prompt``   one prompt, streamed answer (server-sent events). No
  history: the prompt is the whole context, so what Ember knows has to be in
  its weights. A new prompt or ``POST /api/interrupt`` cuts the answer short.
* After the answer, the tutor model reads what you wrote (see ``tutor.py``) and
  turns every fact in it (its name, its father's name, anything) into question
  and answer pairs. Those are trained into the weights at once: Ember stops
  talking, the model trains, merges and saves, and it can answer again. Plain
  remarks are learned in the next sleep and later pruned as text.
* ``POST /api/sleep``    put Ember to bed now.
* ``POST /api/birth``    the birth shortcut: a new Ember with the identity you give
  it (name, gender, birthplace, father, mother) is born and trained up to the
  age you pick (1-18) in minutes, on that age's curriculum.
* ``GET  /api/state``    everything the scene shows: age, time speed, mood,
  sleep pressure (S), inner clock (C), what it is doing right now.
* ``GET  /api/face.png`` the DNA nebula face at its current age.
"""
from __future__ import annotations

import io
import json
import logging
import queue
import random
import threading
import time
from pathlib import Path
from typing import Callable

from .config import Config
from .corpus import Corpus
from .dna import DNA
from . import journal
from .knowledge import ANSWER, THINK, Knowledge, identity_lessons
from .life import Life
from .mood import joy_after, loneliness, mood
from .nebula import render_face
from .teach import Lesson, understand

log = logging.getLogger("ember.server")

STATUS_TR = {
    "thinking": "düşünüyor", "learning": "öğreniyor", "consolidating": "uykuda pekiştiriyor",
    "pruning": "budama yapıyor", "sleeping": "uyuyor", "practising": "kendi kendine çalışıyor",
    "awake": "uyanık", "understanding": "söylediğini anlıyor",
    "digesting": "uyandı, dün gece öğrendiklerini işliyor",
    "growing": "doğuyor ve büyüyor",
}


class Busy(Exception):
    pass


try:  # the web API is optional; the life loop and GUI work without FastAPI
    from pydantic import BaseModel

    class PromptIn(BaseModel):
        text: str

    class BirthIn(BaseModel):
        age: int = 4
        name: str = ""
        gender: str = ""
        birthplace: str = ""
        father: str = ""
        mother: str = ""
        facts: str = ""
        minutes: float | None = None
except ImportError:  # pragma: no cover
    PromptIn = None  # type: ignore


def split_thought(text: str) -> tuple[str, str]:
    """Split "Düşünce: ... Cevap: ..." into (thought, answer) while it streams.

    A half-written marker at the end is held back so it never flickers on screen.
    """
    t = text.lstrip()
    if not t.startswith(THINK):
        if THINK.startswith(t):
            return "", ""                       # could still become "Düşünce:"
        return "", t
    rest = t[len(THINK):]
    if ANSWER in rest:
        thought, answer = rest.split(ANSWER, 1)
        return thought.strip(), answer.lstrip()
    for k in range(len(ANSWER) - 1, 0, -1):     # "... Cev" might be the start of "Cevap:"
        if rest.endswith(ANSWER[:k]):
            rest = rest[:-k]
            break
    return rest.strip(), ""


class EmberRuntime:
    """One living individual plus its language mind, shared by all requests."""

    def __init__(self, cfg: Config, mind_factory: Callable | None = None, realtime: bool = True,
                 tutor_factory: Callable | None = None):
        self.cfg = cfg
        cfg.ensure_dirs()
        self.state_path = cfg.home / "current.json"
        saved = json.loads(self.state_path.read_text()) if self.state_path.exists() else {}
        dna = None
        if saved.get("dna") and (cfg.home / saved["dna"]).exists():
            dna = DNA.load(cfg.home / saved["dna"])
        self.life = Life(cfg, dna)
        self._journal(self.life)
        self.name: str | None = saved.get("name")
        self.identity: dict = saved.get("identity") or {}
        self.last_contact: float = saved.get("last_contact", time.time())
        self.joy: float = saved.get("joy", 0.0)
        self.joy_at: float = time.time()
        body = saved.get("body") or {}
        ember_day = cfg.seconds_per_day / max(1.0, self.life.clock.speed())
        if body and time.time() - body.get("at", 0) < ember_day:
            # a quick restart: carry on where the body was
            b = self.life.body
            b.fatigue, b.asleep, b.stress = body["fatigue"], body["asleep"], body.get("stress", 0.0)
            if b.asleep:
                self.life.sleep_phase, self.life.activity = "rest", "sleeping"
        elif dna is not None:
            self.life.settle()      # a continued life: sleep pressure in step with the inner clock
        self._save_state()

        if mind_factory is None:
            from .mind import Mind
            mind_factory = Mind
        self.mind_factory = mind_factory
        self.mind = self._new_mind()
        self.corpus = Corpus(random.Random(self.life.dna.fingerprint).randrange(2**31), cfg.corpus_dir)
        self.knowledge = Knowledge(random.Random(self.life.dna.fingerprint).randrange(2**31), cfg.knowledge_dir)
        self.birth_state: dict | None = None    # the birth shortcut while it runs
        self._birth_stop = threading.Event()
        self.last_thought = ""

        self.lock = threading.RLock()          # guards life/body
        self.status: str | None = None         # thinking / learning, on top of life.activity
        self.learn_progress = 0.0
        self.learn_loss: float | None = None
        self.last_answer = ""
        self.last_prompt_at = 0.0
        self._stop: threading.Event | None = None
        self._train_thread: threading.Thread | None = None
        self._dreamt_night = -1
        self._running = threading.Event()
        self._face_cache: dict = {}
        self._inbox: "queue.Queue[str]" = queue.Queue()
        self._reading = 0                      # messages the tutor is still reading

        if tutor_factory is None and cfg.tutor_model.lower() not in ("", "none", "off", "0"):
            from .tutor import Tutor
            tutor_factory = Tutor
        self.tutor = tutor_factory(cfg.tutor_model) if tutor_factory else None

        self.life.consolidator = self._consolidate
        self.life.pruner = self._prune
        self.realtime = realtime

    def _new_mind(self):
        weights = self.cfg.home / f"brain_{self.life.dna.fingerprint}"
        seed = random.Random(self.life.dna.fingerprint).randrange(2**31)
        try:
            return self.mind_factory(self.cfg.base_model, weights, seed, size=self.cfg.brain_size)
        except TypeError:   # a mind factory without a size
            return self.mind_factory(self.cfg.base_model, weights, seed)

    # --- persistence -----------------------------------------------------------
    def _save_state(self) -> None:
        self.state_path.write_text(json.dumps({
            "dna": f"dna_{self.life.dna.fingerprint}.json", "name": self.name, "identity": self.identity,
            "last_contact": self.last_contact, "joy": self._joy_now(),
            "body": {"fatigue": self.life.body.fatigue, "asleep": self.life.body.asleep,
                     "stress": self.life.body.stress, "at": time.time()},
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
        threading.Thread(target=self._teacher, daemon=True, name="ember-teach").start()
        if self.cfg.idle_learning:
            threading.Thread(target=self._play, daemon=True, name="ember-play").start()

    def stop(self) -> None:
        self._running.clear()

    def _loop(self) -> None:
        last, n = time.time(), 0
        while self._running.is_set():
            now = time.time()
            dt, last = now - last, now
            if self.birth_state is not None:      # being born: the old body does not tick
                time.sleep(0.2)
                continue
            with self.lock:
                try:
                    self.life.beat(dt=min(dt, 5.0))
                except Exception:  # never let one bad beat kill the life
                    log.exception("beat failed")
            n += 1
            if n % 10 == 0:
                self._save_state()
            time.sleep(self.life.body.beat_interval if self.realtime else 0.01)

    def _play(self) -> None:
        """Awake and idle: a newborn brain keeps listening to simple language and
        going over what it knows, a few steps at a time. It never spends the
        learning budget all the way: when capacity runs out it rests."""
        n = 0
        while self._running.is_set():
            time.sleep(4.0 if self.realtime else 0.05)
            life = self.life
            if (self.birth_state is not None or self.status or self.learning or life.busy or life.body.asleep
                    or life.body.capacity < 0.1 or not self.mind.available
                    or not getattr(self.mind, "full_train", False)):
                continue
            age = max(1.0, life.age_years)
            known = [(l["prompt"], l["answer"]) for l in life.memory.lessons() if l["kind"] in ("fact", "identity")]
            rng = random.Random()

            def sample():
                r = rng.random()
                if known and r < 0.15:
                    return rng.choice(known)
                return self.knowledge.sample(age) if r < 0.5 else self.corpus.sample()

            n += 1
            topic = self.knowledge.sample(age)[0]
            life.practising, life.activity_detail = True, topic[:80]
            try:
                loss = self.mind.fit(sample, steps=4, lr=self.cfg.learn_lr * 0.5, save=(n % 50 == 0))
                if n % 50 == 0:
                    life._emit("practised", rounds=50, loss=round(loss, 4) if loss else None)
            except Exception:
                log.exception("idle learning failed")
            finally:
                life.practising = False

    # --- the birth shortcut ------------------------------------------------------
    def birth(self, form: dict) -> dict:
        if self.birth_state is not None:
            raise Busy("Ember zaten doğuyor.")
        age = max(1, min(18, int(form.get("age") or 4)))
        minutes = form.get("minutes")
        seconds = float(minutes) * 60 if minutes else 60.0 + 25.0 * age   # 1 yaş ~1.5 dk, 18 yaş ~8.5 dk
        seconds = max(5.0, min(seconds, 6 * 3600))
        clean = {k: str(form.get(k) or "").strip()[:60] for k in ("name", "gender", "birthplace", "father", "mother")}
        clean["gender"] = clean["gender"].lower()
        facts = str(form.get("facts") or "").strip()[:4000]
        self.interrupt()
        self._birth_stop.clear()
        self.birth_state = {"target_age": age, "progress": 0.0, "seconds": seconds, "phase": "doğuyor",
                            "loss": None, "started_at": time.time()}
        threading.Thread(target=self._birth, args=(age, seconds, clean, facts), daemon=True,
                         name="ember-birth").start()
        return dict(self.birth_state)

    def _journal(self, life: Life) -> None:
        def write(ev: dict) -> None:
            text = journal.line(ev, life.clock_text())
            if text:
                journal.log.info("%s", text)
        life.listeners.append(write)

    def _birth(self, target: int, seconds: float, ident: dict, facts_text: str) -> None:
        try:
            with self.lock:
                dna = DNA.birth(self.cfg.mode)
                self.life = Life(self.cfg, dna)
                self._journal(self.life)
                self.life.consolidator, self.life.pruner = self._consolidate, self._prune
                self.name = ident.get("name") or None
                self.identity = {**ident, "target_age": target}
                self.joy, self.joy_at, self.last_contact = 0.6, time.time(), time.time()
                self.last_answer = self.last_thought = ""
                self._face_cache = {}
                self.mind = self._new_mind()
                seed = random.Random(dna.fingerprint).randrange(2**31)
                self.corpus = Corpus(seed, self.cfg.corpus_dir)
                self.knowledge = Knowledge(seed, self.cfg.knowledge_dir)
                self._save_state()
            life, clock = self.life, self.life.clock

            # who it is: one field per fact, nothing guessed
            ident_pairs = identity_lessons(**{k: ident.get(k, "") for k in ("name", "gender", "birthplace",
                                                                               "father", "mother")})
            lessons = [Lesson("fact", q, a, 1.0, k) for k, q, a in ident_pairs]
            # anything else you wrote: the parent model reads it, line by line
            self.birth_state["phase"] = "ebeveyn okuyor"
            for line in [l for l in facts_text.splitlines() if l.strip()][:40]:
                lessons += understand(line, self.tutor).lessons
            with self.lock:
                life.memory.add_lessons(lessons)
            fact_pairs = [(l.prompt, l.answer) for l in lessons if l.kind == "fact"]
            plain = [(l.prompt, l.answer) for l in lessons if l.kind != "fact"]

            self.birth_state["phase"] = "büyüyor"
            rng = random.Random(dna.fingerprint)
            start = time.time()

            def age_now() -> float:
                frac = min(1.0, (time.time() - start) / seconds)
                return max(0.3, target * frac)

            def sample():
                r = rng.random()
                if fact_pairs and r < 0.12:       # who it is: often, but not thousands of times in a row
                    return rng.choice(fact_pairs)
                if plain and r < 0.17:
                    return rng.choice(plain)
                return self.knowledge.sample(age_now()) if r < 0.65 else self.corpus.sample()

            shown = [0]

            def progress(frac: float, loss: float) -> None:
                a = target * frac
                clock.born_at = life.dna.born_at = time.time() - clock.elapsed_for_age(a)
                self.birth_state.update(progress=round(frac, 4), loss=round(loss, 4))
                if int(frac * 10) > shown[0]:
                    shown[0] = int(frac * 10)
                    life._emit("growing", progress=round(frac, 2), age=round(a, 1), loss=round(loss, 4))

            if getattr(self.mind, "full_train", False):
                self.mind.fit(sample, steps=0, seconds=seconds, lr=2e-3, progress=progress, stop=self._birth_stop)
            elif self.mind.available:   # an older, pretrained brain: one LoRA pass over a sampled curriculum
                n = max(50, int(seconds))
                pairs = fact_pairs * 3 + plain + [self.knowledge.sample(target * (i + 1) / n) for i in range(n)]
                self.mind.learn(pairs, epochs=1, lr=self.cfg.learn_lr, progress=progress)

            with self.lock:
                clock.born_at = life.dna.born_at = time.time() - clock.elapsed_for_age(target)
                life.dna.save(self.cfg.home / f"dna_{life.dna.fingerprint}.json")
                life.lineage.data["individuals"][life.dna.fingerprint]["born_at"] = life.dna.born_at
                life.lineage._save()
                life.last_birthday = target
                life.memory.mark_trained([l["id"] for l in life.memory.lessons()])
                self._refresh_age_lessons()
                life.settle()
                life._emit("born", age=target, name=self.name)
                self._save_state()
        except Exception:
            log.exception("birth failed")
        finally:
            self.birth_state = None

    def _refresh_age_lessons(self) -> None:
        """'How old are you?' changes every year: rewrite that lesson for tonight."""
        if not self.identity:
            return
        pairs = identity_lessons(age=int(self.life.age_years))
        self.life.memory.add_lessons([Lesson("fact", q, a, 1.0, k) for k, q, a in pairs])

    # --- sleep hooks -----------------------------------------------------------
    def _consolidate(self) -> bool:
        """Called every asleep beat in the consolidate phase. True when finished."""
        t = self._train_thread
        if t is not None and t.is_alive():
            return False
        if self._dreamt_night == self.life.nights:
            return True
        self._dreamt_night = self.life.nights
        self._refresh_age_lessons()
        new = self.life.memory.lessons(untrained_only=True)
        if not new or not self.mind.available:
            return True
        old = [l for l in self.life.memory.lessons() if l["trained"] > 0]
        rehearse = [l for l in old if l["kind"] in ("identity", "fact")]
        others = [l for l in old if l["kind"] not in ("identity", "fact")]
        rehearse += random.sample(others, min(len(others), 2 * len(new)))
        self._train_thread = threading.Thread(target=self._train, args=(new + rehearse, self.cfg.learn_epochs),
                                              daemon=True, name="ember-dream")
        self._train_thread.start()
        return False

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

    def learn_now(self, lesson_ids: list[int]) -> None:
        """Stop talking, train these lessons into the weights, merge, go on."""
        with self.lock:
            lessons = self.life.memory.lessons(ids=lesson_ids)
            self.life.learning = True
        self.status = "learning"
        try:
            self._train(lessons, self.cfg.learn_epochs * 2)
        finally:
            self.status = None
            self.life.learning = False

    # --- reading what the user wrote --------------------------------------------
    def _teacher(self) -> None:
        while self._running.is_set():
            try:
                text = self._inbox.get(timeout=0.5)
            except queue.Empty:
                continue
            try:
                self.digest(text)
            except Exception:
                log.exception("could not learn from a message")
            finally:
                self._reading -= 1

    def digest(self, text: str) -> None:
        """Have the tutor read one message, store its lessons, learn the facts at once."""
        self.status = "understanding"
        try:
            u = understand(text, self.tutor)
        finally:
            if self.status == "understanding":
                self.status = None
        with self.lock:
            ids = self.life.memory.add_lessons(u.lessons) if u.lessons else []
            facts = [i for i, l in zip(ids, u.lessons) if l.kind == "fact"]
            if u.name:
                self.name = u.name
            if facts:
                self.joy = self._joy_now() + (0.5 if u.name else 0.15)
                self.joy_at = time.time()
            self._save_state()
            self.life._emit("understood", question=u.is_question, facts=len(u.facts),
                            lessons=len(ids), name=u.name)
        if facts and self.mind.available:
            self.learn_now(facts)

    # --- talking ---------------------------------------------------------------
    @property
    def learning(self) -> bool:
        return self.status == "learning" or (self._train_thread is not None and self._train_thread.is_alive())

    @property
    def reading(self) -> bool:
        return self._reading > 0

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
        if self.birth_state is not None:
            raise Busy("Ember şu an doğuyor ve büyüyor. Bitince konuşabilirsiniz.")
        if self.learning:
            raise Busy("Ember şu an öğrendiklerini ağırlıklarına işliyor. Bitince yine konuşur.")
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
            life.body.add_pressure(0.003)      # every prompt costs a little adenosine
            self.joy = self._joy_now() + 0.05
            self.joy_at = self.last_contact = time.time()
            self._save_state()
            temperature = 0.6 + 0.5 * life.body.stress
            life.busy = True
            life._emit("heard", chars=len(text))

        def stream():
            self.status, self.last_answer, self.last_thought = "thinking", "", ""
            self.last_prompt_at = time.time()
            full = ""
            try:
                for piece in self.mind.generate(text, stop, temperature, self.cfg.max_new_tokens):
                    full += piece
                    thought, answer = split_thought(full)
                    if len(thought) > len(self.last_thought):
                        yield {"think": thought[len(self.last_thought):]}
                        self.last_thought = thought
                    if len(answer) > len(self.last_answer):
                        yield {"t": answer[len(self.last_answer):]}
                        self.last_answer = answer
            finally:
                if self.status == "thinking":
                    self.status = None
                self.life.busy = False
                self.life._emit("answered", thought=self.last_thought, answer=self.last_answer,
                                interrupted=bool(getattr(stop, "by_user", False)))
                reading = self._after_answer(text)
            yield {"done": True, "interrupted": bool(getattr(stop, "by_user", False)),
                   "reading": reading, "name": self.name}

        return stream()

    def _after_answer(self, text: str) -> bool:
        """Hand the message to the tutor. Returns True if it is read in the background."""
        if self.tutor is not None and self._running.is_set():
            self._reading += 1
            self._inbox.put(text)
            return True
        self.digest(text)          # no tutor (or no loop running): plain lesson, right now
        return False

    def force_sleep(self) -> None:
        with self.lock:
            self.life.nap()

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
            if self.birth_state is not None:
                status = "growing"
            elif self._train_thread is not None and self._train_thread.is_alive():
                status = "consolidating" if s["asleep"] else "digesting"
            elif status in ("awake", "practising") and self.reading:
                status = "understanding"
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
                "last_thought": self.last_thought,
                "birth": dict(self.birth_state) if self.birth_state else None,
                "identity": self.identity or None,
                "genome_hues": [round(x, 4) for x in self.life.dna.genome[:3]],
                "temperament": self.life.dna.temperament,
                "mind": {"available": self.mind.available, "error": getattr(self.mind, "error", None)},
                "tutor": None if self.tutor is None else {
                    "loading": getattr(self.tutor, "loading", False),
                    "error": getattr(self.tutor, "error", None)},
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
               start: bool = True, realtime: bool = True, tutor_factory: Callable | None = None):
    from fastapi import FastAPI, HTTPException
    from fastapi.middleware.cors import CORSMiddleware
    from fastapi.responses import JSONResponse, Response, StreamingResponse

    from contextlib import asynccontextmanager

    cfg = cfg or Config()
    rt = EmberRuntime(cfg, mind_factory, realtime=realtime, tutor_factory=tutor_factory)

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

    @app.post("/api/birth")
    def birth(body: BirthIn):
        try:
            return rt.birth(body.model_dump())
        except Busy as e:
            return JSONResponse({"error": str(e), "busy": True}, status_code=409)

    @app.post("/api/sleep")
    def sleep():
        rt.force_sleep()
        return {"ok": True}

    return app


def serve(cfg: Config | None = None) -> None:
    import uvicorn

    cfg = cfg or Config()
    journal.setup()
    uvicorn.run(create_app(cfg), host=cfg.host, port=cfg.port, log_level="warning", access_log=False)
