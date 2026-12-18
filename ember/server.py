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
import inspect
import threading
import time
from pathlib import Path
from typing import Callable

from .config import Config
from .corpus import Corpus
from .dna import DNA
from . import journal
from . import feeding, mindview
from .chemistry import LABELS_TR as CHEM_TR, Chemistry
from .knowledge import ANSWER, THINK, Knowledge, age_lessons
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
    "feeding": "merak ettiğini soruyor",
    "listening": "dinliyor, birazdan bakacak",
}


class Busy(Exception):
    pass


try:  # the web API is optional; the life loop and GUI work without FastAPI
    from pydantic import BaseModel

    class PromptIn(BaseModel):
        text: str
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
        self.last_meal = tuple(saved["last_meal"]) if saved.get("last_meal") else None
        chem = saved.get("chem") or {}
        self.chem = Chemistry(chem.get("levels"), chem.get("at"))   # dopamine, octopamine, unease
        self._surprise_base: float | None = saved.get("surprise_base")
        self.last_surprise: float | None = None
        self.last_prompt, self.last_prompt_answer = "", ""
        self.last_question = ""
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
        # The turning reflex: a message is never refused. It sets ``calling``, every
        # training loop stops after the step it is on and saves, and Ember turns to it.
        self.calling = threading.Event()
        self._callers = 0
        self._callers_lock = threading.Lock()
        self._talk = threading.Lock()          # one answer at a time
        self._pending: list[int] = []          # facts whose training a message cut short
        self.watch = mindview.LayerWatch()     # the layers lighting up while it thinks
        self._concepts: tuple[float, dict] | None = None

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
            "dna": f"dna_{self.life.dna.fingerprint}.json", "name": self.name, "last_meal": self.last_meal,
            "chem": self.chem.to_json(), "surprise_base": self._surprise_base,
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
            with self.lock:
                self.chem.decay(now)
                self.life.body.arousal = self.chem.octopamine        # touch keeps it up and awake
                self.life.body.unease = self.chem.unease
                try:
                    self.life.beat(dt=min(dt, 5.0))
                except Exception:  # never let one bad beat kill the life
                    log.exception("beat failed")
            n += 1
            if n % 10 == 0:
                self._save_state()
            time.sleep(self.life.body.beat_interval if self.realtime else 0.01)

    def _play(self) -> None:
        """Awake and idle. At meal times Ember feeds: it asks its own question about
        what it is least sure of (see ``feeding.py``). In between, a newborn brain
        goes over its age's lessons, simple language and what it knows, a few steps
        at a time. It never spends the learning budget all the way: when capacity
        runs out it rests."""
        n = 0
        while self._running.is_set():
            time.sleep(4.0 if self.realtime else 0.05)
            life = self.life
            if (self.status or self.learning or life.busy or life.body.asleep or self.calling.is_set()
                    or life.body.capacity < 0.1 or not self.mind.available):
                continue
            age = max(1.0, life.age_years)
            known = [(l["prompt"], l["answer"]) for l in life.memory.lessons() if l["kind"] in ("fact", "identity")]
            meal = feeding.meal_due(life.clock.day_phase(), life.clock.days_lived(), self.last_meal)
            if meal is not None and self.tutor is not None and getattr(self.tutor, "available", False):
                self.feed(meal, known, age)
                continue
            if not getattr(self.mind, "full_train", False):
                continue
            rng = random.Random()

            def sample():
                r = rng.random()
                if known and r < 0.15:
                    return rng.choice(known)
                if r < 0.5:
                    q, a = self.knowledge.sample(age)
                    # sometimes it overhears the whole exchange: that is how it learns to ask
                    return feeding.overheard(q, a) if rng.random() < 0.2 else (q, a)
                return self.corpus.sample()

            n += 1
            topic = self.knowledge.sample(age)[0]
            life.practising, life.activity_detail = True, topic[:80]
            try:
                keen = 1.0 + self.chem.dopamine                      # a recent good question: it practises harder
                loss = self.mind.fit(sample, steps=4, lr=self.cfg.learn_lr * 0.5 * keen, save=(n % 50 == 0),
                                     stop=self.calling)
                if n % 50 == 0:
                    life._emit("practised", rounds=50, loss=round(loss, 4) if loss else None)
            except Exception:
                log.exception("idle learning failed")
            finally:
                life.practising = False

    def feed(self, meal: tuple[int, int] | None = None, known: list | None = None,
             age: float | None = None) -> "feeding.Meal | None":
        """One meal: Ember asks its own question and learns from the parent's answer."""
        life = self.life
        age = max(1.0, life.age_years) if age is None else age
        if known is None:
            known = [(l["prompt"], l["answer"]) for l in life.memory.lessons() if l["kind"] in ("fact", "identity")]
        rng = random.Random()
        candidates = list(known[-6:]) + [self.knowledge.sample(age) for _ in range(6)]
        self.status = "feeding"
        life.practising, life.activity_detail = True, ""
        try:
            def asked(q: str) -> None:
                self.last_question = life.activity_detail = q

            m = feeding.feed(self.mind, self.tutor, candidates, age, rng, lr=self.cfg.learn_lr,
                             on_question=asked, stop=self.calling)
        except Exception:
            log.exception("feeding failed")
            m = None
        finally:
            life.practising = False
            if self.status == "feeding":
                self.status = None
        if meal is not None and not self.calling.is_set():
            self.last_meal = meal              # a meal cut short by a message is eaten later
        if m is not None:
            self.last_question = m.question
            if m.answer:
                with self.lock:
                    ids = life.memory.add_lessons([Lesson("teaching", m.question, m.answer, 0.6)])
                    life.memory.mark_trained(ids)      # already in the weights; pruned as text later
            dopamine = None
            if m.after is not None and m.before > 0 and m.after < m.before:
                # dopamine: how much less surprised the answer left it
                dopamine = self.chem.pulse("dopamine", min(1.0, 3.0 * (m.before - m.after) / m.before))
            life._emit("fed", question=m.question, answer=m.answer, before=round(m.before, 3),
                       after=None if m.after is None else round(m.after, 3), rewarded=m.rewarded,
                       dopamine=None if dopamine is None else round(dopamine, 3))
        with self.lock:
            self._save_state()
        return m

    def _journal(self, life: Life) -> None:
        def write(ev: dict) -> None:
            text = journal.line(ev, life.clock_text())
            if text:
                journal.log.info("%s", text)
        life.listeners.append(write)

    def _refresh_age_lessons(self) -> None:
        """'How old are you?' changes every year: rewrite that lesson for tonight."""
        pairs = age_lessons(int(self.life.age_years))
        self.life.memory.add_lessons([Lesson("fact", q, a, 1.0, k) for k, q, a in pairs])

    # --- sleep hooks -----------------------------------------------------------
    def _consolidate(self) -> bool:
        """Called every asleep beat in the consolidate phase. True when finished."""
        t = self._train_thread
        if t is not None and t.is_alive():
            return False
        if self._dreamt_night == self.life.nights:
            return True
        if self.calling.is_set():
            return False                       # someone is talking to it; it is waking up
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
                                              kwargs={"stop": self.calling}, daemon=True, name="ember-dream")
        self._train_thread.start()
        return False

    def _prune(self) -> int:
        return self.life.memory.prune_lessons()

    def _train(self, lessons: list[dict], epochs: int, stop: threading.Event | None = None) -> bool:
        """Train lessons into the weights. False if a message cut it short (after a whole step)."""
        self.learn_progress, self.learn_loss = 0.0, None

        def progress(frac: float, loss: float) -> None:
            self.learn_progress, self.learn_loss = frac, loss

        pairs = [(l["prompt"], l["answer"]) for l in lessons]
        try:
            if stop is not None and "stop" in inspect.signature(self.mind.learn).parameters:
                self.learn_loss = self.mind.learn(pairs, epochs=epochs, lr=self.cfg.learn_lr,
                                                  progress=progress, stop=stop)
            else:
                self.learn_loss = self.mind.learn(pairs, epochs=epochs, lr=self.cfg.learn_lr, progress=progress)
            if stop is not None and stop.is_set():
                self.life._emit("paused", lessons=len(lessons))
                return False
            with self.lock:
                self.life.memory.mark_trained([l["id"] for l in lessons])
                self.life._emit("learned", lessons=len(lessons), loss=self.learn_loss)
        except Exception:
            log.exception("learning failed")
        finally:
            self.learn_progress = 1.0
        return True

    def learn_now(self, lesson_ids: list[int]) -> None:
        """Stop talking, train these lessons into the weights, merge, go on."""
        with self.lock:
            lessons = self.life.memory.lessons(ids=lesson_ids)
            self.life.learning = True
        self.status = "learning"
        try:
            if not self._train(lessons, self.cfg.learn_epochs * 2, stop=self.calling):
                self._pending = sorted(set(self._pending) | set(lesson_ids))   # finish once it has answered
        finally:
            self.status = None
            self.life.learning = False

    # --- reading what the user wrote --------------------------------------------
    def _teacher(self) -> None:
        while self._running.is_set():
            try:
                text = self._inbox.get(timeout=0.5)
            except queue.Empty:
                life = self.life
                if (self._pending and not self.calling.is_set() and not life.busy
                        and not life.body.asleep and self.mind.available):
                    ids, self._pending = self._pending, []
                    try:
                        self.learn_now(ids)
                    except Exception:
                        log.exception("could not finish learning")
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
            if u.tone is not None:
                if u.tone < -0.1:
                    level = self.chem.pulse("unease", min(1.0, -u.tone * 0.6))
                    self.life._emit("uneasy", source="tone", tone=round(u.tone, 2), level=round(level, 3))
                elif u.tone > 0.1:
                    self.chem.levels["unease"] *= 1.0 - 0.5 * u.tone      # kindness settles it
            self._save_state()
            self.life._emit("understood", question=u.is_question, facts=len(u.facts),
                            lessons=len(ids), name=u.name)
        if facts and self.mind.available:
            if self.calling.is_set() or self.life.busy:
                self._pending = sorted(set(self._pending) | set(facts))   # someone is talking: later
            else:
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

    def _occupied(self) -> bool:
        """Still finishing a training step, a meal or a round of practice."""
        return (self.learning or self.status == "feeding" or self.life.practising
                or (self._train_thread is not None and self._train_thread.is_alive()))

    @property
    def listening(self) -> bool:
        return self._callers > 0

    def prompt(self, text: str):
        """Validate a message and return a generator of what happens next.

        A message is never refused. If Ember is in the middle of learning, feeding or
        practising, the turning reflex stops that work after the step it is on (the
        weights are saved), and the first event says it is listening. Then it answers.
        """
        text = (text or "").strip()[:2000]
        if not text:
            raise ValueError("empty prompt")
        with self._callers_lock:
            self._callers += 1
            self.calling.set()
        self.chem.pulse("octopamine", 0.35)    # a touch: it wakes up and stays up for a while
        self.interrupt()                       # a new message cuts the answer it was giving
        return self._converse(text)

    def _converse(self, text: str):
        called = True

        def hang_up() -> None:
            nonlocal called
            if called:
                called = False
                with self._callers_lock:
                    self._callers -= 1
                    if self._callers == 0:
                        self.calling.clear()

        stop: threading.Event | None = None
        try:
            if self._occupied() or self._talk.locked():
                yield {"waiting": STATUS_TR["listening"]}
            with self._talk:
                deadline = time.time() + 120
                while self._occupied() and time.time() < deadline:
                    time.sleep(0.05)
                with self.lock:
                    life = self.life
                    if life.body.asleep:
                        # woken up; from the middle of a dream it is grumpier
                        deep = life.sleep_phase in ("consolidate", "prune")
                        life.body.asleep, life.sleep_phase, life.activity = False, None, "awake"
                        life.body.stress = min(1.0, life.body.stress + (0.3 if deep else 0.15))
                        life._emit("woken")
                    stop = self._stop = threading.Event()
                    life.body.add_pressure(0.003)      # every prompt costs a little adenosine
                    self.joy = self._joy_now() + 0.05
                    self.joy_at = self.last_contact = time.time()
                    self._save_state()
                    temperature = (0.6 + 0.5 * life.body.stress + 0.15 * self.chem.octopamine
                                   + 0.2 * self.chem.unease)
                    life.busy = True
                    life._emit("heard", chars=len(text))
                hang_up()
                self._feel_surprise(text)
                self.status, self.last_answer, self.last_thought = "thinking", "", ""
                self.last_prompt_at = time.time()
                full = ""
                model = getattr(self.mind, "model", None)
                self.watch.on = model is not None and self.watch.attach(model)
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
                    self.watch.on = False
                    if self.status == "thinking":
                        self.status = None
                    self.life.busy = False
                    self.life._emit("answered", thought=self.last_thought, answer=self.last_answer,
                                    interrupted=bool(getattr(stop, "by_user", False)))
                    self.last_prompt, self.last_prompt_answer = text, self.last_answer
                    reading = self._after_answer(text)
            yield {"done": True, "interrupted": bool(getattr(stop, "by_user", False)),
                   "reading": reading, "name": self.name}
        finally:
            hang_up()

    def _feel_surprise(self, text: str) -> None:
        """Ember's own surprise at what it hears, right after what it last said. Its
        language model always expects the next words; when what comes is far less
        likely than what it usually hears, unease rises. Nothing reads keywords."""
        fn = getattr(self.mind, "surprise", None)
        if fn is None or not self.mind.available:
            return
        recent = self.last_prompt and time.time() - self.last_prompt_at < 600
        context = (f"User: {self.last_prompt}\nAssistant: {self.last_prompt_answer}\n" if recent else "")
        try:
            s = fn(context, f"User: {text.strip()}")
        except Exception:
            log.exception("surprise failed")
            return
        if s is None:
            return
        self.last_surprise = s
        base = self._surprise_base
        if base is not None and s > base * 1.15:
            level = self.chem.pulse("unease", min(1.0, 1.5 * (s - base) / max(base, 1e-3)))
            self.life._emit("uneasy", source="surprise", surprise=round(s, 3), usual=round(base, 3),
                            level=round(level, 3))
        self._surprise_base = s if base is None else 0.9 * base + 0.1 * s

    def _after_answer(self, text: str) -> bool:
        """Hand the message to the tutor. Returns True if it is read in the background."""
        if self.tutor is not None and self._running.is_set():
            self._reading += 1
            self._inbox.put(text)
            return True
        self.digest(text)          # no tutor (or no loop running): plain lesson, right now
        return False

    # --- a window into its mind ------------------------------------------------
    def concept_map(self) -> dict:
        """The words it has met, placed by its own vectors (cached for a few seconds)."""
        if self._concepts and time.time() - self._concepts[0] < 10:
            return self._concepts[1]
        age = max(1.0, self.life.age_years)
        with self.lock:
            texts = [f"{l['prompt']} {l['answer']}" for l in self.life.memory.lessons()]
        rng_texts = [" ".join(self.knowledge.sample(age)) for _ in range(80)]
        rng_texts += [" ".join(self.corpus.sample()) for _ in range(80)]
        words = mindview.known_words(texts * 3 + rng_texts)
        m = mindview.concept_map(self.mind, words)
        if m.get("nodes"):
            self._concepts = (time.time(), m)
        return m

    def force_sleep(self) -> None:
        with self.lock:
            self.life.nap()

    # --- what the scene shows -------------------------------------------------
    def state(self) -> dict:
        with self.lock:
            s = self.life.snapshot()
            clock = self.life.clock
            days_since = (time.time() - self.last_contact) * clock.days_per_second()
            chem = self.chem.snapshot()
            m = mood(stress=min(1.0, s["stress"] + 0.5 * chem["unease"]), sleep_pressure=s["sleep_pressure"],
                     time_pressure=clock.time_pressure(), lonely=loneliness(days_since),
                     joy=self._joy_now() + 0.5 * chem["dopamine"], asleep=s["asleep"],
                     curiosity=self.life.dna.temperament.get("curiosity", 0.5))
            status = self.status or s["activity"]
            if self.listening:
                status = "listening"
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
                "last_question": self.last_question,
                "listening": self.listening,
                "chemicals": [{"key": k, "label": CHEM_TR[k], "level": v} for k, v in chem.items()],
                "surprise": None if self.last_surprise is None else round(self.last_surprise, 3),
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

    @app.get("/api/mind/concepts")
    def concepts():
        return rt.concept_map()

    @app.get("/api/mind/layers")
    def layers():
        return rt.watch.snapshot()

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
    journal.setup()
    uvicorn.run(create_app(cfg), host=cfg.host, port=cfg.port, log_level="warning", access_log=False)
