#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fit a board frame and the printed orientation to a draft's known board.

    python tools/fitframe.py 935873 R0000011 meijin:13 --box 13,45,35,86

The box is a rough guess in page percent.  The tool searches a small grid of
frames inside it and, for every one, compares the cell ink against all eight
symmetries of the draft's occupied squares.  It prints the best score per
symmetry (rot0 = the print already matches the draft, rot0m = the print is
mirrored, rot90/270 = the print is rotated 90 degrees).

Why this exists
---------------
The meijin volume prints its boards from the defender's side: file 1 is the
leftmost column.  A draft in standard SFEN coordinates therefore matches the
ink only after a left-right reflection (rot0m).  Checking a figure against the
scan this way catches a board that was transcribed without the reflection, and
also gives the frame that `board_cell_ink.py` and `cellsheet.py` need.
"""
import argparse
import io
import json
import os
import re
import sys
import time
import urllib.request

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import board_cell_ink as b  # noqa: E402

UA = {"User-Agent": "edo-tsume-repro/1.0"}
BASES = {
    "seimyo": ("edo", "seimyo"),
    "kanju": ("meiji", "kanju"),
    "gyokuzu": ("edo", "gyokuzu"),
    "meijin": ("taisho", "meijin"),
    "shiroto": ("taisho", "shiroto"),
}


def fetch(pid, rid, width=2400):
    url = "https://dl.ndl.go.jp/api/iiif/%s/%s/pct:0,0,100,100/%d,/0/default.jpg" % (
        pid, rid, width)
    last = None
    for _ in range(6):
        try:
            req = urllib.request.Request(url, headers=UA)
            return Image.open(io.BytesIO(
                urllib.request.urlopen(req, timeout=300).read())).convert("L")
        except Exception as exc:  # transient 500s from the IIIF server
            last = exc
            time.sleep(3)
    raise last


def symmetries(grid):
    g = np.array([[1 if c else 0 for c in row] for row in grid], dtype=bool)
    out = {}
    for k in range(4):
        r = np.rot90(g, k)
        out["rot%d" % (90 * k)] = r
        out["rot%dm" % (90 * k)] = np.fliplr(r)
    return out


def load(spec, number):
    base = BASES[spec]
    p = os.path.join(ROOT, "collections", base[0], base[1],
                     "drafts", "%03d.json" % number)
    return json.load(io.open(p, encoding="utf-8"))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("pid")
    ap.add_argument("rid")
    ap.add_argument("spec", help="collection:number, e.g. meijin:13")
    ap.add_argument("--box", default="13,45,35,86",
                    help="rough frame in page percent: x0,y0,x1,y1")
    ap.add_argument("--width", type=int, default=8,
                    help="search points per axis step (default 8)")
    args = ap.parse_args(argv)

    coll, num = args.spec.split(":")
    rec = load(coll, int(num))
    if "?" in rec["sfen"].split()[0]:
        print("draft board has ?; nothing to fit")
        return 2
    grid = b.sfen_grid(rec["sfen"])
    x0, y0, x1, y1 = [float(v) for v in args.box.split(",")]
    im = fetch(args.pid, args.rid)
    cands = symmetries(grid)
    best = {}
    n = max(3, args.width)
    for fx in np.linspace(-0.9, 0.9, n + 1):
        for fy in np.linspace(-0.8, 0.8, n):
            sq = b.warp(im, "pct:0,0,100,100",
                        [(x0 + fx, y0 + fy), (x1 + fx, y0 + fy),
                         (x1 + fx, y1 + fy), (x0 + fx, y1 + fy)], side=900)
            cells = b.ink_matrix(sq, side=900)
            for name, g in cands.items():
                ok, total = b.agreement(cells, g.tolist())
                if name not in best or ok > best[name][0]:
                    best[name] = (ok, total, fx, fy)
    for name, (ok, total, fx, fy) in sorted(
            best.items(), key=lambda kv: -kv[1][0]):
        print("%-6s %2d/%d  dx=%+.1f dy=%+.1f" % (name, ok, total, fx, fy))
    return 0


if __name__ == "__main__":
    sys.exit(main())
