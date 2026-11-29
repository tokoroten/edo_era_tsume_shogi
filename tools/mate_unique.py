# -*- coding: utf-8 -*-
"""Check that a proven mate has a unique first move (tsume uniqueness).

For every draft whose notes record "深さDで詰み證明", enumerate the attacker's
checking moves at the root and test each one for a mate within D-1 further
plies.  Reports:

    unique   exactly one first move mates
    multiple n first moves mate (the position is not a well-posed tsume)
    broken   no first move mates (the recorded depth does not reproduce)

Usage:
    python tools/mate_unique.py --collection shiroto
    python tools/mate_unique.py --collection shiroto --out docs/shiroto-unique.txt

Options:
    --collection NAME  directory under collections/taisho/ (or a path)
    --timeout SEC      budget per candidate first move (default 4)
    --out PATH         write the report here
"""
import argparse
import glob
import io
import json
import os
import re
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


def recorded_depth(notes):
    for n in notes:
        m = re.search(r'深さ(\d+)で詰み證明', n)
        if m:
            return int(m.group(1))
    return None


def main():
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("--collection", default="shiroto")
    ap.add_argument("--timeout", type=float, default=4.0)
    ap.add_argument("--out")
    args = ap.parse_args()
    if "--help" in sys.argv or "-h" in sys.argv:
        print(__doc__.strip())
        return
    d = drafts_dir(args.collection)
    lines = []
    counts = {"unique": 0, "multiple": 0, "broken": 0, "skip": 0}
    for path in sorted(glob.glob(os.path.join(d, "*.json"))):
        rec = json.load(io.open(path, encoding="utf-8"))
        num = rec["number"]
        depth = recorded_depth(rec.get("notes") or [])
        if not depth:
            counts["skip"] += 1
            continue
        bd, err = validate.parse_sfen(rec["sfen"])
        if err:
            lines.append("%3d  SFEN ERROR" % num)
            continue
        se = Search(depth, args.timeout, 8000000, 400000)
        mates = []
        for u in se.sente_checks(bd):
            t = bd.clone()
            if validate.apply_usi(t, u) is not None:
                continue
            s2 = Search(depth - 1, args.timeout, 8000000, 400000)
            st, pv = s2.dfs(t, depth - 1)
            if st is True:
                mates.append(u)
        if len(mates) == 1:
            counts["unique"] += 1
            lines.append("%3d  unique first move: %s (depth %d)"
                         % (num, mates[0], depth))
        elif mates:
            groups = {}
            for u in mates:
                groups.setdefault(u.rstrip("+"), []).append(u)
            if len(groups) == 1:
                # promotion and non-promotion of the same move both mate
                counts["unique"] += 1
                lines.append("%3d  unique first move (with/without 成): %s (depth %d)"
                             % (num, " ".join(groups[sorted(groups)[0]]), depth))
                continue
            counts["multiple"] += 1
            lines.append("%3d  %d mating first moves: %s"
                         % (num, len(groups),
                            " ".join(sorted(groups))))
        else:
            counts["broken"] += 1
            lines.append("%3d  no mating first move at depth %d" % (num, depth))
        print(lines[-1], flush=True)
    head = ["collection: %s" % args.collection,
            "unique: %d  multiple: %d  broken: %d  skip: %d"
            % (counts["unique"], counts["multiple"], counts["broken"],
               counts["skip"]), ""]
    if args.out:
        with io.open(args.out, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(head + lines) + "\n")
        print("wrote", args.out)


if __name__ == "__main__":
    main()
