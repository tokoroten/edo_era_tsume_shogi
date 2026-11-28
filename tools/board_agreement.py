#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check every transcribed board against the ink on its recorded frame.

    python tools/board_agreement.py gyokuzu [--min 40] [--only 3,7]

For each draft with `source.frame`, the board is warped with the recorded
corners and the cell ink is compared with the SFEN's occupied squares (after
the mirror the frame asks for).  A low score does not prove the board wrong
(faded pages score low too), but a high score supports it; figures under
``--min`` are listed for a re-read.
"""
import argparse
import glob
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import board_cell_ink as b  # noqa: E402

BASES = {
    "seimyo": ("edo", "seimyo"),
    "kanju": ("meiji", "kanju"),
    "gyokuzu": ("edo", "gyokuzu"),
    "meijin": ("taisho", "meijin"),
}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("collection", choices=sorted(BASES))
    ap.add_argument("--min", type=int, default=40,
                    help="report figures scoring below this many cells")
    ap.add_argument("--only", default="")
    args = ap.parse_args(argv)
    only = set(int(v) for v in args.only.split(",") if v.strip())

    base = BASES[args.collection]
    drafts = os.path.join(ROOT, "collections", base[0], base[1], "drafts")
    low = []
    total = 0
    for p in sorted(glob.glob(os.path.join(drafts, "*.json"))):
        rec = json.load(io.open(p, encoding="utf-8"))
        num = rec.get("number")
        if only and num not in only:
            continue
        if "?" in rec["sfen"].split()[0]:
            continue
        frame = (rec.get("source") or {}).get("frame")
        if not frame:
            print("%3d  no frame" % num)
            continue
        total += 1
        c = frame["corners"]
        corners = [(c[0], c[1]), (c[2], c[3]), (c[4], c[5]), (c[6], c[7])]
        im = b.fetch(frame["pid"], frame["rid"], "pct:0,0,100,100", 2000)
        sq = b.warp(im, "pct:0,0,100,100", corners, side=900)
        cells = b.ink_matrix(sq, side=900)
        grid = b.sfen_grid(rec["sfen"])
        if frame.get("mirror"):
            grid = b.mirror_grid(grid)
        ok, cells_total = b.agreement(cells, grid)
        if ok < args.min:
            low.append((num, ok))
        print("%3d  %d/%d" % (num, ok, cells_total))
    print("checked %d  below %d: %s" % (total, args.min, low))
    return 0


if __name__ == "__main__":
    sys.exit(main())
