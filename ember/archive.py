"""Putting an Ember away, and bringing it back.

``newborn`` moves everything that belongs to the living individual (its DNA, weights, state
and life log) into ``archive/`` in Ember's home: nothing is deleted. The next start finds no
one and a new Ember is born, which waits for its setup. ``restore`` brings one back and puts
the living one away first.

The family tree, the parent's token usage and downloaded models stay: they belong to the
home, not to one individual. Ember must not be running: ``tools/emberctl.py`` stops it first.
"""
from __future__ import annotations

import json
import shutil
import time
from pathlib import Path


def _read(path: Path) -> dict:
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return {}


def living(home: Path) -> dict | None:
    """Who lives here now: name, fingerprint and its files."""
    state = _read(home / "current.json")
    if not state.get("dna"):
        return None
    fp = state["dna"].removeprefix("dna_").removesuffix(".json")
    names = ("current.json", state["dna"], f"brain_{fp}", "life.log.jsonl")
    return {"name": state.get("name"), "fingerprint": fp, "language": state.get("language"),
            "files": [n for n in names if (home / n).exists()]}


def newborn(home: Path) -> dict | None:
    """Put the living Ember into the archive. Returns what was put away, or None."""
    who = living(home)
    if who is None:
        return None
    label = f"{time.strftime('%Y%m%d-%H%M%S')}_{who['fingerprint']}"
    box = home / "archive" / label
    part = box.with_name(label + ".part")
    part.mkdir(parents=True)
    moved = []
    try:
        for n in who["files"]:
            shutil.move(home / n, part / n)
            moved.append(n)
        (part / "about.json").write_text(json.dumps({**who, "archived_at": time.time()}, ensure_ascii=False, indent=2))
        part.rename(box)
    except OSError:
        for n in moved:                        # all or nothing
            shutil.move(part / n, home / n)
        raise
    return {**who, "archive": label}


def archives(home: Path) -> list[dict]:
    box = home / "archive"
    return [{"archive": d.name, **{k: v for k, v in _read(d / "about.json").items() if k != "files"}}
            for d in (sorted(box.iterdir()) if box.exists() else []) if (d / "about.json").exists()]


def restore(home: Path, label: str) -> dict:
    """Bring an archived Ember back. The one living now is put away first."""
    if label not in {a["archive"] for a in archives(home)}:
        raise ValueError(f"no such archive: {label}")
    box = home / "archive" / label
    about = _read(box / "about.json")
    away = newborn(home)
    for n in about["files"]:
        shutil.move(box / n, home / n)
    shutil.rmtree(box)
    return {"restored": about.get("name"), "fingerprint": about["fingerprint"], "put_away": away}
