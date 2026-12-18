"""Command line entry point.

    python -m ember serve          # web API for the space interface (port 8000)
    python -m ember gui            # desktop window with the nebula face
    python -m ember run --beats 20 # headless life loop
    python -m ember face -o me.png # draw a face for a newborn (or --dna file)
"""
from __future__ import annotations

import argparse
import json
import logging
import sys

from .config import Config
from .dna import DNA
from .life import Life
from .nebula import save_face


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="ember", description="Ember: a digital life of small models")
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="run the life loop headless")
    r.add_argument("--beats", type=int, default=None, help="stop after N heartbeats")
    r.add_argument("--fast", action="store_true", help="don't sleep between beats")
    r.add_argument("--dna", help="continue a saved individual (dev mode)")

    f = sub.add_parser("face", help="render a nebula face PNG")
    f.add_argument("-o", "--out", default="face.png")
    f.add_argument("--dna", help="DNA JSON file; default: a newborn")
    f.add_argument("--age", type=float, default=10.0, help="age in years (young = blurry)")
    f.add_argument("--size", type=int, default=512)

    g = sub.add_parser("gui", help="open the desktop window")
    g.add_argument("--dna", help="DNA JSON file; default: a newborn")

    sv = sub.add_parser("serve", help="serve the web API for the space interface")
    sv.add_argument("--host", default=None)
    sv.add_argument("--port", type=int, default=None)

    args = p.parse_args(argv)
    cfg = Config()
    logging.basicConfig(level=logging.INFO, format="%(message)s")

    if args.cmd == "run":
        life = Life(cfg, DNA.load(args.dna) if args.dna else None)
        life.run(beats=args.beats, realtime=not args.fast)
        print(json.dumps(life.snapshot(), indent=2))
    elif args.cmd == "face":
        dna = DNA.load(args.dna) if args.dna else DNA.birth(cfg.mode)
        save_face(dna, args.out, args.size, args.age)
        print(f"{dna.fingerprint} -> {args.out}")
    elif args.cmd == "serve":
        from .server import serve
        cfg.host = args.host or cfg.host
        cfg.port = args.port or cfg.port
        serve(cfg)
    elif args.cmd == "gui":
        from .gui import run_gui
        run_gui(cfg, args.dna)
    return 0


if __name__ == "__main__":
    sys.exit(main())
