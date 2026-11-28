# -*- coding: utf-8 -*-
"""Warp a board and report ink per cell, then montage the occupied cells.

    python readboard.py PID RID x0 y0 x1 y1 out.png [thr] [perrow]

x0/y0/x1/y1 are page percent of the grid's four corners.  Prints a 9x9 ink
matrix (percent, rounded) and every cell above ``thr`` (default 8), row by row.
The montage shows those cells enlarged with their coordinates, five per row.
"""
import os
import sys
import time
import urllib.request

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, r"E:\GitHub\edo_era_tsume_shogi\tools")
import board_cell_ink as b

UA = {"User-Agent": "edo-tsume-repro/1.0"}
KAN = u"一二三四五六七八九"


def fetch(pid, rid, width):
    url = "https://dl.ndl.go.jp/api/iiif/%s/%s/pct:0,0,100,100/%d,/0/default.jpg" % (
        pid, rid, width)
    last = None
    for _ in range(6):
        try:
            req = urllib.request.Request(url, headers=UA)
            return Image.open(__import__("io").BytesIO(
                urllib.request.urlopen(req, timeout=300).read())).convert("L")
        except Exception as exc:
            last = exc
            time.sleep(3)
    raise last


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("pid")
    ap.add_argument("rid")
    ap.add_argument("x0", type=float, help="left edge, page percent")
    ap.add_argument("y0", type=float, help="top edge, page percent")
    ap.add_argument("x1", type=float, help="right edge, page percent")
    ap.add_argument("y1", type=float, help="bottom edge, page percent")
    ap.add_argument("out", help="montage png")
    ap.add_argument("thr", type=float, nargs="?", default=8.0,
                    help="ink percent above which a cell is occupied")
    ap.add_argument("perrow", type=int, nargs="?", default=5)
    args = ap.parse_args(argv)
    pid, rid = args.pid, args.rid
    x0, y0, x1, y1 = args.x0, args.y0, args.x1, args.y1
    out, thr, perrow = args.out, args.thr, args.perrow

    im = fetch(pid, rid, 2400)
    region = "pct:0,0,100,100"
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    sq = b.warp(im, region, corners, side=1800)
    cells = b.ink_matrix(sq)
    occ = []
    for r in range(9):
        line = []
        for i in range(9):
            v = cells[r][i] * 100
            line.append("%4.0f" % v)
            if v >= thr:
                # i is column from the left; file = 9 - i
                occ.append((9 - i, r + 1, v))
        print("r%d %s" % (r + 1, "".join(line)))
    print("occupied:", " ".join("%d%s(%.0f)" % (f, KAN[r - 1], v) for f, r, v in occ))

    box, pad = 300, 26
    rows = (len(occ) + perrow - 1) // perrow
    sheet = Image.new("RGB", (perrow * (box + pad) + pad,
                              rows * (box + pad) + pad), "white")
    d = ImageDraw.Draw(sheet)
    face = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 24)
    cell = sq.size[0] / 9.0
    for k, (f, r, v) in enumerate(occ):
        i = 9 - f
        cx = sq.crop((int(i * cell), int((r - 1) * cell),
                      int((i + 1) * cell), int(r * cell)))
        cx = cx.resize((box, box), Image.LANCZOS)
        ox = pad + (k % perrow) * (box + pad)
        oy = pad + (k // perrow) * (box + pad)
        sheet.paste(cx.convert("RGB"), (ox, oy))
        d.text((ox + 4, oy - 22), "%d%s" % (f, KAN[r - 1]), fill=(180, 30, 30),
               font=face)
        d.rectangle([ox, oy, ox + box, oy + box], outline=(180, 30, 30))
    sheet.save(out)
    print("wrote", out, sheet.size)


if __name__ == "__main__":
    main()
