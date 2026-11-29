# -*- coding: utf-8 -*-
"""verify_pv.py — replay every published DF-PN line with the stdlib validator.

`docs/<collection>-dfpn.txt` is the machine-readable proof index.  This tool
re-reads each MATE row, replays the principal variation on the transcribed
board with ``validate.apply_usi`` (the independent stdlib move generator), and
requires that

    * every move in the line is legal,
    * the final position is mate, and
    * the line is no longer than the recorded proof depth.

It needs no external engine, so CI can run it.

Usage:
    python tools/verify_pv.py            # check all collections
    python tools/verify_pv.py --list     # print every checked figure
"""
import argparse
import glob
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import validate  # noqa: E402

COLLS = {
    "meijin": "taisho/meijin",
    "shiroto": "taisho/shiroto",
    "gyokuzu": "edo/gyokuzu",
    "seimyo": "edo/seimyo",
    "kanju": "meiji/kanju",
}


def check():
    problems = []
    checked = 0
    for name, coll in sorted(COLLS.items()):
        path = os.path.join(ROOT, "docs", "%s-dfpn.txt" % name)
        if not os.path.exists(path):
            continue
        for line in io.open(path, encoding="utf-8"):
            m = re.match(r"\s*(\d+)\s+MATE\s+proof=(\d+)\s+nodes=\d+\s+(.*)",
                         line.rstrip())
            if not m:
                continue
            num = int(m.group(1))
            proof = int(m.group(2))
            pv = m.group(3).split()
            draft = os.path.join(ROOT, "collections", coll, "drafts",
                                 "%03d.json" % num)
            rec = json.load(io.open(draft, encoding="utf-8"))
            bd, err = validate.parse_sfen(rec["sfen"])
            if err:
                problems.append((name, num, "sfen: %s" % err[0]))
                continue
            pos = bd.clone()
            ok = True
            for i, usi in enumerate(pv):
                e = validate.apply_usi(pos, usi)
                if e:
                    problems.append((name, num, "move %d (%s): %s"
                                     % (i + 1, usi, e)))
                    ok = False
                    break
            if not ok:
                continue
            checked += 1
            if not validate.is_mate(pos):
                problems.append((name, num, "final position is not mate"))
            if len(pv) > proof:
                problems.append((name, num, "pv longer than proof"))
    return checked, problems


def main(argv):
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args(argv)
    if "--help" in argv or "-h" in argv:
        print(__doc__.strip())
        return 0
    checked, problems = check()
    print("checked %d mate lines; problems %d" % (checked, len(problems)))
    for p in problems:
        print("  %s %s: %s" % p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
