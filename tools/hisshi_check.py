# -*- coding: utf-8 -*-
"""Check a 必死 (hisshi) move: after it, every defender reply must lose to mate.

A 必死 problem is not a 詰将棋: the attacker's first move may be a quiet move
that creates an unanswerable mate threat.  So the test is

    for every legal gote reply to the candidate move,
        sente has a forced mate (continuous checks) within --depth plies.

This tool applies the candidate move, enumerates *all* gote replies (not only
evasions from check, because the first move usually gives no check), and asks
mate_search for a mate in each resulting position.

Usage:
    python tools/hisshi_check.py --sfen "..." --move 6b7b
    python tools/hisshi_check.py --draft collections/.../093.json --all

Options:
    --sfen SFEN      position before the attacker's move
    --draft PATH     read the SFEN from a draft JSON instead
    --move USI       candidate move to test (may be repeated)
    --all            test every legal attacker move (slow on big positions)
    --depth N        mate depth per reply, in plies (default 9)
    --timeout SEC    per-reply search budget (default 5)
"""
import argparse
import io
import json
import sys

sys.path.insert(0, ".")

import validate  # noqa: E402  (local module)
from mate_search import Search  # noqa: E402


def load_sfen(args):
    if args.sfen:
        return args.sfen
    with io.open(args.draft, encoding="utf-8") as f:
        return json.load(f)["sfen"]


def all_attacker_moves(bd):
    """Every legal move for bd.side, including drops from hand."""
    out = []
    for frm in list(bd.sq):
        if bd.sq[frm][0] != bd.side:
            continue
        for f in range(1, 10):
            for r in range(1, 10):
                for prom in ("", "+"):
                    u = "%d%s%d%s%s" % (
                        frm[0], chr(ord("a") + frm[1] - 1),
                        f, chr(ord("a") + r - 1), prom)
                    t = bd.clone()
                    if validate.apply_usi(t, u) is None:
                        out.append(u)
    for kind in bd.hand[bd.side]:
        if kind == "K":
            continue
        for f in range(1, 10):
            for r in range(1, 10):
                u = "%s*%d%s" % (kind, f, chr(ord("a") + r - 1))
                t = bd.clone()
                if validate.apply_usi(t, u) is None:
                    out.append(u)
    return out


def test_move(bd, usi, depth, timeout):
    t = bd.clone()
    err = validate.apply_usi(t, usi)
    if err is not None:
        return {"move": usi, "ok": False, "error": err}
    if validate.is_attacked(t, validate.find_king(t, "w"), "b"):
        # the move gives check: that is a 詰将棋 line, not a quiet 必死 move
        quiet = False
    else:
        quiet = True
    replies = validate.gen_replies(t)
    bad = []
    worst = 0
    for y in replies:
        u = t.clone()
        if validate.apply_usi(u, y) is not None:
            continue
        se = Search(depth, timeout, 4000000, 300000)
        st, pv = se.dfs(u, depth)
        if st is not True:
            bad.append(y)
        else:
            worst = max(worst, len(pv))
    return {"move": usi, "ok": not bad, "quiet": quiet,
            "replies": len(replies), "bad": bad, "longest": worst}


def main():
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("--sfen")
    ap.add_argument("--draft")
    ap.add_argument("--move", action="append", default=[])
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--depth", type=int, default=9)
    ap.add_argument("--timeout", type=float, default=5.0)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    if "--help" in sys.argv or "-h" in sys.argv or not (args.sfen or args.draft):
        print(__doc__.strip())
        return
    sfen = load_sfen(args)
    bd, err = validate.parse_sfen(sfen)
    if err:
        print("bad sfen:", err)
        return
    moves = list(args.move)
    if args.all:
        moves += [m for m in all_attacker_moves(bd) if m not in moves]
    if not moves:
        print("no moves to test (use --move or --all)")
        return
    results = []
    for m in moves:
        r = test_move(bd, m, args.depth, args.timeout)
        results.append(r)
        if not args.json:
            if r.get("error"):
                print("%-8s invalid: %s" % (m, r["error"]))
            elif r["ok"]:
                print("%-8s HISSHI  replies=%d quiet=%s longest=%d"
                      % (m, r["replies"], r["quiet"], r["longest"]))
    if args.json:
        print(json.dumps([r for r in results if r.get("ok")], ensure_ascii=False))
    else:
        good = [r["move"] for r in results if r.get("ok")]
        print("hisshi moves:", good)


if __name__ == "__main__":
    main()
