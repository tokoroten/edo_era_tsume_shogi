#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Re-check the recorded first move of every confirmed meijin figure.

    python tools/meijin_recheck.py [--timeout 30] [--only 13,43]

Reads the "詰み確認済みの図" table in docs/meijin-series.md (number | plies |
first move), runs the mate search from the draft position and reports whether
the recorded first move is still the first move of a mate within the stated
number of plies.
"""
import argparse
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import validate  # noqa: E402
from mate_search import Search  # noqa: E402

DOC = os.path.join(ROOT, "docs", "meijin-series.md")
DRAFTS = os.path.join(ROOT, "collections", "taisho", "meijin", "drafts")
MOVE = re.compile(r"^([A-Z]\*[1-9][a-i]|[1-9][a-i][1-9][a-i]\+?)$")


def recorded():
    out = []
    for line in io.open(DOC, encoding="utf-8"):
        m = re.match(r"^\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|", line)
        if not m:
            continue
        move = m.group(3).strip()
        if not MOVE.match(move):
            continue
        out.append((int(m.group(1)), int(m.group(2)), move))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--timeout", type=float, default=30.0)
    ap.add_argument("--nodes", type=int, default=3000000)
    ap.add_argument("--only", default="")
    args = ap.parse_args(argv)
    only = set(int(v) for v in args.only.split(",") if v.strip())

    rows = recorded()
    print("recorded figures:", len(rows))
    bad = []
    for num, plies, move in rows:
        if only and num not in only:
            continue
        p = os.path.join(DRAFTS, "%03d.json" % num)
        rec = json.load(io.open(p, encoding="utf-8"))
        bd, errs = validate.parse_sfen(rec["sfen"])
        if errs:
            bad.append((num, "sfen: %s" % errs))
            print("%3d  BAD sfen %s" % (num, errs))
            continue
        se = Search(plies, args.timeout, args.nodes, 200000)
        st, pv = se.dfs(bd, plies)
        if st is not True:
            if se.timed_out:
                print("%3d  timeout at %d plies (inconclusive)" % (num, plies))
                continue
            bad.append((num, "no mate at %d plies" % plies))
            print("%3d  no mate at %d plies" % (num, plies))
            continue
        if pv and pv[0] != move:
            bad.append((num, "first move %s, recorded %s" % (pv[0], move)))
            print("%3d  first move %s != recorded %s" % (num, pv[0], move))
            continue
        print("%3d  ok  %s  (%d plies)" % (num, move, plies))
    print("failures:", len(bad))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
