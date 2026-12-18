# Ember

**An open-source digital life of small local models.**

[English](README.md) · [Türkçe](docs/i18n/README.tr.md) · [Deutsch](docs/i18n/README.de.md) · [中文](docs/i18n/README.zh.md) · [Русский](docs/i18n/README.ru.md) · [Español](docs/i18n/README.es.md) · [Français](docs/i18n/README.fr.md) · [日本語](docs/i18n/README.ja.md) · [العربية](docs/i18n/README.ar.md) · [Português](docs/i18n/README.pt.md) · [हिन्दी](docs/i18n/README.hi.md) · [한국어](docs/i18n/README.ko.md)

![Five Ember individuals: each DNA draws a different nebula face. The last one is a newborn, still blurry.](docs/faces.png)

Ember is an experiment: what if a small language model did not just get trained once, but *lived*? It is born with a unique DNA, grows up year by year, sleeps, remembers what mattered, forgets what didn't, learns a little more every day, and leaves an instinct to the next generation when it dies.

Everything runs locally, inside Docker, on modest hardware (a 4 GB GPU, an Intel CPU or an Apple M-series laptop). Nothing touches the host.

> Status: **v0.3.** Ember lives in a 3D space interface: you can talk to it, name it, interrupt it, and watch it think, learn, sleep and prune. Its language brain is born from zero, a small parent model reads what you write and turns it into lessons, and a birth shortcut grows a new Ember with the identity you give it to an age you pick. What you write is trained into its weights, never kept as notes.

## The idea in one minute

| Concept | How Ember does it |
|---|---|
| **A newborn brain** | A tiny language model (about 4M parameters) with random weights and its own tokenizer: it knows nothing at birth and learns everything from its lessons and a simple Turkish/English corpus. A pretrained model such as [SmolLM2-135M](https://huggingface.co/HuggingFaceTB/SmolLM2-135M) can be used instead with one env var. |
| **A parent** | A small instruct model (default [Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct), which handles Turkish far better than SmolLM2) reads every message, understands any fact in it (its name, its father's name, where it was born...) and turns it into lessons. There are no hand-written rules or keyword lists. |
| **Age** | Follows the wall clock, so every machine ages the same no matter how fast its CPU is (default: 1 day = 60 s). Time runs slowly until 33, then faster and faster, the way it feels for people. Each age has a curriculum stage, and nothing ever holds an age back. |
| **Curriculum** | Age-appropriate lessons that grow with age: counting, then addition, times tables, fractions and percentages, equations; everyday life, basic biology, science, geography and history, in Turkish and English. Lessons that are still pending are only training material; failing one never repeats a year. |
| **Thinking** | Lessons carry a short line of reasoning (`Düşünce: ... Cevap: ...`), so Ember learns to write a thought before it answers. The interface shows the thought first, then the answer. |
| **Heartbeat** | The clock signal of the loop. Faster under stress, slower asleep. |
| **Sleep pressure** | Process S of the two-process sleep model: an "adenosine" counter that rises with effort (practising, being taught, thinking, a strained host) and drains in sleep. The headroom left is the day's learning budget. |
| **Inner clock** | Process C: a circadian wave that turns once per Ember day and moves the sleep and wake thresholds. |
| **Sleep** | When S crosses the upper threshold it sleeps: consolidate, prune, rest. It wakes when S drains below the lower one. During the inner clock's day (about 10:30 to 21:30) it stays awake unless it is exhausted, so it sleeps at night, like a person: after a hard day it goes to bed earlier, after an easy one later, and some mornings it wakes earlier than others. |
| **Mood** | Stress, sadness, joy and loneliness from its body, from being talked to, and from time speeding up as it ages. |
| **Memory** | What it is taught is written instantly to an external store while awake, then trained into the weights; the text is pruned a few nights later. |
| **Dreams** | During sleep the day's lessons are trained into the language model together with a rehearsal of older ones; what isn't worth keeping is pruned. |
| **Library** | Knowledge lives outside the brain (RAG). When it doesn't know, it reads open sources like a book. |
| **DNA** | A seed harvested at birth from CPU timing jitter and the birth timestamp. It sets temperament and appearance. |
| **Two modes** | `dev` records the seed so a life can be replayed. `life` discards it, so every individual is unrepeatable. |
| **Inheritance** (planned) | A dead individual passes on what its weights learned as an *instinct*, never its memories. |
| **Marriage** (planned) | Two individuals (even on two machines, P2P) merge their weights, with seed-based mutation. The DNA crossover already works. |
| **Lineage** | A family-tree file: birth time, parents, generation. |
| **Infant senses** | Young individuals see blurry, pale images. Vision sharpens with age (you can see it on the face). |
| **Curiosity** | It can ask itself questions, driven by its temperament. |

## The nebula face

Every time you open Ember, a new individual is born and the GUI shows its face: a nebula drawn deterministically from its DNA. Colours, cloud shape, eye spacing, glow and expression all come from the genome and temperament. A sociable individual smiles; a cautious one keeps a straight line. Same DNA, same face; different DNA, different face. A newborn's face is blurry and pale, and sharpens as it grows.

## A fruit fly as the model

Ember's daily life is modelled on the fruit fly (*Drosophila melanogaster*). Its brain is fully mapped (about 140,000 neurons), it truly sleeps (a fly kept awake sleeps longer afterwards, just as Ember's sleep pressure does), and its life breaks down into about ten main behaviours built from roughly a hundred small movements. Each one has a counterpart in Ember:

| Fruit fly | Ember | Status |
|---|---|---|
| **Sleep** (with rebound after deprivation) | sleep, consolidation and pruning, driven by sleep pressure and the inner clock | working |
| **Resting** (landed, still) | awake and idle, waiting for you | working |
| **Feeding** | taking in new knowledge: lessons, curriculum, what you write | working |
| **Associative learning** (an odour paired with reward or punishment) | learning: what it is taught is trained into the weights | working |
| **Grooming** | tidying up: deleting what isn't needed | partly (pruning in sleep) |
| **Walking and flying** | exploration: looking for something new on its own | planned |
| **Odour and light taxis** | moving toward interesting information | planned |
| **Escape** | moving away from bad or surprising input | planned |
| **Courtship and aggression** | relations between Embers: marriage, rivalry | planned |

## Architecture

```
ember/
  dna.py         DNA from CPU jitter, temperament, genome, crossover + mutation
  body.py        heartbeat, fatigue from host vitals, sleep/wake homeostasis
  memory.py      SQLite memory store, importance scoring, recall, pruning
  curriculum.py  the stage of life for each age (nothing gates it)
  knowledge.py   age-appropriate lessons with a line of reasoning; identity lessons
  corpus.py      simple Turkish/English sentences and dialogs for the newborn brain
  newborn.py     builds a brain from zero: its own tokenizer and a tiny Llama
  tutor.py       the parent model: reads a message, returns the facts as lessons
  lineage.py     family tree JSON
  life.py        the loop: awake, practising or asleep
  journal.py     Ember's own log: one readable line per thing that happens to it
  clock.py       wall-clock age, slow until 33 and faster after (closed form)
  mood.py        stress, sadness, joy, loneliness -> a mood label
  teach.py       hands what you write to the parent; without one, a plain lesson
  mind.py        the language model: streamed answers; full training (newborn) or LoRA -> merge -> save
  server.py      FastAPI: prompt (streamed thought + answer), interrupt, state, face, sleep, birth
  gateway.py     the HTTP layer in front of it (the api container)
  nebula.py      the DNA nebula face (numpy + Pillow, works headless)
  gui.py         Tkinter window: face, vitals, temperament, live log
web/             Next.js + Three.js space interface
```

Awake and alone, Ember **practises**: a few training steps at a time on its age's lessons, simple language and what it already knows about itself, until the day's learning budget runs low. It never runs commands on its own. Asleep it goes through three phases: **consolidate** (the day's lessons into the language model), **prune** (forget what isn't worth keeping), **rest** until sleep pressure has drained.

## The space interface

`docker compose up --build`, then open <http://localhost:3000>.

- Ember floats in the middle of a starfield: its DNA nebula face inside a cloud of particles coloured by its genome and mood. The heartbeat makes it pulse.
- The cloud shows what it is doing: a fast swirl while **thinking**, particles streaming inward while **learning**, slow dreaming waves while **consolidating**, particles drifting away and fading while **pruning**, dim breathing while **sleeping**, small sparks while it **practises** on its own.
- The ring around it is sleep pressure (Process S); the orange and green dots on it are the sleep and wake thresholds, which the inner clock moves. The small sun/moon orbiting it is the inner clock (Process C), once per Ember day.
- After 33, time speeds up and the sky turns faster.
- On the right is a single prompt box. There is no conversation view and no history: each prompt is the whole context, so whatever Ember knows has to be in its weights. **Durdur** interrupts an answer; a new prompt does too. **Uyut** puts it to bed.

**How it learns.** Questions teach nothing by themselves. After every answer the parent model reads what you wrote. Any fact in it becomes question and answer pairs ("Babanın adı Hamza." becomes "Babanın adı ne?" → "Babamın adı Hamza."). Those are trained into the weights at once: Ember stops talking, trains, saves the model and carries on, and the answer comes from the weights afterwards. Plain remarks wait for the next sleep, where they are trained in together with a rehearsal of older lessons, and after three nights the text of a lesson is pruned so that only the change in the weights remains. Facts about who it is stay as lessons and are rehearsed. While awake and idle, Ember also practises a little on its curriculum and corpus. The grown model is saved in the data volume (`/data/brain_<id>/`) and loaded again on restart.

**The birth shortcut.** The button on the right ("Doğum") opens a form: name, gender, birthplace, father's and mother's names, anything else it should know, and the age (1 to 18). Press Next and a new Ember is born and trained up to that age in a few minutes, on that age's curriculum, with its identity mixed in a modest share of the lessons rather than repeated thousands of times. The scene shows the progress. Afterwards you can ask "Adın ne?", "Babanın adı ne?", "Nerede doğdun?" and the answers come from the weights.

**What to expect.** A newborn brain trained for a few minutes learns by rote. It reliably answers what it was taught (its name, its parents, its birthplace), but its sentences beyond that are shaky, its thoughts are often only fragments, and math it hasn't seen is often wrong. It gets better with longer runs: on a GPU a run of an hour or more gives far better language than on a CPU, where a few minutes is a demo. A pretrained base model (`EMBER_BASE_MODEL=HuggingFaceTB/SmolLM2-135M`) talks much better from the start but is not born from zero.

## Quick start

### Docker (recommended)

```bash
docker compose up --build -d         # Ember + the space interface on http://localhost:3000
docker compose logs -f ember         # watch Ember: thinking, answers, learning, sleep, pruning
docker compose logs -f api           # the HTTP requests, if you need them
docker compose --profile headless up ember-headless   # life loop only, no API
docker compose run --rm ember face -o /data/face.png   # draw a face
```

There are three containers. `ember` is Ember itself: the life loop, sleep, the language model and the parent model. Its log is Ember's own journal, one line per thing that happens to it, for example:

```
19:12:04  [08:40] bir mesaj duydu (14 karakter)
19:12:05  [08:40] düşünce: … | cevap: Babamın adı Hamza.
19:12:09  [08:41] anladı: 1 bilgi, 2 ders
19:12:15  [08:41] öğrendi: 2 ders ağırlıklara işlendi, kayıp 0.412
19:31:40  [22:05] uykuya daldı, uyku baskısı 0.602
```

`api` is the HTTP layer: the web interface talks to it and it passes everything on to Ember, so request logs stay there. `web` is the space interface.

The first start downloads the parent model (about 1 GB) into the data volume; the newborn brain is built locally. On a CPU the parent takes a few seconds per message; a GPU makes it, and the birth shortcut, much faster.

GUI on Linux (X11):

```bash
xhost +local:
docker compose --profile gui up --build ember-gui
```

GPU build: `docker build --build-arg TORCH_INDEX=https://download.pytorch.org/whl/cu121 -t ember .`
With the language model: `--build-arg WITH_LLM=1`.

### Local (Python 3.10+)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-llm.txt pytest httpx
python -m ember serve                # Ember and its API on :8000, journal in the terminal (then: cd web && npm install && npm run dev)
python -m ember gui                  # opens the window with a newborn's face
python -m ember face -o face.png     # headless face
python -m ember run --beats 20 --fast  # life loop only
pytest -q
```

### Configuration

| Variable | Default | Meaning |
|---|---|---|
| `EMBER_MODE` | `dev` | `dev` keeps the DNA seed, `life` discards it |
| `EMBER_SECONDS_PER_DAY` | `60` | real seconds per Ember day while young (`EMBER_SECONDS_PER_YEAR` still works and wins) |
| `EMBER_PRIME_AGE` | `33` | age after which time speeds up |
| `EMBER_TIME_ACCEL` | `0.1` | speed = 1 + accel x (age - prime age): x2 at 43, x3 at 53 |
| `EMBER_MAX_TIME_SPEED` | `10` | cap on how fast time can run |
| `EMBER_LEARN_EPOCHS` / `EMBER_LEARN_LR` | `6` / `1e-3` | training per lesson batch |
| `EMBER_BASE_MODEL` | `newborn` | `newborn` builds a brain from zero; or any Hugging Face causal LM, e.g. `HuggingFaceTB/SmolLM2-135M` |
| `EMBER_BRAIN_SIZE` | `tiny` | size of the newborn brain: `tiny` (~4M), `small`, `medium` |
| `EMBER_TUTOR_MODEL` | `Qwen/Qwen2.5-0.5B-Instruct` | the parent model that reads your messages (e.g. `HuggingFaceTB/SmolLM2-360M-Instruct`); `none` turns it off |
| `EMBER_CORPUS` | empty | a folder of `.txt` files added to the newborn's reading |
| `EMBER_KNOWLEDGE` | empty | a folder of `.jsonl` lessons, one per line: `{"age": 7, "q": "...", "a": "...", "think": "..."}` (`think` optional) |
| `EMBER_IDLE_LEARNING` | `1` | practise on the curriculum while awake and idle |
| `EMBER_HOME` | `./ember_home` | DNA, memory, lineage, logs |
| `EMBER_MODEL_URL` | `http://127.0.0.1:8100` | where the api gateway finds Ember (`http://ember:8000` in Docker) |

## Roadmap

- [x] Life loop, heartbeat, fatigue, sleep/wake
- [x] Memory with importance scoring and pruning
- [x] DNA from CPU jitter, dev/life modes, lineage file
- [x] DNA nebula face, GUI
- [x] Space interface (Next.js + Three.js), prompt, interrupt, no history
- [x] SmolLM2-135M learns what you write: PEFT LoRA in sleep, merged into the base weights
- [x] Wall-clock age with time speeding up after 33; two-process sleep; mood
- [ ] Instinct and marriage on the language weights
- [ ] RAG library and "reading" open sources when it doesn't know
- [ ] P2P marriage between machines
- [ ] Curiosity: self-generated questions
- [ ] Infant senses for real inputs (vision, text noise)
- [x] Brain born from zero, parent model that turns messages into lessons
- [x] Birth shortcut with identity, age-appropriate curriculum, visible thinking
- [ ] Longer, richer curriculum and corpora

## Contributing

Ideas, issues and pull requests are welcome. Keep it small, local and contained: Ember should always run on a laptop and never touch the host.

## License

[MIT](LICENSE)
