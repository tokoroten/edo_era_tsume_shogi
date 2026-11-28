#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check the recorded first moves of a collection against the boards.

    python tools/first_move_legality.py kanju
    python tools/first_move_legality.py seimyo

Each entry in docs/<collection>-first-moves.json names a piece (and whether it
is promoted) and a destination.  This tool asks whether the side to move has
any legal move of that piece to that square — from the board or as a drop.
It reports entries with no such move, which point at a misread column or board.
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

BASES = {"seimyo": ("edo", "seimyo"), "kanju": ("meiji", "kanju")}


def legal_targets(bd):
    out = set()
    me = bd.side
    for sq, p in bd.sq.items():
        if p[0] != me:
            continue
        kind, prom = p[1], p[2]
        for t in validate.pseudo_targets(bd, sq):
            # promotion is optional for a promotable piece entering the zone
            out.add((kind, prom, t))
            if not prom and kind in validate.PROMOTABLE:
                out.add((kind, True, t))
    for kind, n in bd.hand[me].items():
        if n <= 0:
            continue
        for f in range(1, 10):
            for r in range(1, 10):
                t = (f, r)
                if t in bd.sq:
                    continue
                if kind == "P" and validate.file_pawn_count(bd, me, f):
                    continue
                if r in validate.last_ranks(me, kind):
                    continue
                out.add((kind, False, t))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("collection", choices=sorted(BASES))
    args = ap.parse_args(argv)
    base = BASES[args.collection]
    moves = json.load(io.open(
        os.path.join(ROOT, "docs", "%s-first-moves.json" % args.collection),
        encoding="utf-8"))["moves"]
    bad = []
    ok = 0
    for m in moves:
        num = m["number"]
        p = os.path.join(ROOT, "collections", base[0], base[1],
                         "drafts", "%03d.json" % num)
        rec = json.load(io.open(p, encoding="utf-8"))
        bd, errs = validate.parse_sfen(rec["sfen"])
        if errs:
            bad.append((num, "sfen"))
            continue
        dest = (m["file"], m["rank"])
        want = (m["piece"], bool(m.get("promoted")), dest)
        if want in legal_targets(bd):
            ok += 1
        else:
            bad.append((num, m.get("raw"), want))
    print("legal %d  no matching legal move %d" % (ok, len(bad)))
    for b in bad[:12]:
        print("  ", b)
    return 0


if __name__ == "__main__":
    sys.exit(main())
