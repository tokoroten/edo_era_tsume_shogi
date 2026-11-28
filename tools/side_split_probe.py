#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""side_split_probe.py — 側が読めない駒の割当を総当たりし、詰むものを探す。

名人の図は「と」「歩」の側が字形で決まらないことが多い。盤面（駒の位置と種類）は
読めているので、側だけを全通り試し、規則（材数・二歩・死駒・初手前王手）で濾して、
詰む割当だけを残す。

    python tools/side_split_probe.py <draft.json> --auto --depth 5 --timeout 0.5
    python tools/side_split_probe.py <draft.json> --free "2,5;3,6;6,6" --also "6,3"

`--auto` は盤上の 歩 と と を全部自由にする。`--also` で他の駒（例: 側が決まらない銀）を追加。
出力は「合法な割当数」「詰んだ割当数」と、詰んだ割当ごとの後手升と手順。
"""
import argparse
import itertools
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import board_cell_ink as b  # noqa: E402
import material_audit as m  # noqa: E402
import validate  # noqa: E402
from mate_search import Search  # noqa: E402
from remaining_candidates import set_cell  # noqa: E402

KAN = u"一二三四五六七八九"


def pieces(sfen):
    grid = b.sfen_grid(sfen)
    out = {}
    for r in range(9):
        for c in range(9):
            cell = grid[r][c]
            if cell and cell != "?":
                out[(9 - c, r + 1)] = cell
    return out


def static_ok(sfen):
    if m.excess(sfen) or m.nifu(sfen) or m.dead_pieces(sfen) or m.side_excess(sfen):
        return False
    bd, errs = validate.parse_sfen(sfen)
    if errs:
        return False
    k = validate.find_king(bd, "w")
    if k is None or validate.is_attacked(bd, k, "b"):
        return False
    k2 = validate.find_king(bd, "b")
    if k2 is not None and validate.is_attacked(bd, k2, "w"):
        return False
    return True


def has_check(sfen):
    """A tsume position must at least offer the attacker one checking move."""
    bd, errs = validate.parse_sfen(sfen)
    if errs:
        return False
    return bool(Search(5, 1.0, 20000, 20000).sente_checks(bd))


def mate_line(sfen, depth, timeout, max_nodes=2000000):
    bd, errs = validate.parse_sfen(sfen)
    if errs:
        return None
    se = Search(depth, timeout, max_nodes, 100000)
    st, pv = se.dfs(bd, depth)
    if st is True:
        return pv
    return None


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("draft")
    ap.add_argument("--auto", action="store_true", help="歩ととを全部自由にする")
    ap.add_argument("--free", default="", help="file,rank;... を自由にする")
    ap.add_argument("--also", default="", help="追加で自由にする升 file,rank;...")
    ap.add_argument("--depth", type=int, default=5)
    ap.add_argument("--timeout", type=float, default=0.5)
    ap.add_argument("--max-candidates", type=int, default=20000)
    ap.add_argument("--max-solutions", type=int, default=12)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--no-require-check", dest="require_check",
                    action="store_false", default=True,
                    help="do not require a checking move")
    args = ap.parse_args(argv)

    rec = json.load(open(args.draft, encoding="utf-8"))
    sfen = rec["sfen"]
    if "?" in sfen:
        print("sfen has ?; run with a fully read board")
        return 2
    ps = pieces(sfen)
    free = set()
    if args.auto:
        for sq, cell in ps.items():
            if cell.upper() in ("P", "+P"):
                free.add(sq)
    for spec in (args.free, args.also):
        for part in spec.split(";"):
            part = part.strip()
            if not part:
                continue
            f, r = part.split(",")
            free.add((int(f), int(r)))
    free = sorted(free)
    if not free:
        print("no free squares")
        return 2
    if len(free) > 18:
        print("too many free squares: %d" % len(free))
        return 2

    base = dict(ps)
    legal = []
    for bits in itertools.product((0, 1), repeat=len(free)):
        grid = dict(base)
        bad = False
        for sq, bit in zip(free, bits):
            cell = grid[sq]
            code = cell.upper()
            if bit:
                grid[sq] = code.lower()
            else:
                grid[sq] = code
        s = sfen
        for sq, cell in grid.items():
            if cell != base[sq]:
                s = set_cell(s, sq[0], sq[1], cell)
        if not static_ok(s):
            continue
        if args.require_check and not has_check(s):
            continue
        legal.append((s, tuple(sq for sq, bit in zip(free, bits) if bit)))
        if len(legal) >= args.max_candidates:
            break

    sols = []
    for s, wsq in legal:
        pv = mate_line(s, args.depth, args.timeout)
        if pv:
            sols.append((wsq, s, pv))
            if len(sols) >= args.max_solutions:
                break

    if args.json:
        print(json.dumps({"draft": rec.get("id"), "free": free,
                          "legal": len(legal),
                          "solutions": [{"gote": [list(x) for x in wsq],
                                         "sfen": s, "pv": pv}
                                        for wsq, s, pv in sols]},
                         ensure_ascii=False, indent=1))
        return 0

    print("free squares: %d  legal: %d  mates: %d" % (len(free), len(legal), len(sols)))
    for wsq, s, pv in sols:
        lab = u" ".join(u"%d%s" % (f, KAN[r - 1]) for f, r in wsq)
        print(u"  後手: %s" % (lab or u"(なし)"))
        print(u"    %s" % " ".join(pv))
        print(u"    %s" % s)
    return 0


if __name__ == "__main__":
    sys.exit(main())
