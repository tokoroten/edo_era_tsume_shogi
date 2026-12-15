# -*- coding: utf-8 -*-
"""hisshi_scan.py — find 必死 moves with cshogi's DF-PN.

A 必死 problem starts with a *quiet* move (no check) after which every defender
reply loses to mate.  That is exactly the shape this tool looks for:

    for each legal attacker move (skipping checks):
        for every defender reply:
            the attacker must have a forced mate (DF-PN)
        -> the move is 必死

It is expensive (moves x replies x searches), so it is meant for a handful of
collections at a time and runs in parallel.

Usage:
    python tools/hisshi_scan.py seimyo --out docs/seimyo-hisshi.txt
    python tools/hisshi_scan.py gyokuzu --workers 12 --max-nodes 2000000

Exit code 0 when the run finished; 3 when cshogi is missing.
"""
import argparse
import glob
import time
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

try:
    import cshogi
except ImportError:  # pragma: no cover
    cshogi = None

import dfpn_scan  # noqa: E402

COLLS = {"seimyo": "edo/seimyo", "gyokuzu": "edo/gyokuzu",
         "kanju": "meiji/kanju", "meijin": "taisho/meijin",
         "shiroto": "taisho/shiroto"}


def find_hisshi(sfen, max_nodes, max_draw=31, mode="mate1",
                deadline=None):
    """mode 'mate1': every reply must allow an immediate mate (fast).
    mode 'dfpn' : every reply must be a forced mate within max_draw (slow)."""
    board = cshogi.Board(dfpn_scan.solver_sfen(sfen))
    for mv in list(board.legal_moves):
        if deadline is not None and time.monotonic() > deadline:
            return "TIMEOUT", 0
        child = board.copy()
        child.push(mv)
        if child.is_check():
            continue                      # a tsume first move, not hisshi
        replies = list(child.legal_moves)
        if not replies:
            continue
        # Test the most promising refutations first and stop at the first
        # reply that is not mated: a candidate quiet move is rejected as soon
        # as ONE defence survives, so the order only affects speed.
        scored = []
        for r in replies:
            cap = child.piece(cshogi.move_to(r)) != 0
            nxt = child.copy()
            nxt.push(r)
            score = (4 if cap else 0) + (2 if nxt.is_check() else 0)
            scored.append((score, nxt))
        scored.sort(key=lambda x: -x[0])
        ok = 0
        for _, nxt in scored:
            if mode == "mate1":
                if not nxt.mate_move_in_1ply():
                    ok = -1
                    break
            else:
                d = cshogi.DfPn(max_draw, max_nodes, max_draw)
                if not d.search(nxt):
                    ok = -1
                    break
        if ok == 0:
            return cshogi.move_to_usi(mv), len(replies)
    return None, 0


def job(args):
    path, max_nodes, mode, draw, max_seconds = args
    rec = json.load(io.open(path, encoding='utf-8'))
    out = {"number": rec.get("number")}
    if "?" in rec.get("sfen", ""):
        out["status"] = "SKIP"
        return out
    try:
        deadline = (time.monotonic() + max_seconds
                    if max_seconds else None)
        move, n = find_hisshi(rec["sfen"], max_nodes, max_draw=draw,
                              mode=mode, deadline=deadline)
        if move == "TIMEOUT":
            out.update({"status": "TIMEOUT", "move": None})
        else:
            out.update({"status": "HISSHI" if move else "NONE",
                        "move": move, "replies": n})
    except Exception as exc:
        out.update({"status": "ERROR", "error": str(exc)})
    return out


def main(argv):
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("collection", choices=sorted(COLLS))
    ap.add_argument("--max-nodes", type=int, default=2000000)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--mode", choices=("mate1", "dfpn"), default="mate1")
    ap.add_argument("--draw", type=int, default=31)
    ap.add_argument("--per-figure-seconds", type=float, default=0)
    ap.add_argument("--out")
    args = ap.parse_args(argv)
    if "--help" in argv or "-h" in argv:
        print(__doc__.strip())
        return 0
    if cshogi is None:
        print("cshogi is not installed: pip install cshogi", file=sys.stderr)
        return 3
    paths = sorted(glob.glob(os.path.join(
        ROOT, "collections", COLLS[args.collection], "drafts", "*.json")))
    jobs = [(p, args.max_nodes, args.mode, args.draw,
             args.per_figure_seconds) for p in paths]
    results = []
    if args.workers > 1 and len(jobs) > 1:
        import multiprocessing as mp
        with mp.Pool(min(args.workers, len(jobs))) as pool:
            for r in pool.imap(job, jobs):
                results.append(r)
                print(r["number"], r["status"], r.get("move"), flush=True)
    else:
        for j in jobs:
            r = job(j)
            results.append(r)
            print(r["number"], r["status"], r.get("move"), flush=True)
    results.sort(key=lambda r: r["number"])
    found = [r for r in results if r["status"] == "HISSHI"]
    lines = ["# hisshi scan: %s  found=%d" % (args.collection, len(found))]
    for r in results:
        lines.append("%3d  %-6s %s" % (r["number"], r["status"],
                                       r.get("move") or ""))
    text = "\n".join(lines) + "\n"
    if args.out:
        io.open(os.path.join(ROOT, args.out), "w", encoding="utf-8",
                newline="\n").write(text)
    print("found", len(found), "hisshi moves")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
