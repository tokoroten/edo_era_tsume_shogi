# -*- coding: utf-8 -*-
"""dfpn_unique.py — first-move uniqueness with cshogi's DF-PN.

For a 詰将棋 with a known proof depth ``d``, a first move is a winning first
move when, after playing it, *every* defender reply loses to mate.  cshogi
calls that an AND node, so the test is one ``search_andnode`` per candidate.

Only checking moves are candidates: a tsume first move must give check.

Usage:
    python tools/dfpn_unique.py taisho/shiroto --out docs/shiroto-unique-dfpn.txt
    python tools/dfpn_unique.py taisho/meijin --workers 12

Options:
    --max-nodes N   node budget per AND node (default 2,000,000)
    --workers N     process pool size (default 1)
    --out PATH      also write the report there
    --json          JSON lines instead of the text table

Caveats:
    - A slower alternative mate longer than ``d`` is not counted.  The tool
      answers "how many first moves mate within the proof depth", which is the
      useful signal for a board error (an extra first move usually means a
      defender piece is missing).
    - ``abc+`` and ``abc`` (promote / not) are reported separately but also
      collapsed into one "distinct" count, because they are one move in the
      printed solution.
"""
import argparse
import glob
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

try:
    import cshogi
except ImportError:  # pragma: no cover
    cshogi = None

import dfpn_scan  # noqa: E402


def resolve(pattern):
    p = pattern.replace('\\', '/')
    for cand in (p, os.path.join(p, 'drafts')):
        full = os.path.join(ROOT, cand)
        if os.path.isdir(full):
            return sorted(glob.glob(os.path.join(full, '*.json')))
    hits = sorted(glob.glob(os.path.join(ROOT, p)))
    if not hits:
        hits = sorted(glob.glob(os.path.join(
            ROOT, 'collections', p, 'drafts', '*.json')))
    return hits


def heads(board, proof, max_nodes):
    """Winning first moves among the checking moves, within `proof` plies."""
    out = []
    for mv in board.check_moves:
        child = board.copy()
        child.push(mv)
        d = cshogi.DfPn(max(proof, 1), max_nodes, max(proof, 1))
        if d.search_andnode(child):
            out.append(cshogi.move_to_usi(mv))
    return out


def job(args):
    path, max_nodes, status, proof = args
    rec = json.load(io.open(path, encoding='utf-8'))
    sfen = rec.get('sfen') or ''
    res = {'number': rec.get('number'), 'file': os.path.basename(path)}
    if (rec.get('features') or {}).get('problem_kind') == 'hisshi':
        res['status'] = 'HISSHI'
        return res
    if '?' in sfen:
        res['status'] = 'SKIP_Q'
        return res
    if status != 'MATE' or proof is None:
        res['status'] = status or 'NO_MATE'
        return res
    try:
        board = cshogi.Board(dfpn_scan.solver_sfen(sfen))
        hs = heads(board, proof, max_nodes)
        res.update({'status': 'MATE', 'proof': proof, 'heads': hs,
                    'count': len(hs),
                    'distinct': len({h.rstrip('+') for h in hs})})
    except Exception as exc:  # never crash a batch
        res['status'] = 'ERROR'
        res['error'] = '%s: %s' % (type(exc).__name__, exc)
    return res


def classify(r):
    if r['status'] != 'MATE':
        return r['status']
    if r['distinct'] <= 1:
        return 'unique'
    return 'multiple'


def main(argv):
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument('target')
    ap.add_argument('--max-nodes', type=int, default=2000000)
    ap.add_argument('--solve-nodes', type=int, default=5000000)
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
    # status and proof come from the dfpn scan report (no re-solve)
    report = os.path.join(ROOT, 'docs', '%s-dfpn.txt' % args.target.split('/')[-1])
    status = {}
    if os.path.exists(report):
        for line in io.open(report, encoding='utf-8'):
            m = re.match(r'\s*(\d+)\s+(MATE|NO_MATE|HISSHI|SKIP)\b', line)
            if m:
                g = re.match(r'\s*\d+\s+MATE\s+proof=(\d+)', line)
                status[int(m.group(1))] = (m.group(2),
                                           int(g.group(1)) if g else None)
    jobs = []
    for path in paths:
        rec = json.load(io.open(path, encoding='utf-8'))
        st, pr = status.get(rec['number'], ('NO_MATE', None))
        jobs.append((path, args.max_nodes, st, pr))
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

    counts = {}
    for r in results:
        counts[classify(r)] = counts.get(classify(r), 0) + 1
    lines = ['# dfpn uniqueness: %s' % args.target,
             '# ' + '  '.join('%s=%d' % (k, v)
                              for k, v in sorted(counts.items()))]
    for r in results:
        num = r.get('number')
        cls = classify(r)
        if cls == 'multiple':
            lines.append('%3s  multiple proof=%-2d distinct=%d  %s'
                         % (num, r['proof'], r['distinct'],
                            ' '.join(r['heads'])))
        elif cls == 'unique':
            lines.append('%3s  unique   proof=%-2d  %s'
                         % (num, r['proof'], r['heads'][0]))
        elif cls == 'SKIP_Q':
            lines.append('%3s  SKIP (?=draft)' % num)
        else:
            lines.append('%3s  %-8s' % (num, cls))
    text = '\n'.join(lines) + '\n'
    sys.stdout.write(text)
    if args.out:
        with io.open(os.path.join(ROOT, args.out), 'w', encoding='utf-8',
                     newline='\n') as f:
            f.write(text)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
