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
  and answer pairs. They are kept as short-term traces in RAM
  (``hippocampus.py``) and pressed into the weights at once; in the night every
  trace of the day is trained in again with replay the model makes up itself,
  and then let go. What Ember knows lives only in its weights.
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
import math
import threading
import time
from pathlib import Path
from collections import deque
from typing import Callable

from .config import Config
from .corpus import Corpus
from .dna import DNA
from . import journal
from . import admin, feeding, growth, mindview
from .activity import AWAKE, CONSOLIDATING, EXPLORING, FEEDING, LEARNING, PRACTISING, SLEEPING, THINKING
from .chemistry import LABELS_TR as CHEM_TR, Chemistry
from .knowledge import GENDERS, LANGUAGES, MARKERS, Knowledge, age_lessons, identity_lessons
from .life import Life
from .mood import loneliness, mood
from .senses import Senses
from .taste import taste
from .antenna import Antenna
from .avoidance import Avoidance, Either
from .eye import Eye
from .nebula import render_face
from .remote_tutor import can_answer, describe
from .teach import Lesson, format_prompt, understand
from .usage import Usage

log = logging.getLogger("ember.server")

STATUS_TR = {
    "thinking": "düşünüyor", "learning": "öğreniyor", "consolidating": "uykuda pekiştiriyor",
    "pruning": "budama yapıyor", "sleeping": "uyuyor", "practising": "kendi kendine çalışıyor",
    "awake": "uyanık", "understanding": "söylediğini anlıyor",
    "digesting": "uyandı, dün gece öğrendiklerini işliyor",
    "feeding": "merak ettiğini soruyor",
    "listening": "dinliyor, birazdan bakacak",
    "orienting": "bir şey geliyor, kokusunu alıyor",
    "startled": "irkildi, öğrenmeyi bıraktı",
    "exploring": "bildiğinin kenarında dolaşıyor",
}


try:  # the web API is optional; the life loop and GUI work without FastAPI
    from pydantic import BaseModel

    class PromptIn(BaseModel):
        text: str

    class TypingIn(BaseModel):
        draft: str = ""
        gaps: list[float] = []

    class SetupIn(BaseModel):
        language: str
        name: str | None = None
        gender: str | None = None
except ImportError:  # pragma: no cover
    PromptIn = TypingIn = SetupIn = None  # type: ignore


def split_thought(text: str) -> tuple[str, str]:
    """Split "Düşünce: ... Cevap: ..." (or the same in another language Ember may be
    brought up in) into (thought, answer) while it streams.

    A half-written marker at the end is held back so it never flickers on screen.
    """
    t = text.lstrip()
    pair = next(((th, an) for th, an in MARKERS.values() if t.startswith(th)), None)
    if pair is None:
        if t and any(th.startswith(t) for th, _ in MARKERS.values()):
            return "", ""                       # could still become "Düşünce:"
        return "", t
    think, answer_mark = pair
    rest = t[len(think):]
    if answer_mark in rest:
        thought, answer = rest.split(answer_mark, 1)
        return thought.strip(), answer.lstrip()
    for k in range(len(answer_mark) - 1, 0, -1):     # "... Cev" might be the start of "Cevap:"
        if rest.endswith(answer_mark[:k]):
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
        # looked after from the dashboard and tools/emberctl.py (admin.py)
        self.started_at = time.time()
        self.paused: bool = bool(saved.get("paused"))      # no learning by itself while paused
        saved_limit = saved.get("daily_questions")         # None: never changed, .env decides
        self.daily_questions: int = cfg.tutor_daily_questions if saved_limit is None else int(saved_limit)
        self._limit_changed = saved_limit is not None
        self.usage = Usage(cfg.home / "usage.json")
        self.last_exam: dict | None = None
        self.exam_lock = threading.Lock()
        # who it is, chosen by the user when it is set up (``setup``): the language it grows up
        # in and its gender. An Ember from before the setup existed has neither until asked.
        self.language: str | None = saved.get("language") if saved.get("language") in LANGUAGES else None
        self.gender: str | None = saved.get("gender") if saved.get("gender") in GENDERS else None
        self.is_set_up: bool = bool(saved.get("setup"))
        # just born and not set up yet: it waits, hearing nothing, until its language is chosen
        self.awaiting_setup: bool = bool(saved.get("awaiting_setup", not saved)) and not self.is_set_up
        self.genes = self.life.genes
        chem = saved.get("chem") or {}
        self.chem = Chemistry(chem.get("levels"), chem.get("at"), self.genes)   # dopamine, octopamine, unease
        self.senses = Senses(self.genes, saved.get("senses"))     # every input reaches the dials here
        self._surprise_base: float | None = saved.get("surprise_base")
        self._taste_base: float | None = saved.get("taste_base")    # how surprising answers usually are
        self._warm_felt = self._cool_felt = 0.0
        self.antenna = Antenna(self.genes, saved.get("antenna"))             # smell and hearing
        self.startle = threading.Event()                                   # the escape reflex
        self._startled_at = 0.0
        self.avoidance = Avoidance(self.genes)                             # RAM only
        self.eye = Eye(self.genes, self.life.dna.rng("eye"))               # compound eye, RAM only
        self._usual_len: float | None = saved.get("usual_len")
        self.last_surprise: float | None = None
        self.last_prompt, self.last_prompt_answer = "", ""
        self.last_question, self.last_question_answer = "", ""     # what it last asked itself
        self.meals: deque[dict] = deque(maxlen=5)      # its last questions and the answers, RAM only
        self.last_contact: float = saved.get("last_contact", time.time())
        body = saved.get("body") or {}
        ember_day = cfg.seconds_per_day
        if body and time.time() - body.get("at", 0) < ember_day:
            # a quick restart: carry on where the body was
            b = self.life.body
            b.fatigue, b.asleep, b.stress = body["fatigue"], body["asleep"], body.get("stress", 0.0)
            b.hunger = body.get("hunger", 0.0)
            self.life.doing.reset(SLEEPING if b.asleep else AWAKE)
        elif dna is not None:
            self.life.settle()      # a continued life: sleep pressure in step with the inner clock
        self._save_state()

        if mind_factory is None:
            from .mind import Mind
            mind_factory = Mind
        self.mind_factory = mind_factory
        self.mind = self._new_mind()
        self.corpus = Corpus(random.Random(self.life.dna.fingerprint).randrange(2**31), cfg.corpus_dir,
                             lang=self.language)
        self.knowledge = Knowledge(random.Random(self.life.dna.fingerprint).randrange(2**31), cfg.knowledge_dir,
                                   lang=self.language)
        self.last_thought = ""

        self.lock = threading.RLock()          # guards life/body
        self.learn_progress = 0.0
        self.learn_loss: float | None = None
        self.last_answer = ""
        self.last_prompt_at = 0.0
        self._stop: threading.Event | None = None
        self._train_thread: threading.Thread | None = None
        self._dreamt_night = -1
        self._grown_night = -1
        self._running = threading.Event()
        self._face_cache: dict = {}
        self._inbox: "queue.Queue[str]" = queue.Queue()
        self._reading = 0                      # messages the tutor is still reading
        # The turning reflex: a message is never refused. It sets ``calling``; the
        # activity Ember is in (life.doing) finishes the step it is on, saves and
        # ends, and only then does Ember start thinking about the message.
        self.calling = threading.Event()
        self._callers = 0
        self._callers_lock = threading.Lock()
        self._talk = threading.Lock()          # one answer at a time
        self._pending: list[int] = []          # facts whose training a message cut short
        self.watch = mindview.LayerWatch()     # the layers lighting up while it thinks
        self._brain: growth.Brain | None = None     # its shape: the fly core and what it grew
        self._concepts: tuple[float, dict] | None = None

        if tutor_factory is None and cfg.tutor_model.lower() not in ("", "none", "off", "0"):
            from .remote_tutor import make_tutor
            tutor_factory = lambda spec: make_tutor(spec, self.daily_questions, self.usage)
        self.tutor = tutor_factory(cfg.tutor_model) if tutor_factory else None
        if self.tutor is not None:
            self.tutor.language = self.language    # it answers in the language Ember grows up in

        self.life.consolidator = self._consolidate
        self.life.pruner = self._prune
        self.realtime = realtime

    def apply_limit(self) -> None:
        self._limit_changed = True
        for t in getattr(self.tutor, "tutors", [self.tutor]):
            if hasattr(t, "daily_questions"):
                t.daily_questions = self.daily_questions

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
            "dna": f"dna_{self.life.dna.fingerprint}.json", "name": self.name,
            "language": self.language, "gender": self.gender, "setup": self.is_set_up,
            "awaiting_setup": self.awaiting_setup, "paused": self.paused,
            "daily_questions": self.daily_questions if self._limit_changed else None,
            "chem": self.chem.to_json(), "senses": self.senses.to_json(), "surprise_base": self._surprise_base, "taste_base": self._taste_base,
            "antenna": self.antenna.to_json(),
            "usual_len": self._usual_len,
            "last_contact": self.last_contact,
            "body": {"fatigue": self.life.body.fatigue, "asleep": self.life.body.asleep,
                     "stress": self.life.body.stress, "hunger": self.life.body.hunger, "at": time.time()},
        }, ensure_ascii=False, indent=2))

    def feel(self, about: str | None = None, **features) -> dict:
        """One moment through the sense layer (see senses.py). Returns the drives.
        ``about`` is the concept that caused it, if there is one: a sharp rise of
        unease startles Ember and marks that concept to be avoided (avoidance.py)."""
        with self.lock:
            drives = self.senses.feel(features, self.life.body, self.chem)
            if drives["unease"] > 0:
                self.life._emit("uneasy", features={k: round(v, 3) for k, v in features.items()},
                                level=round(self.chem.unease, 3))
            if drives["unease"] > self.genes["startle"]:
                self.startle.set()                   # learning under way stops before its next update
                self._startled_at = time.time()
                self.life.doing.note("irkildi")
                self.life._emit("startled", drive=round(drives["unease"], 3), about=(about or "")[:80])
                if about:
                    try:
                        vec = self.mind.vector(about) if hasattr(self.mind, "vector") else None
                    except Exception:
                        vec = None
                    m = self.avoidance.mark(vec, drives["unease"], about)
                    if m is not None:
                        self.life._emit("avoid", about=m.text, count=m.count)
            return drives

    def _repel(self, q: str, a: str) -> float:
        if not self.avoidance.marks or not hasattr(self.mind, "vector"):
            return 0.0
        try:
            return self.avoidance.repel(self.mind.vector(f"{q} {a}"))
        except Exception:
            return 0.0

    @property
    def startled(self) -> bool:
        return self.startle.is_set()

    def taste(self, trace_ids: list[int]) -> list:
        """Taste new traces before they are eaten (taste.py); the taste goes through
        the sense layer like any other stimulus and stays on the trace for the night."""
        tastes = []
        for t in self.life.hippocampus.traces(ids=trace_ids):
            try:
                tt = taste(self.mind, t["prompt"], t["answer"], self._taste_base)
            except Exception:
                log.exception("tasting failed")
                tt = None
            if tt is None:
                continue
            self.life.hippocampus.set_taste(t["id"], tt.sweet, tt.bitter)
            a = self.genes["surprise_adapt"]
            self._taste_base = tt.surprise if self._taste_base is None else (1 - a) * self._taste_base + a * tt.surprise
            self.feel(about=t["prompt"], sweet=tt.sweet, bitter=tt.bitter)
            self.life._emit("tasted", prompt=t["prompt"], sweet=round(tt.sweet, 3), bitter=round(tt.bitter, 3))
            tastes.append(tt)
        return tastes

    def typing(self, draft: str, gaps: list[float]) -> dict:
        """Someone is typing (nothing sent yet). Smell the draft, hear the rhythm,
        and forget the draft. Smell is skipped if the weights are busy learning."""
        scent, s = 0.0, None
        mind = self.mind
        if draft.strip() and getattr(mind, "available", False) and getattr(mind, "surprise", None):
            lock = getattr(mind, "lock", None)
            if lock is None or lock.acquire(blocking=False):
                try:
                    s = mind.surprise("", f"User: {draft.strip()}")
                except Exception:
                    log.exception("smell failed")
                finally:
                    if lock is not None:
                        lock.release()
            scent = self.antenna.smell(s, self._surprise_base)
        words = [len(w) for w in draft.split()[:-1]] if draft else []    # the finished words
        with self.lock:
            heard = self.antenna.hear([max(0.0, float(x)) for x in gaps][-64:], words[-8:])
            drives = self.feel(scent=scent, strange_song=heard["strange"],
                               familiar_song=heard["familiar"] if gaps else 0.0, loud=heard["loud"])
            self.antenna.last = {"scent": round(scent, 3), "strange": round(heard["strange"], 3),
                                 "familiar": round(heard["familiar"], 3), "loud": round(heard["loud"], 3),
                                 "at": time.time()}
        return {**self.antenna.last, "drives": {k: round(v, 3) for k, v in drives.items()}}

    @property
    def orienting(self) -> bool:
        return time.time() - self.antenna.last["at"] < self.genes["orient_seconds"]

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
                if self._brain is not None:           # octopamine turns up the grown part
                    self._brain.modulation = 1.0 + self.genes["neuromod"] * self.chem.octopamine
                try:
                    self.life.beat(dt=min(dt, 5.0))
                except Exception:  # never let one bad beat kill the life
                    log.exception("beat failed")
                if self.startle.is_set() and time.time() - self._startled_at > self.genes["startle_seconds"]:
                    self.startle.clear()
                # warm and cool cells answer to change: the machine heating up or cooling off
                body = self.life.body
                rise, fall = body.warm - self._warm_felt, body.cool - self._cool_felt
                if rise > 0 or fall > 0:
                    self.feel(warming=max(0.0, rise), cooling=max(0.0, fall))
                self._warm_felt, self._cool_felt = body.warm, body.cool
            n += 1
            if n % 10 == 0:
                self._save_state()
            time.sleep(self.life.body.beat_interval if self.realtime else 0.01)

    def _play(self) -> None:
        """Awake and free. At meal times Ember feeds: it asks its own question about
        what it is least sure of (see ``feeding.py``). In between, a newborn brain
        goes over its age's lessons, simple language and today's short-term traces,
        a few steps at a time. It never spends the learning budget all the way:
        when capacity runs out it rests."""
        n = 0
        while self._running.is_set():
            time.sleep(4.0 if self.realtime else 0.05)
            life = self.life
            g = self.genes
            if self.awaiting_setup or self.paused:  # no language chosen yet (nothing to hear), or paused
                continue
            if (not life.doing.free or life.body.asleep or self.calling.is_set() or self._pending
                    or self.startle.is_set()
                    or life.body.capacity < g["rest_below"] or not self.mind.available):
                continue
            age = max(1.0, life.age_years)
            rng = random.Random()
            if life.body.wants_rest(rng):          # too warm: it rests instead
                continue
            if (self.tutor is not None and can_answer(self.tutor)
                    and feeding.wants_food(life.body.hunger, g["appetite"], rng)):
                self.feed(age=age)
                continue
            if not getattr(self.mind, "full_train", False):
                continue
            if rng.random() < self.wants_to_explore():
                self.explore(age, rng)
                continue
            traces_today = life.hippocampus.traces()
            today = [(t["prompt"], t["answer"]) for t in traces_today]
            # the more it heard today, the more it goes over it; a curious mind leans to lessons
            p_today = len(today) / (len(today) + g["practice_today"])
            p_lesson = life.dna.temperament.get("curiosity", 0.5)

            def sample():
                if today and rng.random() < p_today:
                    t = rng.choice(traces_today)     # going over what it heard today
                    life.hippocampus.use([t["id"]])
                    return t["prompt"], t["answer"]
                if rng.random() < p_lesson:
                    q, a = self.knowledge.sample(age)
                    # sometimes it overhears the whole exchange: that is how it learns to ask
                    return feeding.overheard(q, a) if rng.random() < g["overhear"] else (q, a)
                return self.corpus.sample()

            topic = self.knowledge.sample(age)[0]
            with life.doing.doing(PRACTISING, topic[:80]) as ok:
                if not ok:
                    continue
                n += 1
                try:
                    loss = self.mind.fit(sample, steps=4, lr=self._lr(g["practice_lr"]),
                                         save=(n % 50 == 0), stop=self.calling)
                    if n % 50 == 0:
                        life._emit("practised", rounds=50, loss=round(loss, 4) if loss else None)
                except Exception:
                    log.exception("idle learning failed")

    def wants_to_explore(self) -> float:
        """Fed, calm and under-stimulated, it wanders (the opposite of escape). No
        threshold: the chance is calm ** (1 / boldness), and calm is read from the
        body and the dials; a slow drift seen by the eye draws it on."""
        body, c = self.life.body, self.chem
        calm = (1.0 - body.hunger) * (1.0 - c.unease) * (1.0 - c.octopamine) * (1.0 - body.warm)
        calm = min(1.0, calm * (1.0 + self.eye.last.get("drift", 0.0)))
        return calm ** (1.0 / self.genes["boldness"])

    def explore(self, age: float, rng: random.Random) -> str | None:
        """One step to the edge of what it knows: of a few things a little ahead of its
        age, the one whose surprise is closest to ``usual * (1 + explore_step)``, pushed
        away from avoided places. Then it goes over it a little."""
        g, mind = self.genes, self.mind
        ahead = age + g["explore_step"]                 # a little ahead of its age
        cands = [self.knowledge.sample(ahead) for _ in range(8)]
        base = self._taste_base
        scored = []
        for q, a in cands:
            l = mind.loss(q, a)
            if l is None:
                continue
            base = base or l
            target = base * (1.0 + g["explore_step"])
            scored.append((abs(l - target) / target + self._repel(q, a), q, a, l))
        if not scored:
            return None
        _, q, a, l = min(scored)
        with self.life.doing.doing(EXPLORING, q[:80]) as ok:
            if not ok:
                return None
            try:
                mind.fit(lambda: (q, a), steps=2, lr=self._lr(g["practice_lr"]), save=False,
                         stop=Either(self.calling, self.startle))
                self.life._emit("explored", question=q, surprise=round(l, 3))
            except Exception:
                log.exception("exploring failed")
        return q

    def _lr(self, scale: float = 1.0) -> float:
        """Plasticity right now: the gene, sharper after a good question (dopamine)
        and when the machine is cool, duller when tired or too warm."""
        g, body = self.genes, self.life.body
        thermal = math.exp(g["cool_keen"] * body.cool - g["heat_dull"] * body.warm)
        return (self.cfg.learn_lr * scale * g["cortex_plasticity"] * (1.0 + self.chem.dopamine)
                * max(body.capacity, g["rest_below"]) * thermal)

    def feed(self, age: float | None = None) -> "feeding.Meal | None":
        """One meal: Ember asks its own question and learns from the parent's answer.
        The concept it asks about is the one its weights are least sure of."""
        life = self.life
        age = max(1.0, life.age_years) if age is None else age
        rng = random.Random()
        today = [(t["prompt"], t["answer"]) for t in life.hippocampus.traces() if t["prompt"]][:6]
        candidates = today + [self.knowledge.sample(age) for _ in range(12 - len(today))]
        m = None
        with life.doing.doing(FEEDING) as ok:
            if not ok:
                return None
            try:
                def asked(q: str) -> None:
                    self.last_question, self.last_question_answer = q, ""
                    life.doing.note(q)

                # a hungrier Ember eats more: more training steps on the answer
                steps = max(1, round(self.cfg.learn_epochs * (1.0 + life.body.hunger)))
                m = feeding.feed(self.mind, self.tutor, candidates, age, rng, lr=self._lr(),
                                 train_steps=steps, on_question=asked, stop=Either(self.calling, self.startle),
                                 repel=self._repel,
                                 margin=self.genes["reward_margin"])
            except Exception:
                log.exception("feeding failed")
        if m is not None:
            self.last_question, self.last_question_answer = m.question, m.answer or ""
            if m.answer:
                self.meals.appendleft({"id": time.time(), "question": m.question, "answer": m.answer,
                                       "before": round(m.before, 3),
                                       "after": None if m.after is None else round(m.after, 3),
                                       "rewarded": m.rewarded})
                # already pressed into the weights; the trace is slept on tonight
                ids = life.hippocampus.add([Lesson("teaching", m.question, m.answer, 0.6)])
                life.hippocampus.mark_trained(ids)
                self.taste(ids)
            gain = 0.0
            if m.after is not None and m.before > 0:
                gain = max(0.0, (m.before - m.after) / m.before)    # how much less unsure it got
            if m.answer:
                life.body.eat(self.genes["satiety"])
            self.feel(learning=gain)
            life._emit("fed", question=m.question, answer=m.answer, before=round(m.before, 3),
                       after=None if m.after is None else round(m.after, 3), rewarded=m.rewarded,
                       dopamine=round(self.chem.dopamine, 3), hunger=round(life.body.hunger, 3))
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
        """'How old are you?' changes every year: tonight it hears its age again."""
        pairs = age_lessons(int(self.life.age_years), self.language)
        self.life.hippocampus.add([Lesson("fact", q, a, 1.0, k) for k, q, a in pairs])

    # --- setup -------------------------------------------------------------------
    def setup(self, language: str, name: str | None = None, gender: str | None = None) -> dict:
        """Who Ember is, chosen by the user: the language it grows up in, its name and
        its gender. From now on it hears simple language and lessons in that language only.
        Nothing it has learned is erased; an Ember that was waiting for this starts its
        life now. Its name and gender are taught at once, the way a told fact is."""
        if language not in LANGUAGES:
            raise ValueError("unknown language")
        if gender not in GENDERS:
            gender = None
        name = " ".join((name or "").split())[:40] or self.name
        with self.lock:
            life = self.life
            if self.awaiting_setup:
                now = time.time()                 # it was waiting to be named: its life starts now
                life.dna.born_at = life.clock.born_at = now
                life.dna.save(self.cfg.home / f"dna_{life.dna.fingerprint}.json")
                me = life.lineage.data["individuals"].get(life.dna.fingerprint)
                if me is not None:
                    me["born_at"] = now
                    life.lineage._save()
                life.last_birthday = 0
                self.last_contact = now
            self.language, self.name, self.gender = language, name, gender
            self.corpus.lang = self.knowledge.lang = language
            if self.tutor is not None:
                self.tutor.language = language
            self.is_set_up, self.awaiting_setup = True, False
            ids = life.hippocampus.add([Lesson("fact", q, a, 1.0, k)
                                        for k, q, a in identity_lessons(language, name, gender)])
            self._refresh_age_lessons()
            self._save_state()
        if ids and self.mind.available:
            if self.realtime:
                threading.Thread(target=self.learn_now, args=(ids,), daemon=True).start()
            else:
                self.learn_now(ids)
        return {"ok": True, "name": self.name, "language": self.language, "gender": self.gender}

    # --- sleep hooks -----------------------------------------------------------
    def _consolidate(self) -> bool:
        """Called every beat while consolidating. True when finished."""
        t = self._train_thread
        if t is not None and t.is_alive():
            return False
        if self._dreamt_night == self.life.nights:
            return True
        if self.calling.is_set():
            return False                       # someone is talking to it; it is waking up
        self._dreamt_night = self.life.nights
        self._refresh_age_lessons()
        new = self.life.hippocampus.traces(waiting_only=True)
        # a bitter thing heard once may be held back a night (a repeated one is believed)
        rng = random.Random()
        held = [t for t in new if t["bitter"] > t["sweet"] and t["heard"] < 2 and not t["held"]
                and rng.random() < t["bitter"] ** self.genes["bitter_doubt"]]
        if held:
            self.life.hippocampus.hold([t["id"] for t in held])
            self.life._emit("held", prompts=[t["prompt"] for t in held])
        keep = {t["id"] for t in held}
        new = sorted((t for t in new if t["id"] not in keep), key=lambda t: t["bitter"] - t["sweet"])
        if not new or not self.mind.available:
            return True
        self._train_thread = threading.Thread(target=self._dream, args=(new,), daemon=True, name="ember-dream")
        self._train_thread.start()
        return False

    def brain(self) -> "growth.Brain | None":
        """The record of its brain's shape, for a brain that can grow (the newborn)."""
        if self._brain is None and growth.supports(self.mind):
            self._brain = growth.Brain(self.mind, self.genes)
            self._brain.load()
            self._brain.attach()
        return self._brain

    def _dream(self, traces: list[dict]) -> None:
        """The night: measure how crowded the brain is and grow it if it must, then
        train the day's traces in, mixed with replay the weights make up themselves,
        so old knowledge is not washed out."""
        replay = self._replay(min(24, max(1, round(self.genes["replay_ratio"] * len(traces)))))
        self.senses.sleep()                    # the sense wiring drifts back toward the innate
        if self.calling.is_set():
            self._dreamt_night = -1            # woken before it could dream: next night
            return
        brain = self.brain()
        if brain is not None and self._grown_night != self.life.nights:
            self._grown_night = self.life.nights       # measured and grown once a night, even if woken
            try:
                ev = brain.night([(t["prompt"], t["answer"]) for t in traces],
                                 [(r["prompt"], r["answer"]) for r in replay], stop=self.calling,
                                 usual=self._taste_base or self._surprise_base)
                self.life._emit("brain", **{k: v for k, v in ev.items() if k != "at"})
            except Exception:
                log.exception("growth failed")
        # grooming order: the most used and best tasting first, the rarely touched last,
        # one at a time; woken early, what is left untended waits for the next sleep
        order = self.groom_order(traces)
        share = [[] for _ in order]
        for i, r in enumerate(replay):
            share[i % max(1, len(order))].append(r)
        tended = 0
        for t, rp in zip(order, share):
            if not self._train([t] + rp, self.cfg.learn_epochs, stop=self.calling, consolidate=True):
                break
            tended += 1
        self.life._emit("groomed", tended=tended, total=len(order),
                        order=[t["prompt"][:40] for t in order][:12])
        if tended < len(order):
            self._dreamt_night = -1
            return
        for m in self.avoidance.to_settle():            # repeated again and again: into the weights
            if self.calling.is_set():
                break
            try:
                if hasattr(self.mind, "avoid") and self.mind.avoid(format_prompt(m.text)) is not None:
                    m.lasting = True
                    self.life._emit("avoided", about=m.text, count=m.count)
            except Exception:
                log.exception("lasting avoidance failed")
        if brain is not None:
            try:
                brain.landed = brain.landed_for(traces)      # where each new thing landed (RAM only)
            except Exception:
                log.exception("could not trace where lessons landed")

    def groom_order(self, traces: list[dict]) -> list[dict]:
        """Priority from today's actual use and taste, weighted by genes."""
        g = self.genes

        def priority(t: dict) -> float:
            use = t.get("trained", 0) + t.get("heard", 1) + t.get("used", 0)
            return g["groom_use"] * math.log1p(use) + g["groom_taste"] * (t.get("sweet", 0.0) - t.get("bitter", 0.0))
        return sorted(traces, key=priority, reverse=True)

    def _replay(self, n: int) -> list[dict]:
        """Generative replay (pseudo-rehearsal): Ember asks itself questions (its age's
        lessons, and questions its own weights come up with; none written by hand.
        What it heard today is already in the traces, so it is not replayed) and answers them with its own weights. The answers it is surest of are trained
        in with the new traces, so the night keeps what the cortex already knows.
        Nothing is read from an archive: there is none."""
        gen, score = getattr(self.mind, "continue_text", None), getattr(self.mind, "loss", None)
        if gen is None or n <= 0:
            return []
        age = max(1.0, self.life.age_years)
        questions = [self.knowledge.sample(age)[0] for _ in range(n // 2)]
        for _ in range(n):
            q = feeding.clean_question("", gen("User:", max_new_tokens=16))
            if len(q) > 3 and q.endswith("?"):
                questions.append(q)
        scored = []
        for q in dict.fromkeys(questions):
            if self.calling.is_set():
                break
            try:
                a = " ".join(gen(format_prompt(q), max_new_tokens=32).split())
                if len(a) < 2:
                    continue
                loss = score(q, a) if score else None
            except Exception:
                log.exception("replay failed")
                continue
            scored.append((loss if loss is not None else 0.0, q, a))
        scored.sort(key=lambda x: x[0])        # the answers it is surest of first
        keep = scored[:max(1, len(scored) // 2)][:n]
        return [{"id": None, "kind": "replay", "prompt": q, "answer": a} for _, q, a in keep]

    def _prune(self) -> int:
        """The traces that are in the weights now are let go from RAM."""
        return self.life.hippocampus.let_go()

    def _train(self, lessons: list[dict], epochs: int, stop: threading.Event | None = None,
               consolidate: bool = False) -> bool:
        """Train lessons into the weights. False if a message cut it short (after a whole step)."""
        self.learn_progress, self.learn_loss = 0.0, None

        def progress(frac: float, loss: float) -> None:
            self.learn_progress, self.learn_loss = frac, loss

        pairs = [(l["prompt"], l["answer"]) for l in lessons]
        ids = [l["id"] for l in lessons if l.get("id") is not None]
        if stop is not None:
            stop = Either(stop, self.startle)          # a message, or a flinch
        try:
            if stop is not None and "stop" in inspect.signature(self.mind.learn).parameters:
                self.learn_loss = self.mind.learn(pairs, epochs=epochs, lr=self.cfg.learn_lr,
                                                  progress=progress, stop=stop)
            else:
                self.learn_loss = self.mind.learn(pairs, epochs=epochs, lr=self.cfg.learn_lr, progress=progress)
            if stop is not None and stop.is_set():
                self.life._emit("paused", lessons=len(lessons))
                return False
            if consolidate:
                self.life.hippocampus.mark_consolidated(ids)
            else:
                self.life.hippocampus.mark_trained(ids)
            self.life._emit("learned", lessons=len(lessons), loss=self.learn_loss,
                            replay=sum(1 for l in lessons if l.get("kind") == "replay"))
        except Exception:
            log.exception("learning failed")
        finally:
            self.learn_progress = 1.0
        return True

    def learn_now(self, trace_ids: list[int]) -> bool:
        """Press these traces into the weights now, if Ember is free. A message (or
        being busy) leaves them pending; they are finished once it is free again."""
        lessons = self.life.hippocampus.traces(ids=trace_ids)
        if not lessons:
            return True
        with self.life.doing.doing(LEARNING) as ok:
            bitter = max((l.get("bitter", 0.0) for l in lessons), default=0.0)
            epochs = max(1, round(self.cfg.learn_epochs * self.genes["imprint"]
                                  * (1.0 - self.genes["bitter_caution"] * bitter)))
            if ok and not self.calling.is_set() and not self.startle.is_set() and \
                    self._train(lessons, epochs, stop=self.calling):
                return True
        self._pending = sorted(set(self._pending) | set(trace_ids))
        return False

    # --- reading what the user wrote --------------------------------------------
    def _teacher(self) -> None:
        while self._running.is_set():
            try:
                text = self._inbox.get(timeout=0.5)
            except queue.Empty:
                life = self.life
                if (self._pending and not self.calling.is_set() and not self.startle.is_set() and life.doing.free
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
        """Have the parent read one message, keep its lessons as short-term traces and
        press the facts into the weights at once (if Ember is free)."""
        u = understand(text, self.tutor)
        with self.lock:
            ids = self.life.hippocampus.add(u.lessons) if u.lessons else []
            facts = [i for i, l in zip(ids, u.lessons) if l.kind == "fact"]
            if u.name:
                self.name = u.name
            self._save_state()
        if u.tone is not None:
            self.feel(about=text if u.tone < 0 else None, harsh=max(0.0, -u.tone), kind=max(0.0, u.tone))
            self.life._emit("understood", question=u.is_question, facts=len(u.facts),
                            lessons=len(ids), name=u.name)
        if ids and self.mind.available:
            self.taste(ids)            # tasted before it is eaten
        if facts and self.mind.available:
            self.learn_now(facts)      # if it is busy or someone is talking: pending, done later

    # --- talking ---------------------------------------------------------------
    @property
    def learning(self) -> bool:
        return self.life.doing.state in (LEARNING, CONSOLIDATING)

    @property
    def status(self) -> str:
        return self.life.doing.state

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
        """Still finishing a training step, a meal, a round of practice or a dream."""
        return (not self.life.doing.free and not self.life.doing.asleep) or (
            self._train_thread is not None and self._train_thread.is_alive())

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
        # a touch: how much it rouses Ember is up to its senses and its body right now
        # "words" is relative to how much it usually hears: the sense organ adapts too
        usual = self._usual_len or float(len(text))
        self.feel(touch=1.0, words=len(text) / (len(text) + usual))
        try:                                   # the compound eye: how the meaning moved
            seen = self.eye.see(self.mind.vector(text) if hasattr(self.mind, "vector") else None)
            if seen["looming"] or seen["drift"]:
                self.feel(about=text, looming=seen["looming"], drift=seen["drift"])
        except Exception:
            log.exception("vision failed")
        a = self.genes["surprise_adapt"]
        self._usual_len = (1.0 - a) * usual + a * len(text)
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
            if self._occupied() or self._talk.locked() or self.life.doing.asleep:
                yield {"waiting": STATUS_TR["listening"]}
            with self._talk:
                life = self.life
                # the activity it is in finishes its step and ends; a dream stops too
                while self._occupied():
                    time.sleep(0.05)
                while True:
                    with self.lock:
                        life.rouse()                   # asleep: woken up (traces wait for the next night)
                        if life.doing.enter(THINKING):
                            break
                    time.sleep(0.05)
                with self.lock:
                    stop = self._stop = threading.Event()
                    g = self.genes
                    life.body.add_pressure(g["effort_message"])   # every prompt costs a little adenosine
                    self.last_contact = time.time()
                    self._save_state()
                    temperature = (g["temp_base"] + g["temp_stress"] * life.body.stress
                                   + g["temp_arousal"] * self.chem.octopamine + g["temp_unease"] * self.chem.unease)
                    life._emit("heard", chars=len(text))
                hang_up()
                self._feel_surprise(text)
                self.last_answer, self.last_thought = "", ""
                self.last_prompt_at = time.time()
                full = ""
                model = getattr(self.mind, "model", None)
                self.watch.on = model is not None and self.watch.attach(model)
                brain = self.brain()
                if brain is not None:
                    brain.capture(True)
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
                    if self._brain is not None:
                        self._brain.capture(False)
                    self.life.doing.leave(THINKING)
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
        if base is not None and base > 0:
            self.feel(about=text, novelty=max(0.0, (s - base) / base))
        a = self.genes["surprise_adapt"]
        self._surprise_base = s if base is None else (1.0 - a) * base + a * s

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
        """The words its weights expect most, placed by its own vectors (cached a few
        seconds). The words come from the model itself, not from any list of lessons."""
        if self._concepts and time.time() - self._concepts[0] < 10:
            return self._concepts[1]
        heard = [format_prompt(t["prompt"]) for t in self.life.hippocampus.traces() if t.get("prompt")]
        words = mindview.expected_words(self.mind, openings=mindview.OPENINGS + tuple(heard[:8]))
        m = mindview.concept_map(self.mind, words)
        if m.get("nodes"):
            self._concepts = (time.time(), m)
        elif m.get("busy") and self._concepts:
            return self._concepts[1]                 # busy learning: the map as it last was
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
            m = mood(stress=min(1.0, s["stress"] + chem["unease"]), sleep_pressure=s["sleep_pressure"],
                     lonely=loneliness(days_since, self.genes),
                     joy=chem["dopamine"], asleep=s["asleep"],
                     curiosity=self.life.dna.temperament.get("curiosity", 0.5), genes=self.genes,
                     capacity=s["capacity"])
            status = s["activity"]
            if self.listening and status != THINKING:
                status = "listening"
            elif self.startled and status != THINKING:
                status = "startled"                      # flinched: learning stopped
            elif self.orienting and status == AWAKE:
                status = "orienting"                     # someone is typing: it smells what is coming
            elif status == CONSOLIDATING and not s["asleep"]:
                status = "digesting"                     # morning came first: still putting it away
            elif status == AWAKE and self.reading:
                status = "understanding"                 # its parent is reading what you wrote
            age = s["age_years"]
            years = int(age)
            pending = self.life.hippocampus.waiting
            return {
                **s,
                "name": self.name,
                "age": {"years": years, "days": int((age - years) * 365), "total_days": int(s["days_lived"])},
                "is_night": not (0.25 <= s["day_phase"] < 0.75),
                "mood": m,
                "status": status,
                "status_label": STATUS_TR.get(status, status),
                "learn_progress": round(self.learn_progress, 3) if self.learning else None,
                "learn_loss": self.learn_loss,
                "lessons_pending": pending,
                "last_answer": self.last_answer,
                "last_thought": self.last_thought,
                "last_question": self.last_question,
                "last_question_answer": self.last_question_answer,
                "last_prompt": self.last_prompt,
                "setup": {"done": self.is_set_up, "awaiting": self.awaiting_setup,
                          "language": self.language, "gender": self.gender},
                "listening": self.listening,
                "chemicals": [{"key": k, "label": CHEM_TR[k], "level": v} for k, v in chem.items()],
                "surprise": None if self.last_surprise is None else round(self.last_surprise, 3),
                "senses": self.senses.snapshot(),
                "antenna": {k: v for k, v in self.antenna.last.items() if k != "at"},
                "avoid": self.avoidance.snapshot(),
                "eye": self.eye.last,
                "explore": round(self.wants_to_explore(), 3),
                "thermal": {"celsius": None if self.life.body.celsius is None else round(self.life.body.celsius, 1),
                            "preferred": round(self.genes["pref_celsius"], 1),
                            "tolerance": round(self.genes["temp_tolerance"], 1),
                            "warm": round(self.life.body.warm, 3), "cool": round(self.life.body.cool, 3)},
                "brain_version": (self._brain.record or {}).get("version") if self._brain else None,
                "genome_hues": [round(x, 4) for x in self.life.dna.genome[:3]],
                "temperament": self.life.dna.temperament,
                "mind": {"available": self.mind.available, "error": getattr(self.mind, "error", None)},
                "tutor": None if self.tutor is None else {
                    "loading": getattr(self.tutor, "loading", False),
                    "error": getattr(self.tutor, "error", None),
                    "parents": describe(self.tutor)},
                "meals": list(self.meals),
                "cost": self._cost(),
                "reading": self.reading,
                "seconds_per_day": self.cfg.seconds_per_day,
            }

    def _cost(self) -> dict:
        u = self.usage.summary(1)
        return {"today": u["today"]["usd"], "total": u["total"]["usd"], "calls": u["total"]["calls"]}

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

    @app.post("/api/typing")
    def typing(body: TypingIn):
        """While someone types: the draft is only smelled, never kept; the gaps
        between keys (seconds) are heard. No keys are sent."""
        return rt.typing(body.draft[:2000], body.gaps)

    @app.post("/api/setup")
    def setup(body: SetupIn):
        """Choose the language Ember grows up in, its name and its gender."""
        try:
            return rt.setup(body.language, body.name, body.gender)
        except ValueError as e:
            raise HTTPException(400, str(e))

    @app.post("/api/prompt")
    def prompt(body: PromptIn):
        try:
            gen = rt.prompt(body.text)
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

    @app.get("/api/mind/neurons")
    def neurons():
        b = rt.brain()
        return b.snapshot() if b is not None else {"available": False}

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

    admin.mount(app, rt)
    return app


def serve(cfg: Config | None = None) -> None:
    import uvicorn

    cfg = cfg or Config()
    journal.setup()
    uvicorn.run(create_app(cfg), host=cfg.host, port=cfg.port, log_level="warning", access_log=False)
