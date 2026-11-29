# -*- coding: utf-8 -*-
"""build_mate_index.py — one machine-readable index of every DF-PN result.

Reads the per-collection reports and writes ``docs/mate-index.json``:

    {
      "generated_with": "docs/<coll>-dfpn.txt + docs/<coll>-unique-dfpn.txt",
      "collections": {
        "meijin": {
          "mate":      [{"number": 1, "proof": 1, "pv": ["G*6b"]}, ...],
          "no_mate":   [10, 66, ...],
          "unknown":   [],
          "skipped":   [],
          "hisshi":    [],
          "unique":    [ ... ],
          "multiple":  [{"number": 3, "heads": [...]}, ...]
        }, ...
      }
    }

Downstream consumers (the site, notebooks) get one stable file instead of
re-parsing five text reports.

Usage:
    python tools/build_mate_index.py
    python tools/build_mate_index.py --check
"""
import argparse
import glob
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

COLLS = ["meijin", "shiroto", "gyokuzu", "seimyo", "kanju"]


def parse_scan(path):
    out = {"mate": [], "no_mate": [], "unknown": [], "skipped": [],
           "hisshi": []}
    for line in io.open(path, encoding="utf-8"):
        m = re.match(r"\s*(\d+)\s+(MATE|NO_MATE|UNKNOWN|SKIP|HISSHI)\b(.*)",
                     line.rstrip())
        if not m:
            continue
        num = int(m.group(1))
        status = m.group(2)
        rest = m.group(3)
        if status == "MATE":
            g = re.match(r"\s+proof=(\d+)\s+nodes=\d+\s*(.*)", rest)
            out["mate"].append({"number": num, "proof": int(g.group(1)),
                                "pv": g.group(2).split()})
        elif status == "NO_MATE":
            out["no_mate"].append(num)
        elif status == "UNKNOWN":
            out["unknown"].append(num)
        elif status == "HISSHI":
            out["hisshi"].append(num)
        else:
            out["skipped"].append(num)
    return out


def parse_unique(path):
    out = {"unique": [], "multiple": []}
    if not os.path.exists(path):
        return out
    for line in io.open(path, encoding="utf-8"):
        m = re.match(r"\s*(\d+)\s+(unique|multiple)\s+proof=\d+\s*(.*)",
                     line.rstrip())
        if not m:
            continue
        num = int(m.group(1))
        rest = re.sub(r"distinct=\d+", "", m.group(3)).strip()
        if m.group(2) == "unique":
            out["unique"].append({"number": num, "move": rest.split()[0]})
        else:
            out["multiple"].append({"number": num, "heads": rest.split()})
    return out


COLL_PATHS = {
    "meijin": "taisho/meijin", "shiroto": "taisho/shiroto",
    "gyokuzu": "edo/gyokuzu", "seimyo": "edo/seimyo",
    "kanju": "meiji/kanju",
}


def quiet_wins(coll):
    """[{number, move, depth}] for drafts whose features carry a quiet win."""
    out = []
    pattern = os.path.join(ROOT, "collections", COLL_PATHS.get(coll, ""),
                           "drafts", "*.json")
    for path in sorted(glob.glob(pattern)):
        rec = json.load(open(path, encoding="utf-8"))
        f = rec.get("features") or {}
        if f.get("quiet_win"):
            out.append({"number": rec["number"], "move": f["quiet_win"],
                        "depth": f.get("quiet_win_depth", 1)})
    return out


def build():
    data = {"generated_with": "docs/<coll>-dfpn.txt + "
                             "docs/<coll>-unique-dfpn.txt",
            "collections": {}}
    for coll in COLLS:
        scan = os.path.join(ROOT, "docs", "%s-dfpn.txt" % coll)
        uniq = os.path.join(ROOT, "docs", "%s-unique-dfpn.txt" % coll)
        if not os.path.exists(scan):
            continue
        block = parse_scan(scan)
        block.update(parse_unique(uniq))
        block["quiet_wins"] = quiet_wins(coll)
        data["collections"][coll] = block
    return data


def render(data):
    return json.dumps(data, ensure_ascii=False, indent=1) + "\n"


def main(argv):
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    if "--help" in argv or "-h" in argv:
        print(__doc__.strip())
        return 0
    text = render(build())
    path = os.path.join(ROOT, "docs", "mate-index.json")
    if args.check:
        if not os.path.exists(path) or io.open(path, encoding="utf-8").read() != text:
            print("%s is stale" % path, file=sys.stderr)
            return 1
        print("%s is up to date" % path)
        return 0
    io.open(path, "w", encoding="utf-8", newline="\n").write(text)
    print("wrote", path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
