# -*- coding: utf-8 -*-
"""printed_first_move_check.py — does the book's first move win on this board?

The solution volumes give the first move of each problem (transcribed into
``docs/seimyo-first-moves.json`` and ``docs/kanju-first-moves.json``).  For a
board transcription to be consistent with the book, that move has to be a
winning first move here: after it, every defender reply must lose to mate.

The records give the moving piece, the promotion flag and the destination
square, but not the source square, so every own piece of that kind that can
legally reach the square is tried (normally one), and a drop is tried when no
piece can reach.

This is stronger than the old "the move gives check" test and weaker than
"the move is the unique fastest mate": it answers "does the book's move win at
all", which is what a transcription error breaks.

Needs cshogi (``pip install cshogi``); exits 3 when it is missing.

Usage:
    python tools/printed_first_move_check.py seimyo
    python tools/printed_first_move_check.py kanju --json
    python tools/printed_first_move_check.py seimyo --draw-ply 63
"""
import argparse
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

import validate  # noqa: E402
import dfpn_scan  # noqa: E402

SOURCES = {
    'seimyo': ('docs/seimyo-first-moves.json', 'edo/seimyo'),
    'kanju': ('docs/kanju-first-moves.json', 'meiji/kanju'),
}


def candidates(bd, rec, allow_drop=False):
    """Legal USI moves that match the recorded piece / promotion / square."""
    kind = rec['piece']
    want_prom = bool(rec['promoted'])
    tf, tr = int(rec['file']), int(rec['rank'])
    is_drop = u'打' in (rec.get('raw') or '')
    out = []
    if not is_drop:
        for (f, r), (color, k, already) in bd.sq.items():
            if color != bd.side or k != kind:
                continue
            usi = ('%d%s%d%s%s' % (f, chr(96 + r), tf, chr(96 + tr),
                                   '+' if want_prom and not already else ''))
            if (already or usi.endswith('+')) != want_prom:
                continue
            t = bd.clone()
            if validate.apply_usi(t, usi) is None:
                out.append(usi)
        if out or not allow_drop:
            return out
    if not want_prom and bd.hand[bd.side].get(kind, 0) > 0:
        usi = '%s*%d%s' % (kind, tf, chr(96 + tr))
        t = bd.clone()
        if validate.apply_usi(t, usi) is None:
            out.append(usi)
    return out


def wins(sfen, usi, draw_ply, max_nodes):
    board = cshogi.Board(sfen)
    mv = board.move_from_usi(usi)
    if mv == 0:
        return False
    child = board.copy()
    child.push(mv)
    if not child.is_check():
        # A tsume first move must give check.  cshogi's AND-node search also
        # requires the defender to be in check; calling it on a quiet position
        # crashes the native solver (found 2026-11-29).
        return False
    d = cshogi.DfPn(max(draw_ply, 1), max_nodes, max(draw_ply, 1))
    return bool(d.search_andnode(child))


def main(argv):
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument('collection', choices=sorted(SOURCES))
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--draw-ply', type=int, default=63)
    ap.add_argument('--max-nodes', type=int, default=3000000)
    ap.add_argument('--allow-drop-fallback', action='store_true',
                    help='if no piece can reach, also try the move as a drop')
    ap.add_argument('--out', help='also write the text report here')
    args = ap.parse_args(argv)
    if '--help' in argv or '-h' in argv:
        print(__doc__.strip())
        return 0
    if cshogi is None:
        print('cshogi is not installed: pip install cshogi', file=sys.stderr)
        return 3
    src, coll = SOURCES[args.collection]
    recs = json.load(io.open(os.path.join(ROOT, src),
                             encoding='utf-8'))['moves']
    rows = []
    for rec in recs:
        num = rec['number']
        path = os.path.join(ROOT, 'collections', coll, 'drafts',
                            '%03d.json' % num)
        if not os.path.exists(path):
            rows.append((num, 'NO_DRAFT', rec.get('raw'), ''))
            continue
        draft = json.load(io.open(path, encoding='utf-8'))
        sfen = draft.get('sfen') or ''
        if '?' in sfen:
            rows.append((num, 'BOARD_INCOMPLETE', rec.get('raw'), ''))
            continue
        bd, err = validate.parse_sfen(sfen)
        if err:
            rows.append((num, 'SFEN_ERROR', rec.get('raw'), err[0]))
            continue
        cands = candidates(bd, rec, args.allow_drop_fallback)
        if not cands:
            rows.append((num, 'NO_SUCH_MOVE', rec.get('raw'), ''))
            continue
        s = dfpn_scan.solver_sfen(sfen)
        hit = [u for u in cands if wins(s, u, args.draw_ply, args.max_nodes)]
        if hit:
            rows.append((num, 'MATCH', rec.get('raw'), ' '.join(hit)))
        else:
            rows.append((num, 'NOT_A_WINNING_MOVE', rec.get('raw'),
                         ' '.join(cands)))
    if args.json:
        for num, status, raw, extra in rows:
            print(json.dumps({'number': num, 'status': status,
                              'printed': raw, 'moves': extra},
                             ensure_ascii=False))
    else:
        counts = {}
        for r in rows:
            counts[r[1]] = counts.get(r[1], 0) + 1
        print('# printed first move: %s  %s'
              % (args.collection,
                 '  '.join('%s=%d' % (k, v)
                           for k, v in sorted(counts.items()))))
        lines = []
        for num, status, raw, extra in rows:
            if status != 'MATCH':
                lines.append('%3d  %-22s printed=%-9s %s'
                             % (num, status, raw or '?', extra))
        if args.out:
            with io.open(args.out, 'w', encoding='utf-8',
                         newline='\n') as f:
                f.write('# printed first move: %s  %s\n'
                        % (args.collection,
                           '  '.join('%s=%d' % (k, v)
                                     for k, v in sorted(counts.items()))))
                f.write('\n'.join(lines) + '\n')
        for line in lines:
            print(line)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
