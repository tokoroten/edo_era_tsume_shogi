# -*- coding: utf-8 -*-
"""check_doc_links.py — make sure local Markdown links point at real files.

Scans `docs/*.md` and the READMEs for links of the form `](target)`, ignores
http(s) links and in-page anchors, and resolves relative paths against the
file that contains them.  Catches renamed or deleted files that the docs still
mention.

Usage:
    python tools/check_doc_links.py
    python tools/check_doc_links.py --check   # exit 1 when a link is broken
"""
import argparse
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINK = re.compile(r'\]\(([^)\s]+)\)')


def targets():
    files = (sorted(glob.glob(os.path.join(ROOT, 'docs', '*.md')))
             + [os.path.join(ROOT, 'README.md'),
                os.path.join(ROOT, 'README.ja.md'),
                os.path.join(ROOT, 'CONTRIBUTING.md')])
    return [p for p in files if os.path.exists(p)]


def check():
    bad = []
    for path in targets():
        base = os.path.dirname(path)
        text = io.open(path, encoding='utf-8', errors='replace').read()
        for m in LINK.finditer(text):
            t = m.group(1)
            if t.startswith(('http://', 'https://', 'mailto:', '#')):
                continue
            t = t.split('#', 1)[0]
            if not t:
                continue
            target = os.path.normpath(os.path.join(base, t))
            if not os.path.exists(target):
                bad.append((os.path.relpath(path, ROOT), m.group(1)))
    return bad


def main(argv):
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument('--check', action='store_true')
    args = ap.parse_args(argv)
    if '--help' in argv or '-h' in argv:
        print(__doc__.strip())
        return 0
    bad = check()
    print('%d files scanned; broken links %d' % (len(targets()), len(bad)))
    for rel, link in bad:
        print('  %s -> %s' % (rel, link))
    return 1 if (bad and args.check) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
