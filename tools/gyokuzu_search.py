#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Search every gyokuzu draft for a mate and report the first move.

    python tools/gyokuzu_search.py [--max-ply 9] [--timeout 5] [--only 1,2]

The gyokuzu boards are fully transcribed (no `?`), so a failed mate search means
either a long mate or a wrong board; this tool separates the two by reporting
timeouts.  Results are printed one line per figure and are not written anywhere.
"""
import argparse
import glob
import io
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import validate  # noqa: E402
from mate_search import Search  # noqa: E402

DRAFTS = os.path.join(ROOT, "collections", "edo", "gyokuzu", "drafts")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--max-ply", type=int, default=9)
    ap.add_argument("--timeout", type=float, default=5.0)
    ap.add_argument("--nodes", type=int, default=2000000)
    ap.add_argument("--only", default="")
    args = ap.parse_args(argv)
    only = set(int(v) for v in args.only.split(",") if v.strip())

    found = timeout = failed = 0
    for p in sorted(glob.glob(os.path.join(DRAFTS, "*.json"))):
        rec = json.load(io.open(p, encoding="utf-8"))
        num = rec.get("number")
        if only and num not in only:
            continue
        bd, errs = validate.parse_sfen(rec["sfen"])
        if errs:
            print("%3d  BAD sfen %s" % (num, errs))
            failed += 1
            continue
        result = None
        hit_timeout = False
        deadline = time.monotonic() + args.timeout
        for ply in range(1, args.max_ply + 1, 2):
            se = Search(ply, args.timeout, args.nodes, 200000, deadline=deadline)
            st, pv = se.dfs(bd, ply)
            if st is True:
                result = (ply, pv)
                break
            if se.timed_out:
                hit_timeout = True
                break
        if result:
            found += 1
            print("%3d  mate %2d  %s" % (num, result[0], result[1][0]))
        elif hit_timeout:
            timeout += 1
            print("%3d  timeout at %d plies" % (num, args.max_ply))
        else:
            failed += 1
            print("%3d  no mate up to %d" % (num, args.max_ply))
    print("found %d  timeout %d  none %d" % (found, timeout, failed))
    return 0


if __name__ == "__main__":
    sys.exit(main())
