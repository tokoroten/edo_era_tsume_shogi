# -*- coding: utf-8 -*-
"""check_all.py — run the whole CI suite locally in one command.

The individual commands are listed in docs/validation.md; this runner keeps the
list in one place so a contributor does not have to copy them.  It is the same
set the GitHub workflow runs, plus the two report checks.

Usage:
    python tools/check_all.py          # everything
    python tools/check_all.py --fast   # skip the test suite
"""
import argparse
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CHECKS = [
    ("problem records", ["tools/validate.py",
                         "collections/*/*/problems/*.json"]),
    ("collection records", ["tools/validate.py",
                            "collections/*/*/collection.json"]),
    ("staging drafts", ["tools/validate.py", "--draft"]),
    ("procedure records", ["tools/validate.py", "--procedures"]),
    ("material audit", ["tools/material_audit.py", "--check"]),
    ("solutions docs", ["tools/build_solutions_doc.py", "all", "--check"]),
    ("mate index", ["tools/build_mate_index.py", "--check"]),
    ("df-pn lines replay", ["tools/verify_pv.py"]),
    ("hon solutions replay", ["tools/replay_solutions.py", "--check"]),
    ("web data", ["tools/build_web.py", "--check"]),
    ("drafts page", ["tools/build_drafts_page.py", "--check"]),
    ("procedures page", ["tools/build_procedures_page.py", "--check"]),
    ("review page", ["tools/build_review_page.py", "--check"]),
    ("doc links", ["tools/check_doc_links.py", "--check"]),
    ("test suite", ["tests/run_tests.py"]),
]


def main(argv):
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("--fast", action="store_true")
    args = ap.parse_args(argv)
    if "--help" in argv or "-h" in argv:
        print(__doc__.strip())
        return 0
    checks = [c for c in CHECKS if not (args.fast and c[0] == "test suite")]
    failed = 0
    for name, cmd in checks:
        t0 = time.monotonic()
        res = subprocess.run([sys.executable] + cmd, cwd=ROOT,
                             capture_output=True, text=True,
                             encoding="utf-8", errors="replace")
        el = time.monotonic() - t0
        ok = res.returncode == 0
        print("%-22s %-5s %6.1fs" % (name, "PASS" if ok else "FAIL", el))
        if not ok:
            failed += 1
            tail = (res.stdout or "")[-600:] + (res.stderr or "")[-600:]
            print(tail)
    print("%d checks, %d failed" % (len(checks), failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
