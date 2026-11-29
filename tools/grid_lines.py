# -*- coding: utf-8 -*-
"""Locate a shogi board's grid lines and print its per-cell ink matrix.

The older ad-hoc measurer (`gridmeas.py` in the scratch dir) took the mean
darkness per column, which is easily fooled by columns of piece characters.
Here a board rule is found by its *longest vertical (or horizontal) dark run*:
a rule spans the whole box, a character only a few dozen pixels, so a run
threshold separates them cleanly even when the rule is faint.

Usage:
    python tools/grid_lines.py PID RID [x0 y0 x1 y1]

Prints the ten vertical and ten horizontal rule positions as percentages, then
a 9x9 matrix of interior ink density (files 9..1 left to right, ranks 1..9 top
to bottom) so empty cells can be told apart from printed ones.
"""
import io
import sys
import time
import urllib.request

import numpy as np
from PIL import Image

UA = {"User-Agent": "edo-tsume-repro/1.0"}


def fetch(pid, rid, width=2400):
    url = "https://dl.ndl.go.jp/api/iiif/%s/%s/pct:0,0,100,100/%d,/0/default.jpg" % (
        pid, rid, width)
    last = None
    for _ in range(6):
        try:
            req = urllib.request.Request(url, headers=UA)
            return Image.open(io.BytesIO(
                urllib.request.urlopen(req, timeout=300).read())).convert("L")
        except Exception as exc:  # network hiccup: retry
            last = exc
            time.sleep(3)
    raise last


def longest_run(mask, axis):
    """Longest run of True along `axis` for every line of the other axis."""
    m = mask if axis == 0 else mask.T
    best = np.zeros(m.shape[1], dtype=np.int32)
    cur = np.zeros(m.shape[1], dtype=np.int32)
    for i in range(m.shape[0]):
        cur = (cur + 1) * m[i]
        np.maximum(best, cur, out=best)
    return best


def groups(idx, gap=4):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= gap:
            out[-1].append(i)
        else:
            out.append([i])
    return out


def rules(run, offset, need, gap=4):
    idx = [offset + i for i, v in enumerate(run) if v >= need]
    return [float(np.mean(g)) for g in groups(idx, gap)]


def lattice(lines, n=10, tol=7.0):
    """Borders are the outermost detections; interior rules interpolate evenly.

    Returns (fit, hit) where hit counts how many evenly spaced positions have a
    real detection nearby, so a bad box can be told from a good one.
    """
    if len(lines) < 2:
        return lines, 0
    lo, hi = min(lines), max(lines)
    step = (hi - lo) / (n - 1)
    fit = [lo + step * k for k in range(n)]
    hit = sum(1 for f in fit if min(abs(f - g) for g in lines) <= tol)
    return fit, hit


def main():
    if "--help" in sys.argv or "-h" in sys.argv or len(sys.argv) < 3:
        print(__doc__.strip())
        print()
        print("box defaults to 18 44 88 90 (percent of the page).")
        return
    pid, rid = sys.argv[1], sys.argv[2]
    if len(sys.argv) >= 7:
        xa, ya, xb, yb = [float(v) for v in sys.argv[3:7]]
    else:
        xa, ya, xb, yb = 18.0, 44.0, 88.0, 90.0
    im = fetch(pid, rid)
    a = np.asarray(im).astype(np.float32)
    H, W = a.shape
    x0, x1 = int(xa / 100 * W), int(xb / 100 * W)
    y0, y1 = int(ya / 100 * H), int(yb / 100 * H)
    dark = a < 170
    sub = dark[y0:y1, x0:x1]
    vr = longest_run(sub, 0)
    hr = longest_run(sub, 1)
    vneed = max(60, int(0.20 * sub.shape[0]))
    hneed = max(60, int(0.20 * sub.shape[1]))
    vlines = rules(vr, x0, vneed)
    hlines = rules(hr, y0, hneed)
    vfit, vhit = lattice(vlines, 10)
    hfit, hhit = lattice(hlines, 10)
    print("W,H", W, H)
    print("v raw:", ["%.1f" % v for v in vlines])
    print("h raw:", ["%.1f" % v for v in hlines])
    print("x pct:", ["%.2f" % (v / W * 100) for v in vfit], "hit", vhit, "/10")
    print("y pct:", ["%.2f" % (v / H * 100) for v in hfit], "hit", hhit, "/10")
    if len(vfit) != 10 or len(hfit) != 10:
        return
    if vhit < 5 or hhit < 5:
        print("warning: lattice poorly supported; widen the box or re-check")
    if True:
        ink = dark.astype(np.float32)
        print("      " + "".join("%6d" % (9 - c) for c in range(9)))
        for r in range(9):
            row = []
            for c in range(9):
                cx0, cx1 = int(vfit[c]), int(vfit[c + 1])
                cy0, cy1 = int(hfit[r]), int(hfit[r + 1])
                mx = max(2, int((cx1 - cx0) * 0.12))
                my = max(2, int((cy1 - cy0) * 0.12))
                row.append(ink[cy0 + my:cy1 - my, cx0 + mx:cx1 - mx].mean())
            print("rank %d" % (r + 1) + "".join("%6.2f" % v for v in row))


if __name__ == "__main__":
    main()
