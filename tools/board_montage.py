# -*- coding: utf-8 -*-
"""Warp a board by four corners and dump a labelled 9x9 cell montage.

Reading a board cell by cell is the most reliable way to transcribe a faded
scan, but cropping errors are easy: a half-cell shift silently moves every
piece.  This helper takes the four corner percentages measured on a labelled
overlay, warps the board to a square, and tiles all 81 cells with file-rank
labels so the whole board can be checked at a glance.

Usage:
    python tools/board_montage.py PID RID "x0,y0;x1,y1;x2,y2;x3,y3" out.png

The corners are (top-left, top-right, bottom-right, bottom-left) in percent of
the page, i.e. the same numbers drawn by the overlay helper.

Options:
    --side N   warp size before tiling (default 900)
"""
import argparse
import io
import sys
import urllib.request

import numpy as np
from PIL import Image, ImageDraw, ImageFont

UA = {"User-Agent": "edo-tsume-repro/1.0"}


def fetch(pid, rid):
    u = "https://dl.ndl.go.jp/api/iiif/%s/%s/pct:0,0,100,100/full/0/default.jpg" % (pid, rid)
    return Image.open(io.BytesIO(urllib.request.urlopen(
        urllib.request.Request(u, headers=UA), timeout=300).read())).convert("L")


def warp(im, corners, side=900):
    w, h = im.size
    src = [(x / 100.0 * w, y / 100.0 * h) for x, y in corners]
    dst = [(0, 0), (side, 0), (side, side), (0, side)]
    a, b = [], []
    for (sx, sy), (dx, dy) in zip(src, dst):
        a.append([dx, dy, 1, 0, 0, 0, -sx * dx, -sx * dy])
        b.append(sx)
        a.append([0, 0, 0, dx, dy, 1, -sy * dx, -sy * dy])
        b.append(sy)
    coef = np.linalg.solve(np.array(a, dtype=np.float64),
                           np.array(b, dtype=np.float64))
    return im.transform((side, side), Image.PERSPECTIVE, coef, Image.BICUBIC)


def main():
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("pid", nargs="?")
    ap.add_argument("rid", nargs="?")
    ap.add_argument("corners", nargs="?")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--side", type=int, default=900)
    args = ap.parse_args()
    if "--help" in sys.argv or "-h" in sys.argv or not args.out:
        print(__doc__.strip())
        return
    corners = [tuple(float(v) for v in c.split(","))
               for c in args.corners.split(";")]
    if len(corners) != 4:
        raise SystemExit("need four corners: x0,y0;x1,y1;x2,y2;x3,y3")
    sq = warp(fetch(args.pid, args.rid), corners, side=args.side)
    tile, pad = 150, 8
    w = 9 * (tile + pad) + pad
    canvas = Image.new("L", (w, w), 255)
    d = ImageDraw.Draw(canvas)
    try:
        fnt = ImageFont.truetype("arial.ttf", 16)
    except Exception:
        fnt = ImageFont.load_default()
    cw = args.side / 9.0
    for r in range(9):
        for c in range(9):
            cell = sq.crop((int(c * cw), int(r * cw),
                            int(c * cw + cw), int(r * cw + cw))).resize((tile, tile))
            px = pad + c * (tile + pad)
            py = pad + r * (tile + pad)
            canvas.paste(cell, (px, py))
            d.text((px + 2, py + 2), "%d-%d" % (9 - c, r + 1), fill=0, font=fnt)
    canvas.save(args.out)
    print(canvas.size, args.out)


if __name__ == "__main__":
    main()
