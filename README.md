# Ember

**An open-source digital life of small local models.**

[English](README.md) · [Türkçe](docs/i18n/README.tr.md) · [Deutsch](docs/i18n/README.de.md) · [中文](docs/i18n/README.zh.md) · [Русский](docs/i18n/README.ru.md) · [Español](docs/i18n/README.es.md) · [Français](docs/i18n/README.fr.md) · [日本語](docs/i18n/README.ja.md) · [العربية](docs/i18n/README.ar.md) · [Português](docs/i18n/README.pt.md) · [हिन्दी](docs/i18n/README.hi.md) · [한국어](docs/i18n/README.ko.md)

![Five Ember individuals: each DNA draws a different nebula face. The last one is a newborn, still blurry.](docs/faces.png)

Ember is an experiment: what if a small language model did not just get trained once, but *lived*? It is born with a unique DNA, grows up year by year, sleeps, remembers what mattered, forgets what didn't, passes exams to move on, and leaves an instinct to the next generation when it dies.

Everything runs locally, inside Docker, on modest hardware (a 4 GB GPU, an Intel CPU or an Apple M-series laptop). Nothing touches the host.

> Status: **v0.1, a runnable skeleton.** The life loop, body, memory, sandbox, DNA, lineage and nebula face work today. Plugging the language model into the loop is the next milestone.

## The idea in one minute

| Concept | How Ember does it |
|---|---|
| **A fixed brain** | A small base model that never grows. Default: [SmolLM2-135M](https://huggingface.co/HuggingFaceTB/SmolLM2-135M), so Ember is "born dumb" and has to learn. Swap in any model (e.g. ~2B) with one env var. |
| **Age** | Time runs on a configurable scale (default: 1 year = 60 s). Each age has a curriculum stage. |
| **Exams** | On every birthday the stage exam runs. Pass it and the next stage unlocks; fail it and repeat the year. |
| **Heartbeat** | The clock signal of the loop. Faster under stress, slower asleep. |
| **Fatigue** | Derived from real runtime signals: CPU load, memory pressure, temperature. Work and failures tire it. |
| **Sleep** | Homeostasis: tired enough, it sleeps; rested enough, it wakes. |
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
  nebula.py      the DNA nebula face (numpy + Pillow, works headless)
  gui.py         Tkinter window: face, vitals, temperament, live log
```

One heartbeat while awake: pick a task from the current stage, **predict** its outcome, **run** it in the sandbox, measure **surprise**, **write** the memory, **learn** a little. One heartbeat while asleep: **consolidate** important memories into the LoRA adapter, **prune** the rest.

## Quick start

### Docker (recommended: commands stay inside the container)

```bash
docker compose up --build            # headless life loop, logs every heartbeat
docker compose run --rm ember face -o /data/face.png   # draw a face
```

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
pip install -r requirements.txt pytest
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
| `EMBER_SECONDS_PER_YEAR` | `60` | real seconds per year of life |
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
- [ ] Put SmolLM2-135M in the loop: it proposes commands, PEFT LoRA learns from sleep
- [ ] RAG library and "reading" open sources when it doesn't know
- [ ] P2P marriage between machines
- [ ] Curiosity: self-generated questions
- [ ] Infant senses for real inputs (vision, text noise)
- [ ] More curriculum stages and harder exams

## Contributing

Ideas, issues and pull requests are welcome. Keep it small, local and contained: Ember should always run on a laptop and never touch the host.

## License

[MIT](LICENSE)
