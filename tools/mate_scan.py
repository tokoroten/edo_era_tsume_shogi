# -*- coding: utf-8 -*-
"""Scan a collection's drafts for forced mates and write a report.

For every draft whose SFEN has no '?', search increasing odd depths (1, 3, 5,
...) up to --max-depth and record the first depth that proves a mate, together
with the principal variation.  A depth that runs out of budget is reported as
"unknown" instead of "none": the tool never claims a negative it did not prove.

Usage:
    python tools/mate_scan.py --collection shiroto --out docs/shiroto-mate-scan.txt
    python tools/mate_scan.py --collection meijin --max-depth 13 --timeout 20

Options:
    --collection NAME   directory under collections/taisho/ (or a path)
    --max-depth N       deepest plies to try (default 9)
    --timeout SEC       per-depth budget (default 5)
    --out PATH          write the report here (default: stdout only)
"""
import argparse
import glob
import io
import json
import os
import sys

sys.path.insert(0, "tools")

import validate  # noqa: E402
from mate_search import Search  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def drafts_dir(name):
    p = name
    if not os.path.isdir(p):
        p = os.path.join(ROOT, "collections", "taisho", name, "drafts")
    return p


def main():
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("--collection", default="shiroto")
    ap.add_argument("--max-depth", type=int, default=9)
    ap.add_argument("--timeout", type=float, default=5.0)
    ap.add_argument("--out")
    args = ap.parse_args()
    if "--help" in sys.argv or "-h" in sys.argv:
        print(__doc__.strip())
        return
    d = drafts_dir(args.collection)
    files = sorted(glob.glob(os.path.join(d, "*.json")))
    if not files:
        print("no drafts in", d)
        return
    lines = []
    found = none = unknown = skipped = 0
    for path in files:
        with io.open(path, encoding="utf-8") as f:
            rec = json.load(f)
        sfen = rec.get("sfen") or ""
        num = rec.get("number")
        if not sfen or "?" in sfen:
            skipped += 1
            continue
        bd, err = validate.parse_sfen(sfen)
        if err:
            lines.append("%3s  SFEN ERROR: %s" % (num, err))
            continue
        result = None
        for depth in range(1, args.max_depth + 1, 2):
            se = Search(depth, args.timeout, 20000000, 800000)
            st, pv = se.dfs(bd, depth)
            if st is True:
                result = (depth, pv)
                break
            if se.timed_out:
                result = "unknown@%d" % depth
                break
        if isinstance(result, tuple):
            found += 1
            depth, pv = result
            # The pv is one branch; the true mate length is the depth that
            # proved every gote reply, so report the proof depth.
            lines.append("%3s  mate proven at depth %d: %s"
                         % (num, depth, " ".join(pv)))
        elif isinstance(result, str):
            unknown += 1
            lines.append("%3s  unknown (%s, budget %gs)" % (num, result,
                                                            args.timeout))
        else:
            none += 1
            lines.append("%3s  no mate <= %d plies (proved)"
                         % (num, args.max_depth))
        print(lines[-1], flush=True)
    head = ["collection: %s" % args.collection,
            "mates: %d  none: %d  unknown: %d  skipped: %d"
            % (found, none, unknown, skipped),
            ""]
    if args.out:
        with io.open(args.out, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(head + lines) + "\n")
        print("wrote", args.out)


if __name__ == "__main__":
    main()
