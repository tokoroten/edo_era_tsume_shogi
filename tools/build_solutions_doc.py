# -*- coding: utf-8 -*-
"""build_solutions_doc.py — write docs/<coll>-solutions.md from the DF-PN scan.

The old table was generated from the pure-Python scan, so it missed the figures
that only DF-PN can prove and it kept some illegal 打ち歩詰め lines (fixed
2026-11-29).  This generator reads the verified DF-PN report instead:

    docs/<coll>-dfpn.txt          number, proof depth, principal variation
    docs/<coll>-unique-dfpn.txt   unique / multiple first move
    collections/*/<coll>/drafts   the page reference (R0000007右 …)

Usage:
    python tools/build_solutions_doc.py shiroto
    python tools/build_solutions_doc.py shiroto --check

``--check`` exits 1 when the file on disk differs from what would be written.
"""
import argparse
import glob
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

COLLS = {
    'shiroto': 'taisho/shiroto',
    'meijin': 'taisho/meijin',
    'gyokuzu': 'edo/gyokuzu',
    'seimyo': 'edo/seimyo',
    'kanju': 'meiji/kanju',
}

TITLES = {
    'shiroto': u'素人詰将棋',
    'meijin': u'名人詰将棋百番',
    'gyokuzu': u'玉図百番',
    'seimyo': u'将棋精妙',
    'kanju': u'将棋貫珠',
}


def read_scan(coll):
    path = os.path.join(ROOT, 'docs', '%s-dfpn.txt' % coll)
    out = {}
    for line in io.open(path, encoding='utf-8'):
        m = re.match(r'\s*(\d+)\s+MATE\s+proof=(\d+)\s+nodes=\d+\s+(.*)',
                     line.rstrip())
        if m:
            out[int(m.group(1))] = (int(m.group(2)), m.group(3).split())
    return out


def read_unique(coll):
    path = os.path.join(ROOT, 'docs', '%s-unique-dfpn.txt' % coll)
    out = {}
    if not os.path.exists(path):
        return out
    for line in io.open(path, encoding='utf-8'):
        m = re.match(r'\s*(\d+)\s+(unique|multiple)\b', line)
        if m:
            out[int(m.group(1))] = m.group(2)
    return out


def read_pages(coll_dir):
    out = {}
    for path in glob.glob(os.path.join(ROOT, 'collections', coll_dir,
                                       'drafts', '*.json')):
        rec = json.load(io.open(path, encoding='utf-8'))
        page = (rec.get('source') or {}).get('page') or ''
        m = re.search(r'(R\d{7}[右左])', page)
        out[rec['number']] = m.group(1) if m else '?'
    return out


def build(coll):
    mates = read_scan(coll)
    uniq = read_unique(coll)
    pages = read_pages(COLLS[coll])
    lines = []
    lines.append('# %s: 詰みを證明した圖（2026-11-29・DF-PN）'
                 % TITLES.get(coll, coll))
    lines.append('')
    lines.append('`docs/%s-dfpn.txt` から生成。手數は**證明深さ**（plies）で、'
                 '全應手を覆う最小値。' % coll)
    lines.append('初手一意は `docs/%s-unique-dfpn.txt`（unique / multiple）。' %
                 coll)
    lines.append('手順は DF-PN が返した主變化で、打ち歩詰めを含まない。')
    lines.append('')
    lines.append('| 圖 | 頁 | 手數 | 初手一意 | 手順 |')
    lines.append('|---|---|---|---|---|')
    for num in sorted(mates):
        depth, pv = mates[num]
        mark = {'unique': '○', 'multiple': '複'}.get(uniq.get(num), '—')
        lines.append('| %d | %s | %d | %s | %s |'
                     % (num, pages.get(num, '?'), depth, mark, ' '.join(pv)))
    lines.append('')
    return '\n'.join(lines)


def main(argv):
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument('collection', nargs='?', default='all',
                    choices=sorted(COLLS) + ['all'])
    ap.add_argument('--check', action='store_true')
    args = ap.parse_args(argv)
    if '--help' in argv or '-h' in argv:
        print(__doc__.strip())
        return 0
    targets = (sorted(COLLS) if args.collection == 'all'
               else [args.collection])
    stale = 0
    for coll in targets:
        text = build(coll)
        path = os.path.join(ROOT, 'docs', '%s-solutions.md' % coll)
        if args.check:
            current = io.open(path, encoding='utf-8').read()
            if current != text:
                print('%s is stale' % path, file=sys.stderr)
                stale += 1
            else:
                print('%s is up to date' % path)
            continue
        with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
        print('wrote', path)
    return 1 if stale else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
