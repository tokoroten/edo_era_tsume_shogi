# -*- coding: utf-8 -*-
"""Locate a shogi board's grid lines and print its per-cell ink matrix.

The older ad-hoc measurer (`gridmeas.py` in the scratch dir) took the mean
darkness per column, which is easily fooled by columns of piece characters.
Here a board rule is found by its *longest vertical (or horizontal) dark run*:
a rule spans the whole box, a character only a few dozen pixels, so a run
threshold separates them cleanly even when the rule is faint.

The two outer borders are the strongest runs about nine cells apart; the
interior rules are then interpolated evenly, and the number of interpolated
positions that land on a real detection is reported as a support score.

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


def peaks(v, offset, need):
    """Centre of each run of columns whose longest run reaches `need`."""
    idx = [i for i, x in enumerate(v) if x >= need]
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= 6:
            out[-1].append(i)
        else:
            out.append([i])
    return [(offset + float(np.mean(g)), float(max(v[i] for i in g)))
            for g in out]


def borders(cands, minsep, maxsep, n=10, tol=8.0):
    """Best pair of candidates that is one board wide.

    A pair is scored first by how many of its evenly spaced interior
    positions land on a real detection, and only then by run strength: a
    strong line of caption text below the board would otherwise win.
    """
    best, score = None, None
    for i, (p1, _) in enumerate(cands):
        for p2, _ in cands[i + 1:]:
            gap = p2 - p1
            if not (minsep <= gap <= maxsep):
                continue
            step = gap / (n - 1)
            fit = [p1 + step * k for k in range(n)]
            hits = sum(1 for f in fit
                       if min(abs(f - q) for q, _ in cands) <= tol)
            strength = sum(s for q, s in cands
                           if min(abs(q - f) for f in fit) <= tol)
            sc = (hits, strength)
            if score is None or sc > score:
                best, score = (p1, p2), sc
    return best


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
    need = max(50, int(0.15 * min(sub.shape)))
    vc = peaks(vr, x0, need)
    hc = peaks(hr, y0, need)
    if not vc or not hc:
        print("no rules found; widen the box")
        return
    vb = borders(vc, 460, 720)
    hb = borders(hc, 540, 800)
    if not vb or not hb:
        print("borders not found; widen the box")
        print("v cands", [(round(p, 1), int(s)) for p, s in vc])
        print("h cands", [(round(p, 1), int(s)) for p, s in hc])
        return
    vfit = [vb[0] + (vb[1] - vb[0]) * k / 9.0 for k in range(10)]
    hfit = [hb[0] + (hb[1] - hb[0]) * k / 9.0 for k in range(10)]
    vhit = sum(1 for f in vfit if min(abs(f - p) for p, _ in vc) <= 8)
    hhit = sum(1 for f in hfit if min(abs(f - p) for p, _ in hc) <= 8)
    print("W,H", W, H)
    print("x pct:", ["%.2f" % (v / W * 100) for v in vfit], "hit", vhit, "/10")
    print("y pct:", ["%.2f" % (v / H * 100) for v in hfit], "hit", hhit, "/10")
    if vhit < 5 or hhit < 5:
        print("warning: weak support; verify against a labelled overlay")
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
