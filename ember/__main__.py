"""Command line entry point.

    python -m ember serve          # Ember itself: life, language model and its API (port 8000)
    python -m ember api            # the HTTP gateway in front of it (Docker: the "api" service)
    python -m ember gui            # desktop window with the nebula face
    python -m ember run --beats 20 # headless life loop
    python -m ember face -o me.png # draw a face for a newborn (or --dna file)
    python -m ember newborn        # put the living Ember away; the next start is a new one
    python -m ember archives       # the Embers that were put away
    python -m ember restore NAME   # bring one back
"""
from __future__ import annotations

import argparse
import json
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

    ap = sub.add_parser("api", help="HTTP gateway that forwards /api/* to Ember (EMBER_MODEL_URL)")
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=8000)

    sub.add_parser("newborn", help="archive the living Ember so the next start is a newborn (stop Ember first)")
    sub.add_parser("archives", help="list archived Embers")
    rs = sub.add_parser("restore", help="bring an archived Ember back (stop Ember first)")
    rs.add_argument("archive")

    args = p.parse_args(argv)
    if args.cmd == "api":
        from .gateway import serve_gateway
        serve_gateway(args.host, args.port)
        return 0
    cfg = Config()
    if args.cmd in ("newborn", "archives", "restore"):
        from . import archive
        try:
            out = (archive.newborn(cfg.home) if args.cmd == "newborn" else
                   archive.archives(cfg.home) if args.cmd == "archives" else
                   archive.restore(cfg.home, args.archive))
        except ValueError as e:
            print(e, file=sys.stderr)
            return 1
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0
    from . import journal
    journal.setup()

    if args.cmd == "run":
        life = Life(cfg, DNA.load(args.dna) if args.dna else None)

        def write(ev: dict) -> None:
            text = journal.line(ev, life.clock_text())
            if text:
                journal.log.info("%s", text)
        life.listeners.append(write)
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
