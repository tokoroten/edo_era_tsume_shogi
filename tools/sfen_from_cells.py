# -*- coding: utf-8 -*-
"""Build an SFEN from a cell list, so hand-written SFENs stop drifting.

Counting empty squares by hand is the single most common transcription bug in
this repo (a mis-typed run silently shifts every piece on the rank).  This
helper takes explicit (file, rank, piece) triples and lays the rank strings out
itself, then prints the SFEN and a read-back of the board.

Piece letters follow SFEN: K R B G S N L P, uppercase = sente, lowercase =
gote, promoted pieces prefixed with '+'.

Usage:
    python tools/sfen_from_cells.py "6,1,R;4,1,g;3,1,k;2,1,n;1,1,l" --hand BN
    python tools/sfen_from_cells.py "9,7,k;9,8,g;8,9,L" --hand S6P --side b

Options:
    --hand STR   hand string in SFEN order, e.g. "BN", "S6P", "RRS"
    --side b|w   side to move (default b)
    --move N     move number (default 1)
"""
import argparse
import sys

sys.path.insert(0, ".")

import validate  # noqa: E402


def build(cells, hand, side, move):
    grid = {}
    for item in cells.split(";"):
        item = item.strip()
        if not item:
            continue
        parts = [p.strip() for p in item.split(",")]
        if len(parts) != 3:
            raise SystemExit("bad cell %r (want file,rank,piece)" % item)
        f, r, p = int(parts[0]), int(parts[1]), parts[2]
        if not (1 <= f <= 9 and 1 <= r <= 9):
            raise SystemExit("cell out of range: %r" % item)
        grid[(f, r)] = p
    ranks = []
    for r in range(1, 10):
        s, run = "", 0
        for f in range(9, 0, -1):
            p = grid.get((f, r))
            if p is None:
                run += 1
                continue
            if run:
                s += str(run)
                run = 0
            s += p
        if run:
            s += str(run)
        ranks.append(s)
    return "/".join(ranks) + " %s %s %d" % (side, hand or "-", move)


def main():
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("cells", nargs="?")
    ap.add_argument("--hand", default="-")
    ap.add_argument("--side", default="b", choices=["b", "w"])
    ap.add_argument("--move", type=int, default=1)
    args = ap.parse_args()
    if "--help" in sys.argv or "-h" in sys.argv or not args.cells:
        print(__doc__.strip())
        return
    sfen = build(args.cells, args.hand, args.side, args.move)
    print(sfen)
    bd, err = validate.parse_sfen(sfen)
    if err:
        print("parse error:", err)
        return
    print("king:", validate.find_king(bd, "w"))
    for r in range(1, 10):
        row = "".join(
            (bd.sq.get((f, r), ["", "."])[1].upper() if bd.sq.get((f, r))
             and bd.sq[(f, r)][0] == "b" else
             bd.sq[(f, r)][1] if (f, r) in bd.sq else ".")
            for f in range(9, 0, -1))
        print("rank %d %s" % (r, row))


if __name__ == "__main__":
    main()
