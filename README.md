# Ember

**An open-source digital life of small local models.**

[English](README.md) · [Türkçe](docs/i18n/README.tr.md) · [Deutsch](docs/i18n/README.de.md) · [中文](docs/i18n/README.zh.md) · [Русский](docs/i18n/README.ru.md) · [Español](docs/i18n/README.es.md) · [Français](docs/i18n/README.fr.md) · [日本語](docs/i18n/README.ja.md) · [العربية](docs/i18n/README.ar.md) · [Português](docs/i18n/README.pt.md) · [हिन्दी](docs/i18n/README.hi.md) · [한국어](docs/i18n/README.ko.md)

![Five Ember individuals: each DNA draws a different nebula face. The last one is a newborn, still blurry.](docs/faces.png)

Ember is an experiment: what if a small language model did not just get trained once, but *lived*? It is born with a unique DNA, grows up year by year, sleeps, remembers what mattered, forgets what didn't, passes exams to move on, and leaves an instinct to the next generation when it dies.

Everything runs locally, inside Docker, on modest hardware (a 4 GB GPU, an Intel CPU or an Apple M-series laptop). Nothing touches the host.

> Status: **v0.2.** Ember now lives in a 3D space interface: you can talk to it, name it, interrupt it, and watch it think, learn, sleep and prune. What you write is trained into its weights, never kept as notes.

## The idea in one minute

| Concept | How Ember does it |
|---|---|
| **A fixed brain** | A small base model that never grows. Default: [SmolLM2-135M](https://huggingface.co/HuggingFaceTB/SmolLM2-135M), so Ember is "born dumb" and has to learn. Swap in any model (e.g. ~2B) with one env var. |
| **Age** | Follows the wall clock, so every machine ages the same no matter how fast its CPU is (default: 1 day = 60 s). Time runs slowly until 33, then faster and faster, the way it feels for people. Each age has a curriculum stage. |
| **Exams** | On every birthday the stage exam runs. Pass it and the next stage unlocks; fail it and repeat the year. |
| **Heartbeat** | The clock signal of the loop. Faster under stress, slower asleep. |
| **Sleep pressure** | Process S of the two-process sleep model: an "adenosine" counter that rises with effort (practising, being taught, thinking, a strained host) and drains in sleep. The headroom left is the day's learning budget. |
| **Inner clock** | Process C: a circadian wave that turns once per Ember day and moves the sleep and wake thresholds. |
| **Sleep** | When S crosses the upper threshold it sleeps: consolidate, prune, rest. It wakes when S drains below the lower one. |
| **Mood** | Stress, sadness, joy and loneliness from its body, from being talked to, and from time speeding up as it ages. |
| **Memory** | Written instantly to an external store while awake. Importance = surprise (prediction error) + outcome (exit codes) + repetition + goal relevance. |
| **Dreams** | During sleep, important memories are consolidated into a small LoRA adapter; rarely used, unimportant ones are pruned. |
| **Library** | Knowledge lives outside the brain (RAG). When it doesn't know, it reads open sources like a book. |
| **First skill** | A terminal agent: it runs commands in a sandbox and gets automatic feedback from exit codes and verification commands (install Apache, then `curl` it). |
| **DNA** | A seed harvested at birth from CPU timing jitter and the birth timestamp. It sets temperament and appearance. |
| **Two modes** | `dev` records the seed so a life can be replayed. `life` discards it, so every individual is unrepeatable. |
| **Inheritance** | A dead individual passes on its LoRA as an *instinct*, never its memories. |
| **Marriage** | Two individuals (even on two machines, P2P) can merge their LoRA weights, with seed-based mutation. |
| **Lineage** | A family-tree file: birth time, parents, generation, exam results. Exams are the selection signal. |
| **Infant senses** | Young individuals see blurry, pale images. Vision sharpens with age (you can see it on the face). |
| **Curiosity** | It can ask itself questions, driven by its temperament. |

## The nebula face

Every time you open Ember, a new individual is born and the GUI shows its face: a nebula drawn deterministically from its DNA. Colours, cloud shape, eye spacing, glow and expression all come from the genome and temperament. A sociable individual smiles; a cautious one keeps a straight line. Same DNA, same face; different DNA, different face. A newborn's face is blurry and pale, and sharpens as it grows.

## Architecture

```
ember/
  dna.py         DNA from CPU jitter, temperament, genome, crossover + mutation
  body.py        heartbeat, fatigue from host vitals, sleep/wake homeostasis
  memory.py      SQLite memory store, importance scoring, recall, pruning
  sandbox.py     command runner with exit-code + verification feedback
  curriculum.py  stages per age and the exam that gates each one
  brain.py       PyTorch outcome predictor with a LoRA head, sleep consolidation,
                 instinct save/load, marriage merge, base LM loader (SmolLM2-135M)
  lineage.py     family tree JSON
  life.py        the loop: act while awake, dream while asleep, exams on birthdays
  clock.py       wall-clock age, slow until 33 and faster after (closed form)
  mood.py        stress, sadness, joy, loneliness -> a mood label
  teach.py       turns what you write into training pairs; finds its new name
  mind.py        the language model: streamed answers, LoRA -> merge -> save
  server.py      FastAPI: prompt (streamed), interrupt, state, face, sleep
  nebula.py      the DNA nebula face (numpy + Pillow, works headless)
  gui.py         Tkinter window: face, vitals, temperament, live log
web/             Next.js + Three.js space interface
```

One heartbeat while awake: pick a task from the current stage, **predict** its outcome, **run** it in the sandbox, measure **surprise**, **write** the memory, **learn** a little. This is what Ember does on its own when nobody talks to it. Asleep it goes through three phases: **consolidate** (important memories into the LoRA adapter and the day's lessons into the language model), **prune** (forget what isn't worth keeping), **rest** until sleep pressure has drained.

## The space interface

`docker compose up --build`, then open <http://localhost:3000>.

- Ember floats in the middle of a starfield: its DNA nebula face inside a cloud of particles coloured by its genome and mood. The heartbeat makes it pulse.
- The cloud shows what it is doing: a fast swirl while **thinking**, particles streaming inward while **learning**, slow dreaming waves while **consolidating**, particles drifting away and fading while **pruning**, dim breathing while **sleeping**, small sparks while it **practises** on its own.
- The ring around it is sleep pressure (Process S); the orange and green dots on it are the sleep and wake thresholds, which the inner clock moves. The small sun/moon orbiting it is the inner clock (Process C), once per Ember day.
- After 33, time speeds up and the sky turns faster.
- On the right is a single prompt box. There is no conversation view and no history: each prompt is the whole context, so whatever Ember knows has to be in its weights. **Durdur** interrupts an answer; a new prompt does too. **Uyut** puts it to bed.

**How it learns.** Questions teach nothing. A statement becomes a few training pairs. If you give it a name ("Senin adın artık Nova." / "Your name is Nova."), it stops, trains a LoRA on the name, merges it into the base weights, saves the model and carries on; ask "Adın ne?" afterwards and the answer comes from the weights. Everything else waits for the next sleep, where it is trained in together with a rehearsal of older lessons. After three nights the text of a lesson is pruned and only the change in the weights remains. The grown model is saved in the data volume (`/data/brain_<id>/`) and loaded again on restart.

## Quick start

### Docker (recommended: commands stay inside the container)

```bash
docker compose up --build            # Ember + the space interface on http://localhost:3000
docker compose --profile headless up ember-headless   # life loop only, logs every heartbeat
docker compose run --rm ember face -o /data/face.png   # draw a face
```

The first start downloads the base model (about 270 MB) into the data volume.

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
python -m ember serve                # API on :8000 (then: cd web && npm install && npm run dev)
python -m ember gui                  # opens the window with a newborn's face
python -m ember face -o face.png     # headless face
python -m ember run --beats 20 --fast  # dry-run: commands are not executed outside Docker
pytest -q
```

Outside Docker the sandbox stays in **dry-run** mode unless you set `EMBER_ALLOW_EXEC=1`. Only do that in a throwaway VM or container.

### Configuration

| Variable | Default | Meaning |
|---|---|---|
| `EMBER_MODE` | `dev` | `dev` keeps the DNA seed, `life` discards it |
| `EMBER_SECONDS_PER_DAY` | `60` | real seconds per Ember day while young (`EMBER_SECONDS_PER_YEAR` still works and wins) |
| `EMBER_PRIME_AGE` | `33` | age after which time speeds up |
| `EMBER_TIME_ACCEL` | `0.1` | speed = 1 + accel x (age - prime age): x2 at 43, x3 at 53 |
| `EMBER_MAX_TIME_SPEED` | `10` | cap on how fast time can run |
| `EMBER_LEARN_EPOCHS` / `EMBER_LEARN_LR` | `6` / `1e-3` | LoRA training per sleep (a new name gets twice the epochs) |
| `EMBER_BASE_MODEL` | `HuggingFaceTB/SmolLM2-135M` | any Hugging Face causal LM |
| `EMBER_HOME` | `./ember_home` | DNA, memory, lineage, logs |
| `EMBER_ALLOW_EXEC` | `0` (`1` in Docker) | really execute sandbox commands |

## Roadmap

- [x] Life loop, heartbeat, fatigue, sleep/wake
- [x] Memory with importance scoring and pruning
- [x] Sandbox with exit-code + verification feedback
- [x] DNA from CPU jitter, dev/life modes, lineage file
- [x] LoRA consolidation, instinct and marriage (on the outcome predictor)
- [x] DNA nebula face, GUI
- [x] Space interface (Next.js + Three.js), prompt, interrupt, no history
- [x] SmolLM2-135M learns what you write: PEFT LoRA in sleep, merged into the base weights
- [x] Wall-clock age with time speeding up after 33; two-process sleep; mood
- [ ] SmolLM2 proposes the terminal commands too
- [ ] RAG library and "reading" open sources when it doesn't know
- [ ] P2P marriage between machines
- [ ] Curiosity: self-generated questions
- [ ] Infant senses for real inputs (vision, text noise)
- [ ] More curriculum stages and harder exams

## Contributing

Ideas, issues and pull requests are welcome. Keep it small, local and contained: Ember should always run on a laptop and never touch the host.

## License

[MIT](LICENSE)
