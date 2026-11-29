# -*- coding: utf-8 -*-
"""dfpn_scan.py — fast mate scan with cshogi's native DF-PN solver.

The pure-Python ``mate_search`` is the reference implementation, but it is
slow (hundreds of nodes per second).  ``cshogi`` ships a native DF-PN tsume
solver that proves the same positions in milliseconds.  This tool is an
*optional* accelerator: it imports cleanly without cshogi and says so.

For every draft whose SFEN has no ``?`` it reports one of

    MATE    <proof depth in plies>  <pv>
    NO_MATE (no mate exists; nothing within --max-plies)
    UNKNOWN (node cap / solver gave up)

"Proof depth" is computed the way the corpus counts 手數: the smallest odd
``draw_ply`` for which the solver still returns MATE.  That is the depth that
covers *every* defender reply, not just the length of one principal variation.

Usage:
    python tools/dfpn_scan.py taisho/meijin
    python tools/dfpn_scan.py taisho/shiroto --out docs/shiroto-dfpn.txt
    python tools/dfpn_scan.py collections/edo/gyokuzu/drafts --workers 16

Options:
    --max-plies N   give up beyond N plies (odd, default 63)
    --max-nodes N   node budget per search (default 5,000,000)
    --workers N     process pool size (default 1)
    --out PATH      also write the report there (UTF-8, LF)
    --json          emit JSON lines instead of the text table
"""
import argparse
import glob
import io
import json
import os
import re
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

HAND_ORDER = 'RBGSNLP'


def normalize_hand(h):
    """Rewrite a hand field in standard SFEN count notation.

    The drafts write repeated pieces as ``GG`` / ``BB``; our own parser accepts
    that, but cshogi reads ``GG`` as a single gold (it only honours counts like
    ``2G``).  Feeding it the raw field silently weakens the attacker's hand and
    turns real mates into NO_MATE (found 2026-11-29 on 素人40).
    """
    if h == '-':
        return '-'
    counts = {}
    for num, ch in re.findall(r'(\d*)([RBGSNLPrbgsnlp])', h):
        counts[ch] = counts.get(ch, 0) + (int(num) if num else 1)
    out = ''
    for ch in HAND_ORDER:
        n = counts.pop(ch, 0)
        if n:
            out += (str(n) if n > 1 else '') + ch
    for ch in HAND_ORDER.lower():
        n = counts.pop(ch, 0)
        if n:
            out += (str(n) if n > 1 else '') + ch
    return out or '-'


def solver_sfen(sfen):
    """SFEN safe to hand to cshogi (standard hand notation)."""
    parts = sfen.split(' ')
    if len(parts) != 4:
        return sfen
    parts[2] = normalize_hand(parts[2])
    return ' '.join(parts)


try:
    import cshogi
except ImportError:  # pragma: no cover - CI does not install cshogi
    cshogi = None


def resolve(pattern):
    p = pattern.replace('\\', '/')
    if os.path.isdir(os.path.join(ROOT, p)):
        return sorted(glob.glob(os.path.join(ROOT, p, '*.json')))
    if os.path.isdir(os.path.join(ROOT, p, 'drafts')):
        return sorted(glob.glob(os.path.join(ROOT, p, 'drafts', '*.json')))
    hits = sorted(glob.glob(os.path.join(ROOT, p)))
    if not hits:
        hits = sorted(glob.glob(os.path.join(
            ROOT, 'collections', p, 'drafts', '*.json')))
    return hits


def solve(sfen, max_plies, max_nodes):
    board = cshogi.Board(sfen)
    code = {cshogi.DfPn.MATE: 'MATE', cshogi.DfPn.NO_MATE: 'NO_MATE',
            cshogi.DfPn.UNKNOWN: 'UNKNOWN'}

    def once(dp):
        d = cshogi.DfPn(max(max_plies, 63), max_nodes, dp)
        t0 = time.monotonic()
        mate = d.search(board)
        return mate, code.get(d.result, 'UNKNOWN'), d, time.monotonic() - t0

    t0 = time.monotonic()
    mate, status, d, _ = once(max_plies)
    if status == 'UNKNOWN':
        return {'status': 'UNKNOWN', 'proof': None, 'pv': [],
                'nodes': d.searched_node, 'seconds': time.monotonic() - t0}
    if not mate:
        return {'status': 'NO_MATE', 'proof': None, 'pv': [],
                'nodes': d.searched_node, 'seconds': time.monotonic() - t0}
    # smallest odd draw_ply that still proves the mate
    lo, hi = 1, max_plies
    best = None
    while lo <= hi:
        mid = (lo + hi) // 2
        if mid % 2 == 0:
            mid += 1
        if mid > hi:
            break
        m, st, dm, _ = once(mid)
        if m and st == 'MATE':
            best = (mid, dm)
            hi = mid - 2
        else:
            lo = mid + 2
    proof, dm = best
    pv = [cshogi.move_to_usi(m) for m in dm.get_pv(board)]
    return {'status': 'MATE', 'proof': proof, 'pv': pv,
            'nodes': dm.searched_node, 'seconds': time.monotonic() - t0}


def job(args):
    path, max_plies, max_nodes = args
    rec = json.load(io.open(path, encoding='utf-8'))
    sfen = rec.get('sfen') or ''
    out = {'number': rec.get('number'), 'file': os.path.basename(path),
           'sfen': sfen, 'q': sfen.count('?')}
    if (rec.get('features') or {}).get('problem_kind') == 'hisshi':
        # 必死 problems are not 詰将棋: the first move is quiet and the goal is
        # an unanswerable mate threat.  A NO_MATE here would be misread as a
        # board error, so skip them explicitly.
        out['status'] = 'HISSHI'
        return out
    if '?' in sfen:
        out['status'] = 'SKIP_Q'
        return out
    try:
        out.update(solve(solver_sfen(sfen), max_plies, max_nodes))
    except Exception as exc:  # never crash a batch
        out['status'] = 'ERROR'
        out['error'] = '%s: %s' % (type(exc).__name__, exc)
    return out


def main(argv):
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument('target')
    ap.add_argument('--max-plies', type=int, default=63)
    ap.add_argument('--max-nodes', type=int, default=5000000)
    ap.add_argument('--workers', type=int, default=1)
    ap.add_argument('--out')
    ap.add_argument('--json', action='store_true')
    args = ap.parse_args(argv)
    if '--help' in argv or '-h' in argv:
        print(__doc__.strip())
        return 0
    if cshogi is None:
        print('cshogi is not installed: pip install cshogi', file=sys.stderr)
        return 3
    paths = resolve(args.target)
    if not paths:
        print('no drafts matched %r' % args.target, file=sys.stderr)
        return 2
    jobs = [(p, args.max_plies, args.max_nodes) for p in paths]
    results = []
    if args.workers > 1 and len(jobs) > 1:
        import multiprocessing as mp
        with mp.Pool(min(args.workers, len(jobs))) as pool:
            for r in pool.imap(job, jobs):
                results.append(r)
                print('[%d/%d] %s' % (len(results), len(jobs),
                                      r.get('number')), file=sys.stderr)
    else:
        for j in jobs:
            results.append(job(j))
    results.sort(key=lambda r: (r.get('number') is None, r.get('number')))

    lines = []
    if args.json:
        lines = [json.dumps(r, ensure_ascii=False) for r in results]
    else:
        lines.append('# dfpn scan: %s  (max_plies=%d, max_nodes=%d)'
                     % (args.target, args.max_plies, args.max_nodes))
        for r in results:
            num = r.get('number')
            if r['status'] == 'MATE':
                lines.append('%3s  MATE     proof=%-2d nodes=%-9d %s'
                             % (num, r['proof'], r['nodes'],
                                ' '.join(r['pv'])))
            elif r['status'] == 'NO_MATE':
                lines.append('%3s  NO_MATE  nodes=%-9d'
                             % (num, r['nodes']))
            elif r['status'] == 'SKIP_Q':
                lines.append('%3s  SKIP (?=%d)' % (num, r['q']))
            elif r['status'] == 'HISSHI':
                lines.append('%3s  HISSHI (not a mate problem)' % num)
            else:
                lines.append('%3s  %-8s %s'
                             % (num, r['status'], r.get('error', '')))
    text = '\n'.join(lines) + '\n'
    sys.stdout.write(text)
    if args.out:
        with io.open(os.path.join(ROOT, args.out), 'w', encoding='utf-8',
                     newline='\n') as f:
            f.write(text)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
