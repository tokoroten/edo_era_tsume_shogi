# -*- coding: utf-8 -*-
"""replay_solutions.py — replay 正本 solution lines with the stdlib validator.

The 正本 collections (将棋図巧 / 将棋無双) ship a complete USI solution per
problem.  This tool replays it and requires

    * every move to be legal, and
    * the final position to be mate, or

    * the final position to be mate up to 無駄合い: every defender reply is a
      futile interposition that the attacker answers with mate-in-1
      (``validate.futile_analysis`` + ``validate.exhaustive_mate_in_1``).

The 無駄合い clause matters: many classical solutions stop at the mate threat
and let the defender throw pieces in.  Without it, valid lines look broken.

Usage:
    python tools/replay_solutions.py
    python tools/replay_solutions.py --list
    python tools/replay_solutions.py --check   # exit 1 on any failure
"""
import argparse
import glob
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import validate  # noqa: E402

COLLS = ["edo/zukou", "edo/musou"]


def replay(rec):
    sol = rec.get("solution_usi") or []
    if not sol:
        return "no solution"
    bd, err = validate.parse_sfen(rec["sfen"])
    if err:
        return "sfen: %s" % err[0]
    pos = bd.clone()
    for i, usi in enumerate(sol):
        e = validate.apply_usi(pos, usi)
        if e:
            return "move %d (%s): %s" % (i + 1, usi, e)
    if validate.is_mate(pos):
        return None
    futile, _ = validate.futile_analysis(pos)
    mate1, _ = validate.exhaustive_mate_in_1(pos)
    if futile and mate1:
        return None
    return "final position is not mate"


def main(argv):
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args(argv)
    if "--help" in argv or "-h" in argv:
        print(__doc__.strip())
        return 0
    total = 0
    failed = []
    for coll in COLLS:
        paths = sorted(glob.glob(os.path.join(ROOT, "collections", coll,
                                              "problems", "*.json")))
        for path in paths:
            rec = json.load(io.open(path, encoding="utf-8"))
            total += 1
            problem = replay(rec)
            if problem:
                failed.append((coll, rec["number"], problem))
            elif args.list:
                print("%s %3d ok" % (coll, rec["number"]))
    print("replayed %d solutions; failures %d" % (total, len(failed)))
    for f in failed:
        print("  %s %s: %s" % f)
    return 1 if (failed and args.check) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
