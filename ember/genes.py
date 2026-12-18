"""Genes: every biological number Ember lives by, inherited and free to evolve.

Nothing biological is a constant in the code. How fast sleep pressure builds,
how long a chemical lingers, how strongly a touch arouses it, how fast it gets
used to a stimulus, how hungry it gets: each is a gene. An individual draws its
genes at birth (from its CPU-jitter seed), a child gets a mix of its parents'
genes with mutation (``mix``), and the life it leads then moves the values that
experience can move (the receptor weights in ``senses.py``, its stress, its
hunger) moment by moment.

What stays fixed is the *range of the first generation*: the species. A species
has to start somewhere; these ranges are that starting point, chosen so the
first generation lives the way the earlier hand-set values did (Borbely's sleep
constants, a fly-like heart, three meals a day). From the second generation on,
mutation can move a gene outside its first-generation range (up to one range
width either side), so the species can drift.
"""
from __future__ import annotations

import random

DIALS = ("dopamine", "octopamine", "unease")
# what the sense organs report about one moment (see senses.py)
FEATURES = ("touch", "words", "sweet", "bitter", "learning", "novelty", "harsh", "kind", "warming", "cooling",
            "scent", "strange_song", "familiar_song", "loud", "looming", "drift")
BODY_STATE = ("fatigue", "hunger", "stress")

# innate wiring: feature -> dial, first-generation range. Not listed: (-0.05, 0.05),
# a faint connection that evolution or experience can grow.
WIRING = {
    ("touch", "octopamine"): (0.25, 0.45),      # being written to wakes it up
    ("words", "octopamine"): (0.05, 0.2),
    ("sweet", "dopamine"): (0.3, 0.8),          # nourishing news: sweet cells -> reward
    ("bitter", "unease"): (0.3, 0.7),           # news that contradicts what it knows
    ("bitter", "dopamine"): (-0.3, 0.0),
    ("learning", "dopamine"): (2.0, 4.0),       # surprise that fell: a good question
    ("novelty", "unease"): (1.0, 2.0),          # far less expected than usual
    ("novelty", "octopamine"): (0.1, 0.4),
    ("harsh", "unease"): (0.4, 0.8),            # the parent hears a harsh tone
    ("kind", "unease"): (-0.7, -0.3),           # kindness settles it (inhibition)
    ("kind", "dopamine"): (0.0, 0.2),
    ("warming", "unease"): (0.3, 0.7),          # the machine heating up: the warm cells fire
    ("warming", "octopamine"): (-0.3, -0.05),   # and it slows down
    ("cooling", "dopamine"): (0.05, 0.2),       # cooling off feels good
    ("cooling", "unease"): (-0.4, -0.1),
    ("scent", "octopamine"): (0.1, 0.3),        # something familiar is coming: it turns toward it
    ("scent", "dopamine"): (0.0, 0.15),
    ("strange_song", "unease"): (0.2, 0.5),     # a typing rhythm far from its parent's
    ("strange_song", "octopamine"): (0.1, 0.4),
    ("familiar_song", "unease"): (-0.3, -0.05), # its parent's rhythm calms it
    ("loud", "octopamine"): (0.05, 0.2),        # longer words than usual
    ("looming", "unease"): (0.5, 1.0),          # many eyes firing hard at once: a shadow
    ("looming", "octopamine"): (0.2, 0.5),
    ("drift", "octopamine"): (0.05, 0.15),      # the subject slowly moving: something to follow
    ("drift", "dopamine"): (0.05, 0.2),
}
# how the body's state at the moment scales each dial's response: gain = exp(sum m * state)
MODULATION = {
    ("fatigue", "octopamine"): (-1.0, -0.2),    # a tired fly is harder to rouse
    ("hunger", "octopamine"): (0.1, 0.6),       # a hungry one is jumpier
    ("stress", "octopamine"): (0.0, 0.5),
    ("hunger", "dopamine"): (0.2, 0.8),         # food means more when hungry
    ("fatigue", "dopamine"): (-0.5, 0.0),
    ("stress", "unease"): (0.2, 0.8),           # an anxious state amplifies bad news
    ("fatigue", "unease"): (0.0, 0.5),
}

SPECIES: dict[str, tuple[float, float]] = {
    # --- heart -----------------------------------------------------------------------
    "bpm_rest": (50.0, 72.0),
    "heart_asleep": (0.5, 0.7),          # sleeping heart, share of resting rate
    "heart_stress": (0.6, 1.0), "heart_fatigue": (0.2, 0.4),
    "heart_arousal": (0.25, 0.45), "heart_unease": (0.2, 0.4),
    # --- sleep (two-process model) --------------------------------------------------------
    "sleep_threshold": (0.55, 0.65), "wake_threshold": (0.14, 0.2),
    "circadian_amp": (0.1, 0.16),
    "tau_rise": (0.65, 0.85),            # Ember days for sleep pressure to build
    "tau_fall": (0.16, 0.22),            # Ember days for it to drain
    "exhaustion": (0.92, 0.98),          # past this it sleeps even in the afternoon
    "wake_zone": (0.1, 0.16),            # inner-clock level above which it does not doze off
    "arousal_hold": (0.4, 0.6),          # octopamine above this holds sleep off
    "effort_base": (0.55, 0.75), "effort_work": (0.2, 0.4), "effort_host": (0.1, 0.3),
    "effort_resilience": (0.3, 0.5),
    "effort_heat": (0.3, 0.8),           # how much warmth tires it
    # --- temperature (thermosensation) ----------------------------------------------------
    "pref_celsius": (45.0, 60.0),        # the machine temperature it likes best
    "temp_tolerance": (6.0, 14.0),       # degrees away from that before it is half bothered
    "heat_stress": (0.3, 0.6),           # stress floor when too warm
    "heat_aversion": (1.5, 3.0),         # chance to rest instead of practising = warm ** this
    "heat_dull": (0.5, 1.5),             # warmth dulls learning: rate * exp(cool_keen*cool - heat_dull*warm)
    "cool_keen": (0.1, 0.4),
    "work_awake": (0.3, 0.5), "work_thinking": (0.4, 0.6), "work_practising": (0.5, 0.7),
    "work_feeding": (0.5, 0.7), "work_exploring": (0.5, 0.7), "work_learning": (0.9, 1.1),
    "effort_message": (0.002, 0.004),   # sleep pressure a message adds
    # --- stress ---------------------------------------------------------------------------
    "stress_recovery_awake": (0.2, 0.3), "stress_recovery_asleep": (0.07, 0.13),   # Ember days
    "time_stress": (0.4, 0.6),           # how much time rushing by weighs on it
    "rude_awakening": (0.2, 0.4),        # stress of being woken, times its sleep pressure
    # --- chemistry ------------------------------------------------------------------------
    "half_dopamine": (140.0, 220.0), "half_octopamine": (70.0, 110.0), "half_unease": (240.0, 360.0),
    # --- senses ---------------------------------------------------------------------------
    "habituation_rate": (0.1, 0.35),     # how fast a repeated stimulus loses its effect
    "habituation_recovery": (120.0, 480.0),   # seconds for that to wear off by half
    "sensitisation_gain": (0.3, 0.8),    # a bad moment makes the next responses stronger
    "sensitisation_half": (180.0, 600.0),
    "plasticity": (0.02, 0.08),          # how fast receptor weights learn what predicts what
    "eligibility_half": (30.0, 120.0),   # how long a stimulus stays linked to what follows
    "rewiring_per_night": (0.05, 0.15),  # in sleep, learned weights drift back toward the innate
    "surprise_adapt": (0.05, 0.15),      # how fast "usual surprise" follows what it hears
    # --- hunger ---------------------------------------------------------------------------
    "hunger_rate": (2.4, 3.6),           # per Ember day awake: about three meals
    "sleep_metabolism": (0.2, 0.4),      # hunger builds slower asleep
    "satiety": (0.5, 0.8),               # how much one answered question fills it
    "appetite": (2.0, 4.0),              # chance to go looking for food = hunger ** appetite
    "reward_margin": (0.01, 0.05),       # how much surer it must be for a question to count
    # --- smell and hearing (antenna.py) -------------------------------------------------------
    "smell_threshold": (1.0, 3.0),       # scent = closeness ** this: higher needs a closer scent
    "rhythm_adapt": (0.02, 0.08),        # how fast it learns its parent's typing rhythm
    "hearing_acuity": (0.5, 2.0),        # strange = z / (z + this): lower hears smaller changes
    "orient_seconds": (2.0, 6.0),        # how long it stays turned toward a scent
    # --- vision (eye.py) -------------------------------------------------------------------------
    "ommatidia": (24.0, 96.0),           # how many small eyes split the meaning of a message
    "eye_spread": (0.1, 0.4),            # how different their sensitivities are (log-normal spread)
    "loom_sharpness": (2.0, 4.0),        # looming = mean(r ** this): only strong firing at once adds up
    # --- exploration --------------------------------------------------------------------------
    "boldness": (0.5, 2.0),              # chance to explore = calm ** (1 / boldness): cautious or adventurous
    "explore_step": (0.2, 1.0),          # how far past what it knows it steps (surprise, and years ahead)
    # --- grooming order in sleep ----------------------------------------------------------------
    "groom_use": (0.5, 1.5),             # weight of how much a trace was used today
    "groom_taste": (0.2, 1.0),           # weight of how it tasted (sweet first, bitter last)
    # --- escape and avoidance (avoidance.py) ----------------------------------------------------
    "startle": (0.15, 0.35),             # one moment's unease drive above this: it flinches
    "startle_seconds": (1.0, 4.0),       # how long a flinch keeps learning stopped
    "avoid_half": (300.0, 1200.0),       # seconds for an avoidance mark to fade by half
    "avoid_repeat": (2.0, 4.0),          # marked this many times: trained in as lasting avoidance in sleep
    # --- taste (taste.py) ------------------------------------------------------------------
    "bitter_caution": (0.3, 0.8),        # a bitter fact is pressed in this much more lightly
    "bitter_doubt": (1.0, 3.0),          # chance to hold a once-heard bitter trace a night = bitter ** this
    # --- learning -------------------------------------------------------------------------
    "cortex_plasticity": (0.8, 1.25),    # learning rate multiplier
    "practice_lr": (0.4, 0.6),
    "practice_today": (4.0, 12.0),       # more traces today -> more going over them
    "overhear": (0.1, 0.3),
    "imprint": (1.5, 2.5),               # a fact heard: how strongly it is pressed in at once
    "replay_ratio": (1.0, 3.0),          # replayed answers per new trace at night
    "rest_below": (0.05, 0.15),          # below this capacity it rests instead of practising
    # --- brain growth (growth.py) --------------------------------------------------------------
    "quiet_level": (0.05, 0.15),         # a neuron firing below this share of its layer's mean is quiet
    "prune_share": (0.01, 0.04),         # at most this share of a layer is pruned a night
    "growth_threshold": (0.95, 1.15),    # crowding above this grows the brain
    "growth_share": (0.05, 0.15),        # new neurons per growth, share of the layer
    "width_limit": (1.5, 2.5),           # layers can grow to this many times their birth width
    "depth_limit": (1.0, 3.0),           # then up to this many new layers
    "neuromod": (0.3, 0.8),              # how much octopamine turns up the grown part
    # --- mood -----------------------------------------------------------------------------
    "lonely_days": (2.0, 4.0),
    "mood_lonely": (0.5, 0.7), "mood_time": (0.35, 0.55), "mood_joy": (0.5, 0.7),
    "mood_stress": (0.4, 0.6), "mood_curiosity": (0.1, 0.3),
    # --- voice ----------------------------------------------------------------------------
    "temp_base": (0.5, 0.7), "temp_stress": (0.4, 0.6), "temp_arousal": (0.1, 0.2), "temp_unease": (0.15, 0.25),
}
for f in FEATURES:
    for d in DIALS:
        SPECIES[f"w_{f}_{d}"] = WIRING.get((f, d), (-0.05, 0.05))
for s in BODY_STATE:
    for d in DIALS:
        SPECIES[f"m_{s}_{d}"] = MODULATION.get((s, d), (-0.1, 0.1))

POSITIVE = {k for k, (lo, hi) in SPECIES.items() if lo >= 0 and not k.startswith(("w_", "m_"))}


def draw(rng: random.Random) -> dict[str, float]:
    """A first-generation individual: each gene anywhere in the species range."""
    return {k: round(rng.uniform(lo, hi), 5) for k, (lo, hi) in SPECIES.items()}


def _viable(k: str, v: float) -> float:
    lo, hi = SPECIES[k]
    w = hi - lo
    v = max(lo - w, min(hi + w, v))
    return max(v, 1e-4) if k in POSITIVE else v


def mix(a: dict, b: dict, rng: random.Random, mutation: float = 0.1) -> dict[str, float]:
    """A child: each gene from one parent, and now and then a mutation."""
    out = {}
    for k, (lo, hi) in SPECIES.items():
        v = rng.choice((a.get(k, (lo + hi) / 2), b.get(k, (lo + hi) / 2)))
        if rng.random() < mutation:
            v += rng.gauss(0.0, 0.15 * (hi - lo))
        out[k] = round(_viable(k, v), 5)
    return out


def complete(genes: dict | None, rng: random.Random) -> dict[str, float]:
    """Genes of an older DNA file, with any gene added since drawn for it now."""
    genes = dict(genes or {})
    for k, (lo, hi) in SPECIES.items():
        if k not in genes:
            genes[k] = round(rng.uniform(lo, hi), 5)
    return genes


def midpoint() -> dict[str, float]:
    """The middle of the species range (a body built without DNA, e.g. in tests)."""
    return {k: (lo + hi) / 2 for k, (lo, hi) in SPECIES.items()}
