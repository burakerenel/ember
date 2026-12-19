# Ember

**An open-source digital life of small local models.**

[English](README.md) · [Türkçe](docs/i18n/README.tr.md) · [Deutsch](docs/i18n/README.de.md) · [中文](docs/i18n/README.zh.md) · [Русский](docs/i18n/README.ru.md) · [Español](docs/i18n/README.es.md) · [Français](docs/i18n/README.fr.md) · [日本語](docs/i18n/README.ja.md) · [العربية](docs/i18n/README.ar.md) · [Português](docs/i18n/README.pt.md) · [हिन्दी](docs/i18n/README.hi.md) · [한국어](docs/i18n/README.ko.md)

![Five Ember individuals: each DNA draws a different nebula face. The last one is a newborn, still blurry.](docs/faces.png)

Ember is an experiment: what if a small language model did not just get trained once, but *lived*? It is born with a unique DNA, grows up, feels its machine, gets hungry, sleeps, keeps what mattered, forgets what didn't, grows new neurons when its brain gets crowded, and one day dies.

By default everything runs locally, inside Docker, on modest hardware (a 4 GB GPU, an Intel CPU or an Apple M-series laptop). Nothing touches the host.

> Status: **v0.4.** Ember is modelled on the fruit fly. Its body has senses (touch, taste, smell, hearing, temperature and a compound eye), three chemical dials, hunger and a two-process sleep. It explores on its own, flinches and keeps away from what hurt it, tidies its memories in sleep in order of use, and its brain grows from a fly-sized core (V1) into a bigger one (V2, V3...) you can watch live. No number that describes its biology is written in the code: every one is a gene.

## The idea in one minute

| Concept | How Ember does it |
|---|---|
| **A newborn brain** | A tiny language model (about 4M parameters) with random weights and its own tokenizer: it knows nothing at birth. A pretrained model such as [SmolLM2-135M](https://huggingface.co/HuggingFaceTB/SmolLM2-135M) can be used instead with one env var. |
| **A parent** | A small instruct model (default [Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct)) reads every message, understands any fact in it and turns it into lessons, and answers the questions Ember asks when it is hungry. There are no keyword rules. |
| **DNA and genes** | A seed harvested at birth from CPU timing jitter. From it every gene is drawn: heart rate, sleep, half-lives of its chemicals, how its senses are wired, how bold it is, how its brain grows. About 200 genes, none of them a constant in the code. |
| **Age** | Follows the wall clock (default: 1 day = 60 s). |
| **Senses** | Touch (a message), taste (is new knowledge nourishing or does it contradict it), smell and hearing (what you are typing, before you send it), temperature (the real CPU/GPU heat) and a compound eye (how the meaning of what you write moves). |
| **Chemistry** | Dopamine, octopamine and unease: dials that every sense reaches through one learned wiring layer. |
| **Hunger** | A drive that builds with time and effort. When hungry it asks its parent a question it forms itself, and the reward is how much less unsure it got. |
| **Short-term memory** | The day's traces live only in RAM (the hippocampus). |
| **Sleep** | Two-process model: sleep pressure plus an inner clock. In sleep the day's traces are trained into the weights (the cortex) in order of use, mixed with questions it asks and answers itself; then the traces are let go. |
| **A growing brain** | In sleep quiet neurons are pruned, and when the brain is crowded it grows: first wider, then deeper. V1 is the fly core; V2 and on are what it grew. |
| **Lineage** | A family-tree file: birth time, parents, generation. DNA crossover and mutation work. |
| **Reproduction** | **Not decided yet.** It is left open on purpose. |

## A life, from birth to death

```mermaid
flowchart TD
    BIRTH["Birth: DNA seed from CPU timing jitter"] --> GENES["Genes drawn from species ranges<br/>(or mixed from two parents, with mutation)"]
    GENES --> BRAIN["Newborn brain V1: tiny Llama, random weights, own tokenizer"]
    BRAIN --> AWAKE{{"Awake"}}

    AWAKE -->|"you type"| SMELL["Smell and hearing:<br/>scent of the draft, typing rhythm"]
    SMELL --> ORIENT["orienting"]
    AWAKE -->|"message = touch"| SENSES["Senses: features"]
    SENSES --> W["Wiring layer W (genes + experience)<br/>x body state, habituation, sensitisation"]
    W --> DIALS["Dials: dopamine, octopamine, unease"]
    DIALS -->|"unease spike"| STARTLE["Startle: learning stops,<br/>the subject is marked to avoid"]
    DIALS --> THINK["thinking: answer from the weights"]
    THINK --> PARENT["Parent reads the message:<br/>facts become question/answer pairs"]
    PARENT --> TASTE["Taste: sweet or bitter"]
    TASTE --> TRACES[("Hippocampus: traces in RAM only")]
    TASTE -->|"a fact"| LEARN["learning: pressed in at once"]

    AWAKE -->|"hunger"| FEED["feeding: its own question,<br/>parent answers, reward is measured"]
    FEED --> TRACES
    AWAKE -->|"calm and bold"| EXPLORE["exploring: a little past what it knows"]
    AWAKE -->|"idle"| PRACTISE["practising"]
    AWAKE -->|"too warm"| REST["rests"]

    AWAKE -->|"sleep pressure + inner clock"| SLEEP["Sleep"]
    SLEEP --> GROW["Measure the brain, prune quiet neurons,<br/>grow if crowded: V1 to V2 to V3"]
    GROW --> GROOM["Grooming order: most used and sweetest first,<br/>each trace trained in with self-made replay"]
    TRACES --> GROOM
    GROOM --> CORTEX[("Cortex: the weights on disk")]
    GROOM --> AVOID["Repeated avoidance trained in for good"]
    CORTEX --> LETGO["Traces let go"]
    LETGO --> REWIRE["Sense wiring drifts back toward the innate"]
    REWIRE --> AWAKE

    AWAKE -.->|"crash before sleep"| LOST["That day's traces are lost (on purpose)"]
    AWAKE --> AGING["Aging"]
    AGING --> DEATH["Death: lineage file kept"]
    DEATH -.-> REPRO["Reproduction / inheritance: not decided yet"]
```

Dashed lines are things that happen only sometimes, or are not decided yet.

## The nebula face

Every time you open Ember, a new individual is born and the GUI shows its face: a nebula drawn deterministically from its DNA. Colours, cloud shape, eye spacing, glow and expression all come from the genome and temperament. Same DNA, same face; different DNA, different face. A newborn's face is blurry and pale, and sharpens as it grows.

## A fruit fly as the model

Ember's daily life is modelled on the fruit fly (*Drosophila melanogaster*). Its brain is fully mapped (about 140,000 neurons), it truly sleeps (a fly kept awake sleeps longer afterwards, just as Ember's sleep pressure does), and its life breaks down into a handful of behaviours built from small movements. Each one has a counterpart in Ember:

| Fruit fly | Ember | Status |
|---|---|---|
| **Touch** (mechanosensory bristles) | a message arriving; how much was written | working |
| **Smell** (antennae, odour before contact) | what you are typing, before you send it: how familiar it smells to its own model. The draft is never stored. | working |
| **Hearing** (Johnston's organ, the courtship song's rhythm) | the rhythm of your keystrokes and the length of your words; it learns its parent's rhythm, a strange one unsettles it | working |
| **Taste** (sweet and bitter receptor cells) | new knowledge is *sweet* if it is new and does not fight what it believes, *bitter* if it contradicts what its own weights would have said | working |
| **Temperature** (warm and cool cells, preferred temperature) | the real CPU/GPU temperature against a preferred temperature in its genes: warmth tires it, dulls learning, makes it rest; cool sharpens it | working |
| **Vision** (compound eye, looming detectors) | the meaning vector of each message split across many small eyes; many firing hard at once is *looming*, a slow shift is *drift* | working |
| **Escape** (giant-fibre startle, learned avoidance) | an unease spike makes it flinch: learning stops for a moment and the subject is marked; it avoids it when it chooses what to ask or explore; repeated, it is trained in for good in sleep | working |
| **Walking and exploring** | exploring: when calm, it goes a little past what it knows, by its own boldness | working |
| **Grooming** (a fixed order: head first, then the rest) | in sleep it tends its traces in order of use and taste; woken early, the least used are left for the next night | working |
| **Feeding and hunger** | hunger is a drive; when hungry it asks its own question and learns from the answer | working |
| **Sleep** (with rebound after deprivation) | sleep pressure and the inner clock; consolidation, pruning, rest | working |
| **Neuromodulators** (dopamine, octopamine) | three chemical dials with gene half-lives | working |
| **Associative learning** (mushroom body) | the sense wiring learns what predicts what; facts are trained into the weights | working |
| **Growth of the mushroom body** | in sleep, quiet neurons are pruned and a crowded brain grows: V1 to V2 to V3 | working |
| **Courtship, mating, reproduction** | two Embers making a third | **not decided yet** |

### Fly behaviours not matched yet

These have no counterpart yet. They are listed as ideas, one line each; none of them is built.

- **Aggression and territory:** two Embers competing for the same parent's attention.
- **Egg-laying site choice:** choosing where a child should be born (which machine, which corpus).
- **Larval stages and metamorphosis:** a distinct infant phase with a different brain that is rebuilt once.
- **Climbing against gravity (negative geotaxis):** a constant pull toward harder material when nothing else is going on.
- **Phototaxis:** moving toward bright, clear sources and away from murky ones.
- **Thirst and humidity sense:** a second drive besides hunger.
- **CO2 avoidance:** keeping away from a crowded, busy machine.
- **Social aggregation:** being drawn to where other Embers are.
- **Place memory** (heat-box learning): remembering *where* something bad happened, not only what.
- **Learned helplessness:** giving up after what it does keeps not working.

Fly mechanisms that could be used next (not built):

- **Active forgetting (Rac1):** a dopamine-driven process that erases weak memories on purpose.
- **Two kinds of memory (ARM and LTM):** massed training makes a fragile memory, spaced training a lasting one.
- **Nutrient-specific hunger:** separate hungers for facts and for language, like a fly's sugar and protein hunger.
- **Deep and active sleep stages:** a deeper phase that does the heavy clean-up.
- **Pheromones between individuals (cVA):** one Ember's trace changing another's behaviour.
- **Sleep need from waking experience:** a richer day needs more sleep, as in flies kept in a social group.

## Nothing biological is a constant: the genes

Every number that describes Ember's biology is a gene: its heart rate, how fast sleep pressure builds and drains, the half-life of each chemical, how hard each sense pushes each dial, how a tired or hungry body scales that, how fast it habituates, how bold it is, how its brain grows. The first generation draws each gene from a *species range*; a child gets a mix of its parents' genes with mutation (a Gaussian with 0.15 of the range's width, with probability 0.1). So these numbers can evolve instead of being tuned by hand. There are about 200 of them, in `ember/genes.py`.

Some things are still fixed, on purpose:

| Fixed | Why |
|---|---|
| The species' first-generation ranges | Evolution needs somewhere to start; the ranges are where the first individuals come from, not what they are. |
| 60 s per Ember day | The speed of the simulation, so a life fits in a few hours of your time. |
| Ports, model names, file paths, learning rate base, epochs per batch, answer length | Engineering, not biology. |
| The size of the newborn brain | What growth starts from; how it grows is genetic. |
| At most 24 replayed answers a night, weight clipping at ±5, 8 candidates when exploring | Safety rails so a run cannot blow up a laptop. |
| The `User:` / `Assistant:` labels | The format its parent and its training data speak. |
| UI timings (polling, a 400 ms typing debounce, a 30 s GPU temperature cache) | The interface, not Ember. |

Still written by hand, and to be discussed: the parent's system prompt (`ember/tutor.py`), the age curriculum (`knowledge.py`, `curriculum.py`).

## The senses: one input layer

Every input reaches the chemistry the same way. Nothing says "a message raises octopamine by 0.35". A moment is described by what the sense organs report, and those numbers go through one receptor layer.

| Feature | Sense | What it measures |
|---|---|---|
| `touch` | touch | someone wrote to it |
| `words` | touch | how much they wrote |
| `sweet` | taste | new knowledge that does not fight what it believes |
| `bitter` | taste | new knowledge that contradicts what its weights would have said |
| `learning` | feeding | how much less unsure a meal left it |
| `novelty` | surprise | how far a message beat its usual surprise |
| `harsh` / `kind` | tone | how the parent heard the tone of a message |
| `warming` / `cooling` | temperature | warm and cool cells, from the real CPU/GPU temperature |
| `scent` | smell | how familiar the draft you are typing smells to its own model |
| `strange_song` / `familiar_song` | hearing | a typing rhythm far from, or close to, its parent's |
| `loud` | hearing | longer words than usual |
| `looming` | vision | many small eyes firing hard at once: a sudden change of subject |
| `drift` | vision | the subject moving slowly: something to follow |

How the layer works:

1. **Innate wiring.** A small matrix `W` (feature × dial). At birth `W` is the individual's genes (`w_<feature>_<dial>`), drawn from the ranges below; a child inherits a mix of its parents' wiring with mutation.
2. **Body state.** The response is scaled by the body at that moment: `exp(m_fatigue·fatigue + m_hunger·hunger + m_stress·stress)` per dial, with `m_*` genes too. A tired fly is harder to rouse, food means more when hungry, an anxious one takes bad news harder.
3. **Habituation.** A feature that fires gets weaker the next time (`habituation_rate`) and recovers with time (`habituation_recovery`).
4. **Sensitisation.** After a bad moment every response is stronger for a while (`sensitisation_gain`, `sensitisation_half`).
5. **Plasticity.** Like the dopamine-gated learning in a fly's mushroom body: a feature that came shortly before a dial moved (an eligibility trace, `eligibility_half`) is wired a little more strongly to that dial (`plasticity`). If messages keep being followed by a harsh tone, a message alone starts to make it uneasy.
6. **Rewiring in sleep.** Each night the learned wiring drifts part of the way back toward the innate one (`rewiring_per_night`), so one bad day does not rewire it for good.

Innate wiring ranges (first generation). Any pair not listed starts as a faint link in (−0.05, 0.05) that evolution or experience can grow:

| Feature | → dopamine | → octopamine | → unease |
|---|---|---|---|
| touch | | 0.25 to 0.45 | |
| words | | 0.05 to 0.2 | |
| sweet | 0.3 to 0.8 | | |
| bitter | −0.3 to 0 | | 0.3 to 0.7 |
| learning | 2.0 to 4.0 | | |
| novelty | | 0.1 to 0.4 | 1.0 to 2.0 |
| harsh | | | 0.4 to 0.8 |
| kind | 0 to 0.2 | | −0.7 to −0.3 |
| warming | | −0.3 to −0.05 | 0.3 to 0.7 |
| cooling | 0.05 to 0.2 | | −0.4 to −0.1 |
| scent | 0 to 0.15 | 0.1 to 0.3 | |
| strange_song | | 0.1 to 0.4 | 0.2 to 0.5 |
| familiar_song | | | −0.3 to −0.05 |
| loud | | 0.05 to 0.2 | |
| looming | | 0.2 to 0.5 | 0.5 to 1.0 |
| drift | 0.05 to 0.2 | 0.05 to 0.15 | |

Body-state modulation ranges: fatigue → octopamine −1.0 to −0.2, hunger → octopamine 0.1 to 0.6, stress → octopamine 0 to 0.5, hunger → dopamine 0.2 to 0.8, fatigue → dopamine −0.5 to 0, stress → unease 0.2 to 0.8, fatigue → unease 0 to 0.5.

## The chemistry: three dials

A fly's state outlasts the event that caused it: after a shadow passes over it, it stays jumpy for a while. Ember's dials do the same. A push moves a dial toward 1, the higher it already is the less it rises (a negative push damps it toward 0), and it fades with a half-life that is a gene.

| Dial | Half-life gene | What moves it | What it modulates |
|---|---|---|---|
| **Dopamine** | `half_dopamine` 140 to 220 s | a meal that taught it something (`learning`), sweet news, kindness, cooling, a familiar scent, a slow drift | learning rate (×(1 + dopamine)), how hard it practises, joy |
| **Octopamine** | `half_octopamine` 70 to 110 s | touch, words, novelty, scent, a strange or loud song, looming; warming lowers it | heart rate, livelier answers (sampling temperature), holds sleep off above `arousal_hold`, turns up the grown part of the brain (×(1 + `neuromod`·octopamine)), lowers the wish to explore |
| **Unease** | `half_unease` 240 to 360 s | novelty, a harsh tone, bitter news, warming, a strange typing rhythm, looming; kindness, cooling and the parent's rhythm lower it | stress, a faster heart, shakier answers; a spike above `startle` makes it flinch; lowers the wish to explore |

## What Ember is doing: the state machine

One activity uses the weights at a time. `ember/activity.py` is the only place that says which.

| State | What happens |
|---|---|
| `awake` | idle, waiting |
| `thinking` | answering a message from its weights |
| `practising` | going over its age's lessons and today's traces on its own |
| `exploring` | stepping a little past what it knows: a lesson a bit older than its age, a bit more surprising than usual, away from what it avoids |
| `feeding` | hungry: asking its own question, learning from the parent's answer |
| `learning` | pressing a fact it just heard into the weights |
| `consolidating` | asleep: measuring and growing the brain, training the day's traces in grooming order |
| `pruning` | asleep: cutting quiet neurons |
| `sleeping` | resting until sleep pressure drains |

```
awake ──► thinking | practising | exploring | feeding | learning ──► awake
awake ──► consolidating ──► pruning ──► sleeping ──► awake
any sleep state ──► awake   (woken, or morning)
```

A message never cuts a step in half: it sets a call, the running activity finishes the step it is on, and then `thinking` begins. A flinch works the same way. The interface also shows a few moments that are not states of the weights: `listening` (a message is waiting), `orienting` (it smelled you typing), `startled`, `understanding` (the parent is reading) and `digesting`.

## Hippocampus and cortex: what stays on disk

What Ember hears in a day becomes a *trace* in the hippocampus, which lives only in RAM: no database, no file. A fact is also pressed into the weights at once, like a strong first impression. In sleep every trace is trained into the weights (the cortex) together with replay: questions from its age's lessons and questions its own weights make up from `User:`, answered by its own weights, the most confident half kept. Then the traces are let go; from then on what Ember knows is only in its weights. If the process dies before it sleeps, that day's traces are lost, like a day that was never slept on. That is on purpose.

Trace details used by the senses: how sweet and bitter it tasted, how many times it was heard, how often it was used today. A bitter fact heard only once may be held back for another night (`bitter_doubt`) instead of being trained in at once.

On disk, in `EMBER_HOME`:

| File | What | Why it is kept |
|---|---|---|
| `dna_*.json` | the genes | who it is |
| `lineage.json` | birth time, parents, generation | the family tree |
| `current.json` | name, chemical levels, sense wiring and habituation, body (fatigue, hunger, stress), usual surprise and taste, the learned typing rhythm | the body's state, so a restart is not a rebirth |
| `brain_<id>/` | the weights, and `neurons.json`: which neurons were born, grown or pruned, and the brain's version | the cortex: everything it knows |
| `life.log.jsonl`, journal | what happened | for you to read; Ember never reads it to know anything |

Never on disk: lessons and traces, avoidance marks, what the compound eye saw, and the draft you are typing.

## Feeding: questions it asks itself

A fly isn't fed by a hand that knows what it needs; it goes looking. Hunger is a drive in Ember's body: it builds with time and effort (`hunger_rate`, slower asleep by `sleep_metabolism`). The hungrier it is, the likelier it goes looking (`hunger ** appetite`); an answered question fills it (`satiety`).

1. **It picks what it is least sure of,** by its own surprise (the loss of its weights) over today's traces and its age's lessons. Something it learned to avoid pulls less.
2. **It forms the question itself.** No list, no template: it takes the word it is least sure of and lets its own weights continue it as a question, the way it has overheard questions being asked. Early questions are odd; they get better with age.
3. **The parent only answers,** in one or two short, true sentences for a child of that age.
4. **The reward is measured, never given.** It measures its surprise on that concept again. If it is surer (by more than `reward_margin`), the asking itself is reinforced and dopamine rises.

A reward from the parent would teach Ember to please the parent. Measuring how much less surprised it is teaches it to be curious. Feeding needs the parent model; with `EMBER_TUTOR_MODEL=none` it only practises and explores.

## A brain that grows: V1 to V2

A fruit fly's brain is mostly wired by its genes, and learning happens in the mushroom body, where the links between neurons that fire together get stronger. Ember's newborn brain is a small transformer. Its feed-forward (MLP) neurons play the part of those neurons, and the brain at birth is **V1, the fly core**.

Each night, before the traces are trained in:

1. **Measure.** Every MLP neuron's activity is read over the night's replay and the day's traces. Quiet neurons fire far below their layer's mean (`quiet_level`). *Crowding* = the share that is not quiet × how surprising the day was against how surprising new things usually are to it.
2. **Prune.** The quietest are cut, at most `prune_share` of a layer a night. The layers are tended in order of use, the most used first; woken early, the least used are left.
3. **Grow.** If crowding is above `growth_threshold`, pruned slots are reborn first, then every layer gets `growth_share` more neurons, up to `width_limit` times its birth width; after that it grows new layers on top (up to `depth_limit`). New neurons start with zero outgoing weights, so growing changes nothing it already says. Each growth is a new version: **V2, V3...**
4. **Modulation.** The grown part is turned up by octopamine: an aroused Ember leans on what it learned later.

In the interface, the **Zihin** window (Ember Info) has a **Sinek beyni** (fly brain) tab that draws every neuron. The neurons it was born with are drawn as a fruit fly's brain seen from the front: the layers are laid over the fly's brain regions in the order a signal passes through them, from the optic and antennal lobes through the mushroom bodies to the zone under the gullet (a picture, not anatomy). What grew later is drawn beside it, a band per layer. The innate core is amber, grown neurons magenta, each one lights up as it fires while Ember answers, pruned ones are hollow, and the neurons the newest lessons landed on can be lit. The last night's crowding, pruning, growth and grooming order are listed under it.

## Architecture

```
ember/
  dna.py         DNA from CPU jitter, temperament, crossover + mutation
  genes.py       every biological number as a gene: species ranges, mixing, mutation
  body.py        heartbeat, fatigue, hunger, temperature cells, two-process sleep
  senses.py      the one input layer: wiring, body-state modulation, habituation, plasticity
  chemistry.py   dopamine, octopamine, unease: pushed, saturating, fading with a half-life
  taste.py       sweet and bitter: is new knowledge nourishing or contradicting
  antenna.py     smell and hearing: the draft's scent, the typing rhythm
  eye.py         the compound eye: looming and drift
  avoidance.py   startle and learned avoidance
  activity.py    the state machine
  hippocampus.py the day's traces, in RAM only
  growth.py      the growing brain: measure, prune, grow, grooming order of layers
  feeding.py     meals: least-sure concept, its own question, the parent's answer, measured reward
  mind.py        the language model: answers, training, vectors, unlikelihood training
  mindview.py    the mind window: concept map, live neurons
  newborn.py     builds a brain from zero: its own tokenizer and a tiny Llama
  corpus.py      simple Turkish/English sentences and dialogs for the newborn brain
  curriculum.py  the stage of life for each age
  knowledge.py   age-appropriate lessons with a line of reasoning
  tutor.py       the parent model: turns messages into lessons, answers Ember's questions
  teach.py       hands what you write to the parent
  clock.py       wall-clock age
  mood.py        stress, sadness, joy, loneliness -> a mood label
  life.py        the loop
  journal.py     Ember's own log, one readable line per thing that happens to it
  lineage.py     family tree JSON
  usage.py       what the parent costs: tokens and dollars per day and model
  admin.py       the report with findings, the exam and the switches behind /admin
  archive.py     putting an Ember away and bringing it back
  server.py      FastAPI: prompt, typing, interrupt, state, neurons, sleep
  gateway.py     the HTTP layer in front of it (the api container)
  nebula.py      the DNA nebula face
  gui.py         Tkinter window
tools/emberctl.py  looking after Ember from the command line, or by an AI agent (MCP)
web/             Next.js + Three.js space interface
```

## The space interface

`docker compose up --build`, then open <http://localhost:3000>.

- Ember floats in the middle of a starfield: its DNA nebula face inside a cloud of particles coloured by its genome and mood. The cloud shows what it is doing: a fast swirl while **thinking**, particles streaming inward while **learning**, wandering sparks while **exploring**, a flinch while **startled**, slow dreaming waves while **consolidating**, particles fading while **pruning**, dim breathing while **sleeping**.
- The ring around it is sleep pressure; the sun/moon orbiting it is the inner clock.
- On the right is a single prompt box. There is no conversation view and no history: each prompt is the whole context, so whatever Ember knows has to be in its weights. While you type, it smells the draft and hears your rhythm; the draft is not stored.
- On the left: its chemicals, temperature, hunger, scent and rhythm, the compound eye's facets, its wish to explore and what it is keeping away from, and a small live view of its brain.
- **Setup.** The first time a newborn Ember is opened it asks who it will be: the language it grows up in (Turkish, English or German), its name and its gender. Until you answer it waits and hears nothing, and its age starts when you do. From then on its simple language, its lessons and its sums are in that one language, so it no longer mixes two. Its name and gender are taught at once. An Ember from before this existed is asked too (`düzenle` next to its name opens it again); nothing it has learned and none of its data is erased, it just stops hearing the other language.
- **Under Ember** two boxes: *Kendi kendine* (its own mind: the thought before an answer, the question it last asked itself and what it learned from the answer) and *Konuşma* (what you wrote and what it answered). Only the last question and answer are shown: there is no history on the screen, the conversation builds up in its brain.
- **Zihin** (Ember Info) opens its mind: the concept map (words placed by its own vectors), the thought flow (the signal each layer carries while it thinks) and the fly brain (every neuron, live). The map and the brain zoom with the wheel or a pinch and move by dragging. The window leaves the prompt box free, so you can write to Ember and watch its mind at the same time; its answer is shown above the box. Clicking the small brain on the left opens the fly brain directly.
- There are no buttons to stop Ember or put it to sleep: it sleeps and wakes by its own sleep pressure. (`POST /api/sleep` and `POST /api/interrupt` are still there for scripts.)

The pictures below were taken with sample data, to show the layout.

![The space interface: Ember at the top, its own thoughts and the last question and answer under it, its state on the left, the prompt box on the right.](docs/ui-space.jpg)

![Setup: the language Ember grows up in, its name and its gender.](docs/ui-setup.jpg)

![The fly brain: the neurons Ember was born with drawn as a fruit fly's brain, and what grew later beside it.](docs/ui-fly-brain.jpg)

![The concept map: the words Ember knows, placed by its own vectors, with zoom buttons.](docs/ui-concept-map.jpg)

![The thought flow: one strip per layer, lighting up as Ember thinks.](docs/ui-thought-flow.jpg)

**What to expect.** A newborn brain learns slowly and by rote at first: it answers what it was taught, but its sentences beyond that are shaky. It gets better with longer runs, and much faster on a GPU. A pretrained base model (`EMBER_BASE_MODEL=HuggingFaceTB/SmolLM2-135M`) talks better from the start but is not born from zero, and does not grow.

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

The first start downloads the parent model (about 1 GB) into the data volume; the newborn brain is built locally. On a CPU the parent takes a few seconds per message; a GPU makes it, and Ember's own training, much faster.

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

### A wiser parent (Claude, OpenAI or Gemini)

**Why.** Ember is born knowing nothing and believes whatever its parent tells it: every answer is trained straight into its weights. The default parent is a 0.5B model, small enough to run on a laptop, and it is often wrong, above all outside English. Teaching a newborn with a parent that barely knows more than it does fills it with mistakes that later have to be unlearned. A large model behind an API gives truer answers and understands your messages better. Ember's own brain stays the same: small, local and born from zero. Only the parent changes.

```bash
cp .env.example .env        # choose the parent and add your key; git ignores .env
docker compose up -d --build
```

For example `EMBER_TUTOR_MODEL=claude:claude-haiku-5-5` is a fast, cheap parent. Good to know:

- It is off by default. With it on, your messages and Ember's questions are sent to that provider; without it nothing leaves the machine.
- Ember asks on its own when it is hungry, so its questions are capped per day (`EMBER_TUTOR_DAILY_QUESTIONS`).
- If the provider cannot be reached, Ember goes back to practising, and your message is learned as plain text.
- What it costs is shown in dollars next to the parent and on the dashboard: every call's tokens times the provider's list price (`ember/usage.py`). It is an estimate; the provider's bill is the truth.
- Never commit a key. Keep it in `.env`.

### Looking after Ember: dashboard and tool

**Dashboard:** <http://localhost:3000/admin>. What needs attention, cost per day and per model, exam scores, practice loss, the life log, and switches: pause its learning, nap, exam, daily question limit, teach one answer.

**Tool:** the same from a terminal. It needs only Python's standard library.

```bash
python3 tools/emberctl.py status                 # who it is, what needs attention, cost
python3 tools/emberctl.py exam                   # ask it what it should know, mark the answers (free)
python3 tools/emberctl.py log -n 50 --kind fed   # what it asked its parent
python3 tools/emberctl.py --help                 # everything else
```

**For AI agents** `python3 tools/emberctl.py mcp` is an MCP server. Claude Code finds it through `.mcp.json` when it is started in this folder and asks before using it; other MCP clients can run the same command. An agent can read the report and the log, give an exam, talk to Ember, teach it and flip the switches. It is not offered a way to start Ember over.

**Starting over.** `python3 tools/emberctl.py newborn --confirm NAME` puts the living Ember into `archive/` in its data volume and starts a new one, which asks for its language, name and gender. Nothing is deleted: `archives` lists them and `restore ARCHIVE` brings one back.

The exam asks its name, age, gender and facts of its age, and compares the words of its answer with the right ones. It teaches nothing. There is no password on any of this, so keep the ports on your own machine, as `docker-compose.yml` does.

### Configuration

| Variable | Default | Meaning |
|---|---|---|
| `EMBER_MODE` | `dev` | `dev` keeps the DNA seed, `life` discards it |
| `EMBER_SECONDS_PER_DAY` | `60` | real seconds per Ember day while young (`EMBER_SECONDS_PER_YEAR` still works and wins) |
| `EMBER_LEARN_EPOCHS` / `EMBER_LEARN_LR` | `6` / `1e-3` | training per lesson batch |
| `EMBER_BASE_MODEL` | `newborn` | `newborn` builds a brain from zero; or any Hugging Face causal LM, e.g. `HuggingFaceTB/SmolLM2-135M` |
| `EMBER_BRAIN_SIZE` | `tiny` | size of the newborn brain: `tiny` (~4M), `small`, `medium` |
| `EMBER_TUTOR_MODEL` | `Qwen/Qwen2.5-0.5B-Instruct` | the parent model that reads your messages (e.g. `HuggingFaceTB/SmolLM2-360M-Instruct`); `none` turns it off |
| `EMBER_TUTOR_MODEL` = `claude`, `openai`, `gemini` | | a wiser parent behind an API: copy `.env.example` to `.env` and add the key (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`). `claude:MODEL` picks a model, `claude,openai` falls back to the next. **Your messages and Ember's questions are then sent to that provider**, and billed |
| `EMBER_TUTOR_DAILY_QUESTIONS` | `200` | how many questions of its own Ember may ask each API provider a day; your messages are not limited |
| `EMBER_CORPUS` | empty | a folder of `.txt` files added to the newborn's reading |
| `EMBER_KNOWLEDGE` | empty | a folder of `.jsonl` lessons, one per line: `{"age": 7, "q": "...", "a": "...", "think": "..."}` (`think` optional) |
| `EMBER_IDLE_LEARNING` | `1` | practise on the curriculum while awake and idle |
| `EMBER_HOME` | `./ember_home` | DNA, brain, lineage, logs |
| `EMBER_MODEL_URL` | `http://127.0.0.1:8100` | where the api gateway finds Ember (`http://ember:8000` in Docker) |

## Roadmap

- [x] Life loop, heartbeat, fatigue, two-process sleep, mood
- [x] DNA from CPU jitter, dev/life modes, lineage file, nebula face
- [x] Space interface (Next.js + Three.js), prompt, interrupt, no history
- [x] Brain born from zero, parent model that turns messages into lessons
- [x] Hunger and feeding on self-made questions with a measured reward
- [x] Short-term memory in RAM, consolidated into the weights in sleep
- [x] Every biological number a gene
- [x] Senses: touch, taste, smell, hearing, temperature, compound eye; one learned input layer
- [x] Escape and avoidance, exploration, grooming order
- [x] A brain that grows in sleep (V1 to V2 to V3), visible live
- [ ] Reproduction and inheritance: **not decided yet**
- [ ] Fly behaviours not matched yet (see the list above)
- [ ] A teacher chosen by the genes instead of a fixed parent prompt (to be discussed)
- [ ] Longer, richer curriculum and corpora

## Contributing

Ideas, issues and pull requests are welcome. Keep it small, local and contained: Ember should always run on a laptop and never touch the host. And keep the rule: no biological number in the code, only genes.

## License

[MIT](LICENSE)
