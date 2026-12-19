"""The real learning path on a tiny offline model: name it, and the weights know the name."""
import threading

import pytest

pytest.importorskip("transformers")
pytest.importorskip("peft")
pytest.importorskip("tokenizers")

from ember.mind import Mind  # noqa: E402
from ember.tutor import to_understanding  # noqa: E402

from tiny_lm import build_tiny_lm  # noqa: E402


def ask(mind, q):
    return "".join(mind.generate(q, threading.Event(), temperature=0, max_new_tokens=20))


def test_name_is_trained_into_weights_and_survives_restart(tmp_path):
    base = build_tiny_lm(tmp_path / "base")
    mind = Mind(str(base), tmp_path / "brain")
    assert mind.available
    assert "Nova" not in ask(mind, "Adın ne?")
    # what the tutor makes of the message (its JSON), checked against the message
    msg = "Senin adın artık Nova. Babanın adı Hamza."
    u = to_understanding({"question": False, "ember_name": "Nova", "facts": [
        {"key": "ember.name", "questions": ["Adın ne?", "What is your name?"], "answer": "Benim adım Nova."},
        {"key": "ember.father.name", "questions": ["Babanın adı ne?"], "answer": "Babamın adı Hamza."}]}, msg)
    pairs = [(l.prompt, l.answer) for l in u.facts]
    mind.learn(pairs, epochs=40, lr=3e-3)
    assert ask(mind, "Adın ne?").startswith("Benim adım Nova")
    assert ask(mind, "Babanın adı ne?").startswith("Babamın adı Hamza")
    reborn = Mind(str(base), tmp_path / "brain")          # restart: loads the grown weights
    assert reborn.source.endswith("brain")
    assert "Nova" in ask(reborn, "What is your name?")


def test_generation_can_be_interrupted(tmp_path):
    mind = Mind(str(build_tiny_lm(tmp_path / "base")), tmp_path / "brain")
    stop = threading.Event()
    pieces = []
    for p in mind.generate("Merhaba", stop, temperature=1.0, max_new_tokens=200):
        pieces.append(p)
        stop.set()
    assert len(pieces) <= 2


def test_newborn_brain_learns_who_it_is(tmp_path):
    import random
    from ember.corpus import Corpus
    mind = Mind("newborn", tmp_path / "brain", seed=3)
    assert mind.available and mind.full_train
    assert not ask(mind, "Babanın adı ne?").startswith("Babamın adı Hamza")    # born knowing nothing
    pairs = [("Adın ne?", "Benim adım Brok."), ("Sen kimsin?", "Benim adım Brok."),
             ("Babanın adı ne?", "Babamın adı Hamza."), ("Baban kim?", "Babamın adı Hamza."),
             ("Nerede doğdun?", "Doğum yerim İzmir.")]
    corpus, rng = Corpus(1), random.Random(0)
    mind.fit(lambda: rng.choice(pairs) if rng.random() < 0.5 else corpus.sample(), steps=0, seconds=25, lr=2e-3)
    assert ask(mind, "Adın ne?").startswith("Benim adım Brok")
    assert ask(mind, "Babanın adı ne?").startswith("Babamın adı Hamza")


def test_feeding_asks_its_own_question_and_measures_the_reward(tmp_path):
    import random
    from ember import feeding
    from ember.corpus import Corpus
    from ember.knowledge import Knowledge

    class Parent:
        available = True
        asked = []

        def answer(self, question, age):
            self.asked.append(question)
            return "Gökyüzü mavidir."

    mind = Mind("newborn", tmp_path / "brain", seed=5)
    k, corpus, rng = Knowledge(2), Corpus(2), random.Random(1)
    mind.fit(lambda: feeding.overheard(*k.sample(6)) if rng.random() < 0.5 else corpus.sample(),
             steps=0, seconds=6, lr=2e-3, save=False)
    parent = Parent()
    concept = ("Gökyüzü ne renk?", "Gökyüzü mavidir.")
    meal = feeding.feed(mind, parent, [concept, ("Merhaba!", "Merhaba!")], 6, rng)
    assert meal is not None and meal.question and parent.asked == [meal.question]
    assert meal.concept == concept                        # the one it was least sure of
    assert meal.after is not None and meal.after < meal.before   # the answer made it surer
    assert meal.rewarded


def test_hunger_is_a_drive_not_a_clock():
    import random
    from ember.body import Body
    from ember.feeding import wants_food
    b = Body()
    for _ in range(40):
        b.tick(1, 0.5, {}, dt_days=0.01)
    assert b.hunger > 0.5                                        # hungry after part of a day
    rng = random.Random(0)
    assert sum(wants_food(b.hunger, 3.0, rng) for _ in range(200)) > sum(
        wants_food(0.1, 3.0, rng) for _ in range(200))            # the hungrier, the likelier it eats
    b.eat(0.7)
    assert b.hunger < 0.3


def test_the_mind_view_reads_the_live_model(tmp_path):
    import threading
    from ember import mindview

    mind = Mind("newborn", tmp_path / "brain", seed=7)
    words = mindview.known_words(["Elma bir meyve, kırmızıdır. Armut yeşildir. Kedi miyav der. Köpek havlar."] * 3)
    assert "elma" in words and "der" in words          # no stop-word list either
    m = mindview.concept_map(mind, words)
    assert m["available"] and len(m["nodes"]) == len(words) and m["links"]
    n = m["nodes"][0]
    assert -1 <= n["x"] <= 1 and 0 <= n["rel"] <= 1 and len(n["near"]) == 5
    assert n["word"] not in {x["word"] for x in n["near"]}

    watch = mindview.LayerWatch()
    assert watch.attach(mind.model)
    watch.on = True
    "".join(mind.generate("Merhaba", threading.Event(), 0.7, 5))
    watch.on = False
    snap = watch.snapshot()
    assert snap["step"] > 0 and len(snap["layers"]) >= 2
    assert max(max(r) for r in snap["layers"]) == 1.0


def test_the_brain_grows_without_forgetting(tmp_path):
    """Growth adds neurons (and then a layer) that are born silent: nothing it
    says changes until it learns. The new shape survives a restart."""
    from ember.genes import midpoint
    from ember.growth import Brain

    mind = Mind("newborn", tmp_path / "brain", seed=3)
    assert mind.available
    g = dict(midpoint(), growth_threshold=0.0, width_limit=1.2, depth_limit=1.0, prune_share=0.0)
    brain = Brain(mind, g)
    brain.attach()
    pair = ("Gökyüzü ne renk?", "Gökyüzü mavidir.")
    before = mind.loss(*pair)
    width = mind.model.config.intermediate_size
    ev = brain.night([pair], [("Merhaba!", "Merhaba!")])
    assert ev["grew"]["how"] == "wider" and brain.record["version"] == 2
    assert mind.model.config.intermediate_size > width
    assert abs(mind.loss(*pair) - before) < 1e-4            # born silent
    ev = brain.night([pair], [("Merhaba!", "Merhaba!")])       # wide enough now: a new layer
    assert ev["grew"]["how"] == "deeper" and len(brain.record["layers"]) == 5
    assert abs(mind.loss(*pair) - before) < 1e-4
    brain.modulation = 1.5                                     # octopamine turns up the grown part
    assert mind.loss(*pair) is not None
    brain.modulation = 1.0
    mind.fit(lambda: pair, steps=3, lr=1e-3, save=True)        # the bigger brain still trains
    brain.capture(True)
    list(mind.generate("Merhaba", threading.Event(), 0.7, 4))
    brain.capture(False)
    snap = brain.snapshot()
    assert snap["version"] == 3 and snap["layers"][-1]["born_in"] == 3
    assert any(f > 0 for f in snap["layers"][0]["fire"])
    again = Mind("newborn", tmp_path / "brain", seed=3)       # a restart loads the grown brain
    assert again.available and len(again.model.model.layers) == 5
    kept = Brain(again, g).load()                             # and remembers what it was born with
    assert kept["version"] == 3 and kept["birth_width"] == width and kept["layers"][-1]["born_in"] == 3


def test_vector_and_lasting_avoidance_on_a_real_newborn(tmp_path):
    """The concept vector comes from its own embeddings; avoidance makes a question
    less likely to come out of the weights."""
    mind = Mind("newborn", tmp_path / "brain", seed=4)
    assert mind.available
    v = mind.vector("Ateş yakar mı?")
    assert v and len(v) == mind.model.config.hidden_size
    text = "User: Ateş yakar mı?"
    before = mind.surprise("", text)
    mind.avoid(text, steps=4, lr=1e-2)
    assert mind.surprise("", text) > before


def test_a_busy_mind_is_not_a_missing_one(tmp_path):
    """While it learns the weights are locked: the map says busy, not that there is no model."""
    from ember import mindview
    mind = Mind("newborn", tmp_path / "brain", seed=6)
    held, done = threading.Event(), threading.Event()

    def learning():                       # another thread, as in life: the lock is re-entrant
        with mind.lock:
            held.set()
            done.wait(10)
    t = threading.Thread(target=learning)
    t.start()
    held.wait(10)
    words = mindview.expected_words(mind, timeout=0.01)
    done.set()
    t.join()
    m = mindview.concept_map(mind, words)
    assert words == [] and m["available"] and m["busy"]
