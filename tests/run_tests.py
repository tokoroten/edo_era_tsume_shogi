#!/usr/bin/env python3
"""run_tests.py — unittest suite for Open Tsume (stdlib only, MIT).

- Every problem JSON under collections/ passes tools/validate.py.
- Spot checks: zukou-002 solution length/parity and known final move.
- Schema file is valid JSON and every record carries required top keys.
"""
import glob
import io
import json
import os
import re
import sys
import tempfile
import unittest

from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import validate  # noqa: E402


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def all_problems():
    return sorted(glob.glob(
        os.path.join(ROOT, "collections", "*", "*", "problems", "*.json")))


def all_collections():
    return sorted(glob.glob(
        os.path.join(ROOT, "collections", "*", "*", "collection.json")))


def first_move_checks(m, bd, ksq):
    """Direct check by the moved piece, or a recorded discovered check.

    A discovered check is recorded with check="discovered" and the mover's
    origin; the king must not already be in check, and moving that piece
    away must expose a sente line to the king.
    """
    dest = (m["file"], m["rank"])
    piece = ["b", m["piece"], bool(m.get("promoted"))]
    bd2 = bd.clone()
    bd2.sq.pop(ksq, None)
    bd2.sq[dest] = piece
    if ksq in validate.pseudo_targets(bd2, dest):
        return True
    if m.get("check") != "discovered":
        return False
    origin = m.get("origin") or {}
    if "file" not in origin or "rank" not in origin:
        return False
    if validate.is_attacked(bd, ksq, "b"):
        return False
    bd3 = bd.clone()
    bd3.sq.pop(ksq, None)
    bd3.sq.pop((origin["file"], origin["rank"]), None)
    bd3.sq[dest] = piece
    return validate.is_attacked(bd3, ksq, "b")


class TestDataset(unittest.TestCase):
    def test_problems_exist(self):
        self.assertTrue(all_problems(), "no problem files found")

    def test_all_records_validate(self):
        bad = []
        for p in all_problems():
            errors, _ = validate.validate_file(p)
            if errors:
                bad.append((p, errors))
        self.assertEqual(bad, [], f"validation failures: {bad}")

    def test_schema_file_valid(self):
        sp = os.path.join(ROOT, "schema", "problem.schema.json")
        schema = load_json(sp)
        self.assertEqual(schema["type"], "object")
        self.assertIn("sfen", schema["properties"])

    def test_zukou002_spotcheck(self):
        p = os.path.join(ROOT, "collections", "edo", "zukou",
                         "problems", "002.json")
        rec = load_json(p)
        self.assertEqual(rec["id"], "zukou-002")
        self.assertEqual(rec["solution_moves"], 21)
        self.assertEqual(len(rec["solution_usi"]), 21)
        self.assertTrue(rec["sfen"].split(" ")[1] == "b")
        self.assertTrue(rec["verification"]["needs_manual_review"])

    def test_collection_consistency(self):
        for cpath in glob.glob(os.path.join(
                ROOT, "collections", "*", "*", "collection.json")):
            cid = load_json(cpath)["collection_id"]
            nums = sorted(load_json(p)["number"]
                          for p in all_problems()
                          if f"/{cid}/problems/" in p.replace(os.sep, "/"))
            self.assertEqual(sorted(load_json(cpath)["problems_transcribed"]),
                             nums, f"collection {cid} mismatch")

    def test_collection_schema_valid(self):
        cpaths = all_collections()
        self.assertTrue(cpaths, "no collection.json files found")
        schema = load_json(
            os.path.join(ROOT, "schema", "collection.schema.json"))
        self.assertEqual(schema["type"], "object")
        self.assertIn("collection_id", schema["required"])
        self.assertIn("digital", schema["properties"]["source"]["properties"])
        bad = []
        for cpath in cpaths:
            rec = load_json(cpath)
            for key in schema["required"]:
                if key not in rec:
                    bad.append((cpath, f"missing field: {key}"))
            if not isinstance(rec.get("source", {}).get("digital"), dict):
                bad.append((cpath, "source.digital must be an object"))
            errors, _ = validate.validate_collection(rec)
            if errors:
                bad.append((cpath, errors))
            ferrs, _ = validate.validate_file(cpath)
            if ferrs:
                bad.append((cpath + " via validate_file", ferrs))
        self.assertEqual(bad, [], f"collection schema failures: {bad}")

    def test_intended_solution_fields(self):
        schema = load_json(
            os.path.join(ROOT, "schema", "problem.schema.json"))
        for key in ("intended_solution_usi", "intended_solution_moves",
                    "intended_solution_source"):
            self.assertIn(key, schema["properties"],
                          f"schema missing {key}")
        self.assertIn("intended_solution_verified",
                      schema["properties"]["status"]["properties"],
                      "schema status missing intended_solution_verified")
        bad = []
        for p in all_problems():
            rec = load_json(p)
            iusi = rec.get("intended_solution_usi", None)
            imoves = rec.get("intended_solution_moves", None)
            isrc = rec.get("intended_solution_source", None)
            if iusi is None and imoves is None and isrc is None:
                flag = rec.get("status", {}).get(
                    "intended_solution_verified", False)
                if flag is not False:
                    bad.append((p, "untranscribed but flag is not false"))
                continue
            if iusi is not None:
                if not isinstance(iusi, list) or not iusi:
                    bad.append((p, "intended_solution_usi not non-empty"))
                    continue
                for m in iusi:
                    if not validate.USI_MOVE_RE.match(m):
                        bad.append((p, f"bad intended USI: {m!r}"))
                if imoves is not None and imoves != len(iusi):
                    bad.append((p, "intended_solution_moves != "
                                   "len(intended_solution_usi)"))
                bd, serrs = validate.parse_sfen(rec["sfen"])
                if serrs or bd is None:
                    bad.append((p, f"SFEN unusable for replay: {serrs}"))
                    continue
                pos = bd.clone()
                for i, m in enumerate(iusi):
                    e = validate.apply_usi(pos, m)
                    if e:
                        bad.append(
                            (p, f"intended move {i + 1} ({m}) illegal: {e}"))
                        break
            if isrc is not None and not isinstance(isrc, str):
                bad.append((p, "intended_solution_source not str/null"))
        self.assertEqual(bad, [], f"intended solution failures: {bad}")


def make_draft_record(**over):
    rec = {
        "id": "gyokuzu-001",
        "collection_id": "gyokuzu",
        "number": 1,
        "author": "桑原君仲",
        "published_year": 1836,
        "period": "Edo",
        "sfen": "?8/9/9/9/9/4k4/9/9/9 b - 1",
        "solution_usi": [],
        "solution_moves": 0,
        "status": {
            "position_verified": False,
            "solution_verified": False,
            "unique_solution_verified": False,
        },
        "verification": {
            "method": "draft transcription in progress",
            "tool": "tools/validate.py --draft",
            "checked_date": None,
            "transcribed_by": None,
            "transcribed_from": None,
            "transcribed_date": None,
            "reference_urls": [],
            "needs_manual_review": True,
        },
        "source": {
            "title": "将棋玉図・将棋玉図詰手",
            "repository": "国立国会図書館",
            "identifier": "NDLBibID:000000493916 / 請求記号:209-462",
            "page": None,
            "url": "https://ndlsearch.ndl.go.jp/books/R100000002-I000000493916",
            "edition": None,
        },
        "rights": {
            "original_work": "Public Domain",
            "dataset_record": "CC0-1.0",
        },
        "notes": ["draft staging fixture (temporary data only)"],
    }
    rec.update(over)
    return rec


def write_temp_draft(tmpdir, rec, name="001.json"):
    ddir = os.path.join(tmpdir, "drafts")
    os.makedirs(ddir, exist_ok=True)
    path = os.path.join(ddir, name)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rec, f, ensure_ascii=False, indent=2)
    return path


class TestDraft(unittest.TestCase):
    def test_draft_allows_question_and_empty_solution(self):
        rec = make_draft_record()
        errors, warnings, gaps = validate.validate_draft_record(rec)
        self.assertEqual(errors, [])
        self.assertTrue(any("'?' " in g or "'?'" in g for g in gaps),
                        f"expected sfen gap, got: {gaps}")
        self.assertTrue(any("solution_usi empty" in g for g in gaps),
                        f"expected solution gap, got: {gaps}")

    def test_draft_file_roundtrip_temp(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_temp_draft(tmp, make_draft_record())
            errors, warnings, gaps = validate.validate_file(
                path, draft=True)
            self.assertEqual(errors, [])
            self.assertTrue(gaps)
            # strict mode must refuse drafts/ files explicitly
            serrs, _ = validate.validate_file(path)
            self.assertTrue(serrs)
            self.assertTrue(any("--draft" in e for e in serrs))

    def test_strict_still_rejects_question_and_empty(self):
        rec = make_draft_record()
        errors, _ = validate.validate_record(rec)
        self.assertTrue(errors, "strict must reject '?' sfen/empty solution")

    def test_draft_rejects_bad_id(self):
        rec = make_draft_record(id="BAD-ID")
        errors, _, _ = validate.validate_draft_record(rec)
        self.assertTrue(errors)
        self.assertTrue(any("bad id" in e for e in errors))

    def test_draft_rejects_non_draft_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            ppath = os.path.join(tmp, "problems", "001.json")
            os.makedirs(os.path.dirname(ppath), exist_ok=True)
            with open(ppath, "w", encoding="utf-8") as f:
                json.dump(make_draft_record(), f)
            errors, _, _ = validate.validate_file(ppath, draft=True)
            self.assertTrue(errors)
            self.assertTrue(any("drafts/" in e for e in errors))

    def test_draft_complete_delegates_to_strict(self):
        src = os.path.join(ROOT, "collections", "edo", "zukou",
                           "problems", "002.json")
        rec = load_json(src)
        with tempfile.TemporaryDirectory() as tmp:
            path = write_temp_draft(tmp, rec, name="002.json")
            d_errors, _, d_gaps = validate.validate_file(
                path, draft=True)
            s_errors, _ = validate.validate_record(rec)
            self.assertEqual(d_errors, s_errors)
            if not s_errors:
                self.assertEqual(d_gaps, [])

    def test_draft_flags_illegal_position(self):
        rec = make_draft_record(
            sfen="1B1S2R2/3PgLP+P1/8P/2Pk+PP3/1S4+Pg1/1P1L1S2N/5N3/8L/9 b B2GS 1")
        errors, _, gaps = validate.validate_draft_record(rec)
        self.assertEqual(errors, [])
        self.assertTrue(any("illegal position" in g for g in gaps),
                        f"expected illegal-position gap, got: {gaps}")
        ok = make_draft_record(
            sfen="4k4/9/9/9/9/9/9/9/9 b RBGSN 1")
        _, _, gaps2 = validate.validate_draft_record(ok)
        self.assertFalse(any("illegal position" in g for g in gaps2),
                         f"unexpected illegal-position gap: {gaps2}")

    def test_draft_empty_glob_ok(self):
        with tempfile.TemporaryDirectory() as tmp:
            rc = validate.main(
                [os.path.join(tmp, "drafts", "*.json")], draft=True)
            self.assertEqual(rc, 0)

    def test_no_drafts_in_strict_suite(self):
        probs = all_problems()
        self.assertTrue(probs)
        leaked = [p for p in probs
                  if "/drafts/" in p.replace(os.sep, "/")]
        self.assertEqual(leaked, [])
        # build_web source glob must also exclude drafts/
        import build_web  # noqa: E402
        web_src = sorted(glob.glob(os.path.join(
            ROOT, "collections", "*", "*", "problems", "*.json")))
        leaked_web = [p for p in web_src
                      if "/drafts/" in p.replace(os.sep, "/")]
        self.assertEqual(leaked_web, [])


def make_procedure_record(n_plies=3, **over):
    moves = []
    for i in range(1, n_plies + 1):
        moves.append({
            "col": "S1", "n": i,
            "piece": "R" if i % 2 else "K",
            "dest": "same" if i > 1 else "89",
            "marker": "-",
        })
    rec = {
        "collection_id": "seimyo",
        "pid": "861217",
        "leaf": "R0000002",
        "covers_problems": [1],
        "transcription": {"method": "test", "verified": True},
        "moves": moves,
    }
    rec.update(over)
    return rec


class TestProcedure(unittest.TestCase):
    def test_odd_plies_ok(self):
        errors, warnings, gaps = validate.validate_procedure_record(
            make_procedure_record(3))
        self.assertEqual(errors, [])
        self.assertFalse(any("even" in g for g in gaps), gaps)

    def test_even_plies_reported(self):
        _, _, gaps = validate.validate_procedure_record(
            make_procedure_record(4))
        self.assertTrue(any("even" in g for g in gaps), gaps)

    def test_first_move_cannot_be_same(self):
        rec = make_procedure_record(3)
        rec["moves"][0]["dest"] = "same"
        errors, _, _ = validate.validate_procedure_record(rec)
        self.assertTrue(any("cannot be 'same'" in e for e in errors), errors)

    def test_bad_marker_and_piece(self):
        rec = make_procedure_record(3)
        rec["moves"][0]["marker"] = "x"
        rec["moves"][1]["piece"] = "W"
        errors, _, _ = validate.validate_procedure_record(rec)
        self.assertTrue(any("bad marker" in e for e in errors), errors)
        self.assertTrue(any("bad piece" in e for e in errors), errors)

    def test_move_numbers_must_be_sequential(self):
        rec = make_procedure_record(3)
        rec["moves"][2]["n"] = 5
        errors, _, _ = validate.validate_procedure_record(rec)
        self.assertTrue(any("must run 1..N" in e for e in errors), errors)

    def test_draft_flags_piece_budget(self):
        rec = make_draft_record(
            sfen="4k4/9/9/9/GGGGG4/9/9/9/9 b - 1")
        errors, _, gaps = validate.validate_draft_record(rec)
        self.assertEqual(errors, [])
        self.assertTrue(any("piece budget" in g for g in gaps), gaps)

    def test_draft_flags_dead_piece(self):
        rec = make_draft_record(
            sfen="P3k4/9/9/9/9/9/9/9/9 b - 1")
        errors, _, gaps = validate.validate_draft_record(rec)
        self.assertEqual(errors, [])
        self.assertTrue(any("dead piece" in g for g in gaps), gaps)
        # A promoted pawn (と) on the last rank moves like a gold, so it is
        # not dead; the check must ignore promoted pieces.
        promoted = make_draft_record(
            sfen="+P3k4/9/9/9/9/9/9/9/9 b - 1")
        _, _, gaps2 = validate.validate_draft_record(promoted)
        self.assertFalse(any("dead piece" in g for g in gaps2), gaps2)

    def test_draft_flags_nifu(self):
        rec = make_draft_record(
            sfen="4k4/9/9/9/P8/P8/9/9/9 b - 1")
        errors, _, gaps = validate.validate_draft_record(rec)
        self.assertEqual(errors, [])
        self.assertTrue(any("nifu" in g for g in gaps), gaps)
        ok = make_draft_record(
            sfen="4k4/9/9/9/P8/1P7/9/9/9 b - 1")
        _, _, gaps2 = validate.validate_draft_record(ok)
        self.assertFalse(any("nifu" in g for g in gaps2), gaps2)
        # A promoted pawn (と) sharing a file with a live pawn is not nifu.
        promoted = make_draft_record(
            sfen="4k4/9/9/9/+P8/P8/9/9/9 b - 1")
        _, _, gaps3 = validate.validate_draft_record(promoted)
        self.assertFalse(any("nifu" in g for g in gaps3), gaps3)

    def test_last_move_king_flagged(self):
        rec = make_procedure_record(3)
        rec["moves"][-1]["piece"] = "K"
        _, _, gaps = validate.validate_procedure_record(rec)
        self.assertTrue(any("king move" in g for g in gaps), gaps)

    def test_unverified_is_warning(self):
        rec = make_procedure_record(3)
        rec["transcription"]["verified"] = False
        errors, warnings, _ = validate.validate_procedure_record(rec)
        self.assertEqual(errors, [])
        self.assertTrue(any("verified" in w for w in warnings), warnings)

    def test_repo_procedures_pass(self):
        rc = validate.main([], procedures=True)
        self.assertEqual(rc, 0)


class TestIiifCrop(unittest.TestCase):
    def test_build_url(self):
        import iiif_crop
        url = iiif_crop.build_url("861217", "R0000002",
                                  "pct:40.8,16,4.8,66", 900)
        self.assertEqual(
            url,
            "https://dl.ndl.go.jp/api/iiif/861217/R0000002/"
            "pct:40.8,16,4.8,66/900,/0/default.jpg")

    def test_build_url_full(self):
        import iiif_crop
        self.assertTrue(iiif_crop.build_url("861192", "R0000021",
                                            "full", 1600).endswith(
            "/R0000021/full/1600,/0/default.jpg"))


class TestSeimyoLedger(unittest.TestCase):
    def test_ledger_qcounts_match_drafts(self):
        import re
        doc = os.path.join(ROOT, "docs", "seimyo-transcription.md")
        with open(doc, encoding="utf-8") as f:
            text = f.read()
        start = text.index("## 台帳")
        end = text.index("## ", start + 5)
        rows = [l for l in text[start:end].splitlines()
                if re.match(r"^\| \S+番 \|", l)]
        self.assertEqual(len(rows), 100, "ledger should have 100 rows")
        bad = []
        for i, row in enumerate(rows, 1):
            cells = [c.strip() for c in row.strip("|").split("|")]
            try:
                want = int(cells[3])
            except (IndexError, ValueError):
                bad.append((i, "unparsable ? cell"))
                continue
            p = os.path.join(ROOT, "collections", "edo", "seimyo",
                             "drafts", "%03d.json" % i)
            with open(p, encoding="utf-8") as f:
                rec = json.load(f)
            got = rec["sfen"].count("?")
            if got != want:
                bad.append((i, "%d != %d" % (want, got)))
        self.assertEqual(bad, [], "ledger ? counts out of sync: %s" % bad[:5])


class TestSeimyoHandLedger(unittest.TestCase):
    KANJI = {"歩": "P", "香": "L", "桂": "N", "銀": "S",
             "金": "G", "角": "B", "飛": "R", "玉": "K"}
    DIGITS = {"一": 1, "二": 2, "三": 3, "四": 4,
              "五": 5, "六": 6, "七": 7, "八": 8,
              "九": 9, "十": 10}

    def parse(self, text):
        t = text.split("＋")[0].replace("枚", "")
        out = []
        for ch in t:
            if ch in self.KANJI:
                out.append(self.KANJI[ch])
            elif ch.isdigit():
                if not out:
                    return None
                out.extend([out[-1]] * (int(ch) - 1))
            elif ch in self.DIGITS:
                if not out:
                    return None
                out.extend([out[-1]] * (self.DIGITS[ch] - 1))
            else:
                return None
        return sorted(out)

    def test_ledger_hands_are_subset_of_drafts(self):
        import re
        doc = os.path.join(ROOT, "docs", "seimyo-transcription.md")
        with open(doc, encoding="utf-8") as f:
            text = f.read()
        start = text.index("## 台帳")
        end = text.index("## ", start + 5)
        rows = [l for l in text[start:end].splitlines()
                if re.match(r"^\| \S+番 \|", l)]
        self.assertEqual(len(rows), 100)
        bad = []
        for i, row in enumerate(rows, 1):
            cells = [c.strip() for c in row.strip("|").split("|")]
            want = cells[2]
            if want in ("—", "-", "なし", "記載なし"):
                continue
            parsed = self.parse(want)
            if parsed is None:
                bad.append((i, "unparsable", want))
                continue
            path = os.path.join(ROOT, "collections", "edo", "seimyo",
                                "drafts", "%03d.json" % i)
            with open(path, encoding="utf-8") as f:
                hand = json.load(f)["sfen"].split(" ")[2]
            got = []
            n = 0
            for ch in hand:
                if ch.isdigit():
                    n = n * 10 + int(ch)
                    continue
                got.extend([ch] * max(n, 1))
                n = 0
            missing = [x for x in parsed if parsed.count(x) > got.count(x)]
            if missing:
                bad.append((i, want, hand))
        self.assertEqual(bad, [], "ledger hand missing in sfen: %s" % bad[:5])


class TestSeimyoFirstMoves(unittest.TestCase):
    def test_first_moves_check_the_king(self):
        path = os.path.join(ROOT, "docs", "seimyo-first-moves.json")
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        self.assertTrue(data["moves"])
        bad = []
        for m in data["moves"]:
            if m.get("head_unassigned"):
                continue
            draft = os.path.join(ROOT, "collections", "edo", "seimyo",
                                 "drafts", "%03d.json" % m["number"])
            with open(draft, encoding="utf-8") as f:
                rec = json.load(f)
            bd, errs = validate.parse_sfen(rec["sfen"].replace("?", "1"))
            if bd is None:
                bad.append((m["number"], "sfen: %s" % errs))
                continue
            ksq = validate.find_king(bd, "w")
            if ksq is None:
                bad.append((m["number"], "no gote king"))
                continue
            if not first_move_checks(m, bd, ksq):
                bad.append((m["number"], "move does not check"))
        self.assertEqual(bad, [], "seimyo first-move checks failed: %s" % bad[:5])


class TestWebPages(unittest.TestCase):
    def test_procedures_page_cards(self):
        import re
        s = open(os.path.join(ROOT, "web", "procedures.html"),
                 encoding="utf-8").read()
        cards = re.findall(
            r'<div class="card" id="([^"]+)">(.*?)</div>', s, re.S)
        self.assertEqual(len(cards), 42,
                         "procedures page should have 42 cards")
        self.assertEqual(len({c for c, _ in cards}), 42,
                         "duplicate card ids")
        for cid, body in cards:
            self.assertIn("<img", body, cid)
            self.assertIn("worksheets/", body, cid)
            self.assertIn("issues/new", body, cid)

    def test_drafts_page_cards(self):
        import re
        s = open(os.path.join(ROOT, "web", "drafts.html"),
                 encoding="utf-8").read()
        expected = len(glob.glob(os.path.join(
            ROOT, "collections", "*", "*", "drafts", "*.json")))
        ids = re.findall(r'<div class="card" id="([^"]+)"', s)
        self.assertEqual(len(ids), expected)
        self.assertEqual(len(set(ids)), expected, "duplicate draft card ids")
        self.assertEqual(s.count("issues/new"), expected)
        cards = s.split('<div class="card" id="')[1:]
        no_board = [c.split('"')[0] for c in cards if 'class="board"' not in c]
        self.assertEqual(no_board, [], "draft cards without current board")
        no_img = [c.split('"')[0] for c in cards if "<img" not in c]
        self.assertEqual(no_img, [], "draft cards without scan image")


class TestKanjuLedger(unittest.TestCase):
    def test_ledger_qcounts_match_drafts(self):
        import re
        doc = os.path.join(ROOT, "docs", "kanju-transcription.md")
        with open(doc, encoding="utf-8") as f:
            text = f.read()
        start = text.index("## 4. 既読台帳")
        end = text.index("## 5. ")
        rows = [l for l in text[start:end].splitlines()
                if re.match(r"^\| \S+ \|", l)]
        rows = [r for r in rows
                if r.strip("|").split("|")[0].strip() != "番"]
        self.assertEqual(len(rows), 50, "kanju ledger should have 50 rows")
        bad = []
        for i, row in enumerate(rows, 1):
            cells = [c.strip() for c in row.strip("|").split("|")]
            try:
                want = int(cells[3])
            except (IndexError, ValueError):
                bad.append((i, "unparsable ? cell"))
                continue
            path = os.path.join(ROOT, "collections", "meiji", "kanju",
                                "drafts", "%03d.json" % i)
            with open(path, encoding="utf-8") as f:
                rec = json.load(f)
            got = rec["sfen"].count("?")
            if got != want:
                bad.append((i, "%d != %d" % (want, got)))
        self.assertEqual(bad, [],
                         "kanju ledger ? counts out of sync: %s" % bad[:5])


class TestKanjuHandLedger(unittest.TestCase):
    """Ledger 持駒 and source.page must quote the same printed hand."""

    KANJI = {"歩": "P", "香": "L", "桂": "N", "銀": "S",
             "金": "G", "角": "B", "飛": "R", "玉": "K"}
    DIGITS = {"二": 2, "三": 3, "四": 4, "五": 5, "六": 6,
              "七": 7, "八": 8, "九": 9, "十": 10}

    def normalize(self, text):
        t = text.replace("枚", "").replace("「", "").replace("」", "")
        out = []
        for ch in t:
            if ch in self.KANJI:
                out.append(self.KANJI[ch])
            elif ch.isdigit():
                if not out:
                    return None
                out.extend([out[-1]] * (int(ch) - 1))
            elif ch in self.DIGITS:
                if not out:
                    return None
                out.extend([out[-1]] * (self.DIGITS[ch] - 1))
            else:
                return None
        return sorted(out)

    def test_ledger_hands_match_printed_source(self):
        import re
        doc = os.path.join(ROOT, "docs", "kanju-transcription.md")
        with open(doc, encoding="utf-8") as f:
            text = f.read()
        start = text.index("## 4. 既読台帳")
        end = text.index("## 5. ", start)
        rows = [l for l in text[start:end].splitlines()
                if re.match(r"^\| \S+ \|", l)]
        rows = [r for r in rows
                if r.strip("|").split("|")[0].strip() != "番"]
        self.assertEqual(len(rows), 50)
        bad = []
        for i, row in enumerate(rows, 1):
            cells = [c.strip() for c in row.strip("|").split("|")]
            ledger = cells[2]
            path = os.path.join(ROOT, "collections", "meiji", "kanju",
                                "drafts", "%03d.json" % i)
            with open(path, encoding="utf-8") as f:
                page = json.load(f)["source"].get("page") or ""
            j = page.find("持駒")
            seg = None
            if j >= 0:
                seg = page[j + 2:].split(")")[0].strip().strip("「」")
                seg = seg.replace("相当", "").strip()
            if seg is not None:
                seg = seg.strip()
            none_marked = ("持駒記載なし" in page) or (seg in ("なし", ""))
            want = None if none_marked else self.normalize(seg or "")
            if ledger in ("記載なし", "なし"):
                if want:
                    bad.append((i, ledger, seg))
                continue
            got = self.normalize(ledger)
            if got is None or got != want:
                bad.append((i, ledger, seg))
        self.assertEqual(bad, [], "ledger vs printed hand: %s" % bad[:5])


class TestDraftNumbering(unittest.TestCase):
    """A draft's file number must equal the 題番 in its source.page."""

    DIGITS = {ch: i for i, ch in enumerate("一二三四五六七八九", 1)}
    DIGITS.update({ch: i for i, ch in enumerate("壹貳叄肆伍陸柒捌玖", 1)})
    PATTERN = re.compile(
        r"^NDL PID:\d+ R\d{7}[左右] "
        r"([一二三四五六七八九十百壹貳叄肆伍陸柒捌玖]+)番")

    def number(self, text):
        total = cur = 0
        for ch in text:
            if ch == "百":
                total += (cur or 1) * 100
                cur = 0
            elif ch == "十":
                total += (cur or 1) * 10
                cur = 0
            else:
                cur = self.DIGITS[ch]
        return total + cur

    def test_draft_number_matches_printed_label(self):
        checked = 0
        for path in sorted(glob.glob(os.path.join(
                ROOT, "collections", "*", "*", "drafts", "*.json"))):
            data = load_json(path)
            m = self.PATTERN.match(data.get("source", {}).get("page", ""))
            if not m:
                continue
            number = int(re.search(r"(\d+)\.json$", path).group(1))
            self.assertEqual(self.number(m.group(1)), number, path)
            checked += 1
        self.assertGreater(checked, 250)


class TestDraftPids(unittest.TestCase):
    """Every draft's PID must be one of the collection's volumes."""

    def test_draft_pids_belong_to_the_collection(self):
        checked = 0
        for coll in all_collections():
            note = (load_json(coll).get("source", {})
                    .get("digital", {}).get("note") or "")
            allowed = set(re.findall(r"\b(86\d{4})\b", note))
            if not allowed:
                continue
            for path in sorted(glob.glob(os.path.join(
                    os.path.dirname(coll), "drafts", "*.json"))):
                page = load_json(path).get("source", {}).get("page", "")
                pids = set(re.findall(r"PID:(86\d{4})", page))
                self.assertTrue(pids <= allowed, (path, pids, allowed))
                checked += 1
        self.assertGreater(checked, 250)


class TestDraftRids(unittest.TestCase):
    """A draft RID must lie inside the frame count of its volume."""

    PAIRS = re.compile(
        r"(?:PID:)?(\d{6})[（(](?:[上下]|本編|詰手)・(\d+)コマ")

    def test_rids_stay_inside_the_frame_count(self):
        checked = 0
        for coll in all_collections():
            note = (load_json(coll).get("source", {})
                    .get("digital", {}).get("note") or "")
            frames = {pid: int(n) for pid, n in self.PAIRS.findall(note)}
            if not frames:
                continue
            for path in sorted(glob.glob(os.path.join(
                    os.path.dirname(coll), "drafts", "*.json"))):
                page = load_json(path).get("source", {}).get("page", "")
                for pid, seg in re.findall(r"PID:(\d+)(.*?)(?=PID:|$)", page):
                    limit = frames.get(pid)
                    if limit is None:
                        continue
                    for rid in re.findall(r"R(\d{7})", seg):
                        self.assertLessEqual(int(rid), limit, (path, pid, rid))
                checked += 1
        self.assertGreater(checked, 200)


class TestDocFileRefs(unittest.TestCase):
    """Files named in the docs must exist in the repository."""

    PATTERN = re.compile(
        r"(?<![\w/])((?:tools|docs|tests|web)/[\w./-]*\w\."
        r"(?:py|md|jsonl|json|html|css|js))(?![\w])")

    def test_referenced_files_exist(self):
        refs = set()
        for path in sorted(glob.glob(os.path.join(ROOT, "docs", "*.md"))) + [
                os.path.join(ROOT, "README.md"),
                os.path.join(ROOT, "README.ja.md")]:
            with open(path, encoding="utf-8") as f:
                refs.update(self.PATTERN.findall(f.read()))
        missing = sorted(r for r in refs if not os.path.exists(
            os.path.join(ROOT, r)))
        self.assertEqual(missing, [])
        self.assertGreater(len(refs), 50)


class TestCollectionCoverage(unittest.TestCase):
    """Drafts and promoted problems must exactly cover 1..problem_count."""

    def test_drafts_and_problems_cover_every_number(self):
        for coll in all_collections():
            base = os.path.dirname(coll)

            def number(path):
                return int(re.search(r"(\d+)\.json$", path).group(1))

            drafts = {number(p) for p in glob.glob(
                os.path.join(base, "drafts", "*.json"))}
            problems = {number(p) for p in glob.glob(
                os.path.join(base, "problems", "*.json"))}
            count = load_json(coll)["problem_count"]
            self.assertEqual(drafts & problems, set(), base)
            self.assertEqual(drafts | problems, set(range(1, count + 1)), base)


class TestDraftPolicy(unittest.TestCase):
    """Staging drafts stay flagged and solution-free until promotion."""

    def test_drafts_are_unresolved_and_flagged(self):
        paths = sorted(glob.glob(os.path.join(
            ROOT, "collections", "*", "*", "drafts", "*.json")))
        self.assertGreater(len(paths), 300)
        for path in paths:
            data = load_json(path)
            coll = os.path.basename(os.path.dirname(os.path.dirname(path)))
            stem = os.path.splitext(os.path.basename(path))[0]
            self.assertEqual(data["id"], "%s-%s" % (coll, stem), path)
            self.assertIs(data["needs_manual_review"], True, path)
            self.assertIs(
                data["verification"]["needs_manual_review"], True, path)
            self.assertEqual(data["solution_usi"], [], path)
            self.assertIsNone(data["intended_solution_usi"], path)

    def test_defender_king_is_present(self):
        """Every transcribed board shows exactly one gote king.

        Only the 絹篩 placeholders (all squares unknown) are exempt. The books
        print the defender's 玉 as a dotless 王, so no sente king appears.
        """
        bad = []
        for path in sorted(glob.glob(os.path.join(
                ROOT, "collections", "*", "*", "drafts", "*.json"))):
            if {"kinza", "meijin", "shiroto"} & set(path.split(os.sep)):
                continue
            board = load_json(path)["sfen"].split(" ")[0]
            if board.count("k") != 1 or board.count("K"):
                bad.append((os.path.basename(path), board.count("k")))
        self.assertEqual(bad, [])


class TestCodeTextHygiene(unittest.TestCase):
    """Code and pages must be free of stray control characters."""

    def patterns(self):
        return (glob.glob(os.path.join(ROOT, "tools", "*.py"))
                + glob.glob(os.path.join(ROOT, "tests", "*.py"))
                + glob.glob(os.path.join(ROOT, "web", "**", "*.js"),
                            recursive=True)
                + glob.glob(os.path.join(ROOT, "web", "**", "*.css"),
                            recursive=True)
                + glob.glob(os.path.join(ROOT, "web", "**", "*.html"),
                            recursive=True)
                + glob.glob(os.path.join(ROOT, ".github", "workflows",
                                         "*.yml")))

    def test_no_stray_control_characters(self):
        bad = []
        for path in self.patterns():
            with open(path, encoding="utf-8") as f:
                text = f.read()
            for ch in text:
                if ord(ch) < 32 and ch not in "\n\r\t":
                    bad.append((os.path.relpath(path, ROOT), hex(ord(ch))))
                    break
        self.assertEqual(bad, [])

    def test_python_uses_spaces(self):
        bad = [os.path.relpath(p, ROOT) for p in
               glob.glob(os.path.join(ROOT, "tools", "*.py"))
               + glob.glob(os.path.join(ROOT, "tests", "*.py"))
               if "\t" in open(p, encoding="utf-8").read()]
        self.assertEqual(bad, [])


class TestHtmlBalance(unittest.TestCase):
    """Generated pages must have balanced tags."""

    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input",
            "link", "meta", "param", "source", "track", "wbr"}

    class Balance(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.stack = []
            self.errors = []

        def handle_starttag(self, tag, attrs):
            if tag not in TestHtmlBalance.VOID:
                self.stack.append(tag)

        def handle_endtag(self, tag):
            if tag in TestHtmlBalance.VOID:
                return
            if not self.stack:
                self.errors.append("extra </%s>" % tag)
            elif self.stack[-1] == tag:
                self.stack.pop()
            elif tag in self.stack:
                while self.stack and self.stack[-1] != tag:
                    self.errors.append("unclosed <%s>" % self.stack.pop())
                self.stack.pop()
            else:
                self.errors.append("stray </%s>" % tag)

    def test_pages_are_balanced(self):
        bad = []
        for path in sorted(glob.glob(os.path.join(
                ROOT, "web", "**", "*.html"), recursive=True)):
            parser = self.Balance()
            with open(path, encoding="utf-8") as f:
                parser.feed(f.read())
            if parser.errors or parser.stack:
                bad.append((os.path.basename(path),
                            parser.errors[:2], parser.stack[:2]))
        self.assertEqual(bad, [])


class TestShirotoPages(unittest.TestCase):
    """Every 素人詰将棋 draft page must follow the verified spread mapping."""

    DIGITS = "〇一二三四五六七八九"

    @classmethod
    def kanji(cls, n):
        if n == 100:
            return "百"
        if n < 10:
            return cls.DIGITS[n]
        tens, ones = divmod(n, 10)
        return ("" if tens == 1 else cls.DIGITS[tens]) + "十" + (
            cls.DIGITS[ones] if ones else "")

    @classmethod
    def page_of(cls, k):
        rid = 7 + (k - 1) // 2
        side = "右" if k % 2 == 1 else "左"
        return "NDL PID:963746 R%07d%s 第%s図（素人詰将棋・盤面図）" % (
            rid, side, cls.kanji(k))

    def test_pages_follow_the_mapping(self):
        base = os.path.join(ROOT, "collections", "taisho", "shiroto",
                            "drafts")
        for k in range(1, 101):
            path = os.path.join(base, "%03d.json" % k)
            self.assertEqual(load_json(path)["source"]["page"],
                             self.page_of(k), path)


class TestMeijinPages(unittest.TestCase):
    """Every meijin draft page must follow the verified spread mapping."""

    DIGITS = "〇一二三四五六七八九"

    @classmethod
    def kanji(cls, n):
        if n == 100:
            return "百"
        if n < 10:
            return cls.DIGITS[n]
        tens, ones = divmod(n, 10)
        return ("" if tens == 1 else cls.DIGITS[tens]) + "十" + (
            cls.DIGITS[ones] if ones else "")

    @classmethod
    def page_of(cls, k):
        if k == 1:
            rid, side = 5, "左"
        elif k % 2 == 0:
            rid, side = k // 2 + 5, "右"
        else:
            rid, side = (k + 9) // 2, "左"
        return "NDL PID:935873 R%07d%s %s番（名人詰将棋百番・盤面図）" % (
            rid, side, cls.kanji(k))

    def test_pages_follow_the_mapping(self):
        base = os.path.join(ROOT, "collections", "taisho", "meijin", "drafts")
        for k in range(1, 101):
            path = os.path.join(base, "%03d.json" % k)
            self.assertEqual(load_json(path)["source"]["page"],
                             self.page_of(k), path)


class TestZukouCollation(unittest.TestCase):
    """The 図巧 collation ledger must point at the right scan pages."""

    DIGITS = "〇一二三四五六七八九"

    @classmethod
    def kanji(cls, n):
        if n == 100:
            return "百"
        if n < 10:
            return cls.DIGITS[n]
        tens, ones = divmod(n, 10)
        return ("" if tens == 1 else cls.DIGITS[tens]) + "十" + (
            cls.DIGITS[ones] if ones else "")

    @classmethod
    def page_of(cls, k):
        if k == 1:
            rid, side = 5, "左"
        elif k % 2 == 0:
            rid, side = k // 2 + 5, "右"
        else:
            rid, side = (k + 9) // 2, "左"
        return "NDL PID:861211 R%07d%s %s番（図巧上巻・盤面図）" % (
            rid, side, cls.kanji(k))

    def test_ledger_pages_follow_the_mapping(self):
        path = os.path.join(ROOT, "docs", "zukou-collation.json")
        data = load_json(path)
        self.assertEqual(data["source_pid_boards"], "861211")
        numbers = [e["number"] for e in data["entries"]]
        self.assertEqual(len(numbers), len(set(numbers)))
        for entry in data["entries"]:
            self.assertIn(entry["status"],
                          ("mismatch", "king-match", "match", "partial",
                           "unread"))
            self.assertEqual(entry["page"], self.page_of(entry["number"]))


class TestZukouDeclaredLength(unittest.TestCase):
    """The reference-KIF declared move count must match solution_moves."""

    def test_declared_length_matches(self):
        bad = []
        for path in sorted(glob.glob(os.path.join(
                ROOT, "collections", "edo", "zukou", "problems", "*.json"))):
            record = load_json(path)
            notes = " ".join(record.get("notes") or [])
            m = re.search(r"申告手数: (\d+)手", notes)
            if not m:
                bad.append((os.path.basename(path), "no declared length"))
                continue
            if int(m.group(1)) != record.get("solution_moves"):
                bad.append((os.path.basename(path), int(m.group(1)),
                            record.get("solution_moves")))
        self.assertEqual(bad, [])


class TestLegacyNonConformance(unittest.TestCase):
    """The 2026-09 zukou/musou sets declare their reference-KIF origin.

    docs/data-policy.md lists them as non-conforming until they are retranscribed
    from the NDL scans; this test fails if the declaration is dropped silently.
    """

    def test_legacy_sets_declare_their_origin(self):
        for cid in ("zukou", "musou"):
            paths = glob.glob(os.path.join(
                ROOT, "collections", "edo", cid, "problems", "*.json"))
            self.assertEqual(len(paths), 100, cid)
            for path in paths:
                record = load_json(path)
                verification = record.get("verification") or {}
                self.assertIn("third-party",
                              verification.get("transcribed_from") or "",
                              path)
                self.assertIs(verification.get("needs_manual_review"), True,
                              path)


class TestFirstMovePromotion(unittest.TestCase):
    def test_promotion_matches_raw(self):
        """promoted is true for 成 moves and for already-promoted pieces."""
        bad = []
        for cid in ("kanju", "seimyo"):
            moves = load_json(os.path.join(
                ROOT, "docs", "%s-first-moves.json" % cid))["moves"]
            for move in moves:
                if move.get("head_unassigned"):
                    continue
                raw = move.get("raw") or ""
                wants = (("成" in raw and "不成" not in raw)
                         or any(name in raw for name in ("龍", "馬", "と")))
                if bool(move.get("promoted")) != wants:
                    bad.append((cid, move["number"], raw,
                                move.get("promoted")))
        self.assertEqual(bad, [])


class TestFirstMoveDestination(unittest.TestCase):
    """No first move may land on a known friendly piece."""

    @staticmethod
    def cell(sfen, file_no, rank):
        row = sfen.split(" ")[0].split("/")[rank - 1]
        col = 0
        want = 10 - file_no
        for ch in row:
            if ch.isdigit():
                col += int(ch)
            elif ch == "+":
                # promotion prefix belongs to the next piece; it is not a cell
                continue
            else:
                col += 1
                if col == want:
                    return ch
        return ""

    def test_no_own_piece_on_the_destination(self):
        bad = []
        for cid in ("kanju", "seimyo"):
            moves = load_json(os.path.join(
                ROOT, "docs", "%s-first-moves.json" % cid))["moves"]
            for move in moves:
                if move.get("head_unassigned"):
                    continue
                hits = glob.glob(os.path.join(
                    ROOT, "collections", "*", cid, "drafts",
                    "%03d.json" % move["number"]))
                self.assertEqual(len(hits), 1, (cid, move["number"]))
                sfen = load_json(hits[0])["sfen"]
                ch = self.cell(sfen, move["file"], move["rank"])
                raw = move.get("raw") or ""
                if ch.isupper() and ch != "K":
                    bad.append((cid, move["number"], raw, ch))
                if "打" in raw and ch not in ("", "?"):
                    bad.append((cid, move["number"], raw, ch, "drop"))
        self.assertEqual(bad, [])


class TestFirstMoveDrops(unittest.TestCase):
    """A drop first move needs the piece in the attacker's hand."""

    @staticmethod
    def hand_pieces(text):
        out = []
        i = 0
        while i < len(text):
            j = i
            while j < len(text) and text[j].isdigit():
                j += 1
            count = int(text[i:j]) if j > i else 1
            if j < len(text):
                out.extend([text[j]] * count)
                i = j + 1
            else:
                break
        return out

    def test_drops_have_the_piece_in_hand(self):
        checked = 0
        for cid, path in (("kanju", "docs/kanju-first-moves.json"),
                          ("seimyo", "docs/seimyo-first-moves.json")):
            for move in load_json(os.path.join(ROOT, path))["moves"]:
                if move.get("head_unassigned"):
                    continue
                if "打" not in (move.get("raw") or ""):
                    continue
                hits = glob.glob(os.path.join(
                    ROOT, "collections", "*", cid, "drafts",
                    "%03d.json" % move["number"]))
                self.assertEqual(len(hits), 1, (cid, move["number"]))
                hand = load_json(hits[0])["sfen"].split(" ")[2]
                self.assertIn(move["piece"], self.hand_pieces(hand),
                              (cid, move["number"], hand))
                checked += 1
        self.assertGreater(checked, 0)


class TestPageBuilders(unittest.TestCase):
    """The CI page-sync contract: every builder supports --check."""

    def test_builders_check_in_sync(self):
        import subprocess
        env = dict(os.environ, PYTHONIOENCODING="utf-8")
        for tool in ("build_web.py", "build_drafts_page.py",
                     "build_procedures_page.py", "build_review_page.py"):
            res = subprocess.run(
                [sys.executable, os.path.join("tools", tool), "--check"],
                cwd=ROOT, capture_output=True, text=True, env=env,
                errors="replace", timeout=180)
            self.assertEqual(res.returncode, 0,
                             (tool, res.stdout[-400:], res.stderr[-400:]))


class TestBoardGrid(unittest.TestCase):
    """Unit checks for board_grid's line fitting (no network)."""

    def setUp(self):
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import board_grid
        self.g = board_grid

    def test_snap_chain_skips_glyph_strokes(self):
        lines = [(100.0 + 50.0 * i, 0.8) for i in range(10)]
        lines += [(125.0, 0.9), (300.0, 0.95), (512.0, 0.7)]
        self.assertEqual(self.g.snap_chain(sorted(lines)),
                         [100.0 + 50.0 * i for i in range(10)])

    def test_snap_chain_needs_ten_lines(self):
        self.assertIsNone(self.g.snap_chain([]))
        self.assertIsNone(self.g.snap_chain([(10.0, 0.9), (20.0, 0.9)]))

    def test_fit_lines_falls_back_to_even_spacing(self):
        grid = self.g.fit_lines([], 100)
        self.assertEqual(len(grid), 10)
        self.assertAlmostEqual(grid[0], 0.0)
        self.assertAlmostEqual(grid[-1], 99.0)


class TestImageSources(unittest.TestCase):
    """No bundled image may lack a provenance entry."""

    def test_every_image_is_listed_in_sources(self):
        with open(os.path.join(ROOT, "web", "images", "SOURCES.md"),
                  encoding="utf-8") as f:
            sources = f.read()
        images = [os.path.basename(p) for p in glob.glob(
            os.path.join(ROOT, "web", "images", "*.jpg"))]
        self.assertGreater(len(images), 100)
        missing = sorted(name for name in images if name not in sources)
        self.assertEqual(missing, [])
        listed = set(re.findall(r"(\d{6}_R\d{7}(?:_[a-z0-9]+)?\.jpg)",
                                sources))
        stale = sorted(name for name in listed
                       if not os.path.exists(os.path.join(
                           ROOT, "web", "images", name)))
        self.assertEqual(stale, [])

    def test_images_are_well_formed_jpegs(self):
        bad = []
        for path in glob.glob(os.path.join(ROOT, "web", "images", "*.jpg")):
            with open(path, "rb") as f:
                data = f.read()
            if not (data.startswith(b"\xff\xd8")
                    and data.rstrip(b"\x00").endswith(b"\xff\xd9")):
                bad.append(os.path.basename(path))
        self.assertEqual(bad, [])


class TestFirstMoveStatus(unittest.TestCase):
    def rows(self, text, heading, stop):
        a = text.index(heading)
        b = text.index(stop, a)
        rows = [l for l in text[a:b].splitlines()
                if l.startswith("| ") and not l.startswith("| 番 ")]
        return [r for r in rows if not r.startswith("|---")]

    def test_king_columns_match_drafts(self):
        doc = os.path.join(ROOT, "docs", "first-move-status.md")
        with open(doc, encoding="utf-8") as f:
            text = f.read()
        specs = [
            ("## 将棋貫珠 詰手", "## 将棋精妙", "kanju", 50),
            ("## 将棋精妙 下巻", "## 集計", "seimyo", None),
        ]
        bad = []
        for heading, stop, cid, count in specs:
            rows = self.rows(text, heading, stop)
            if count is not None:
                self.assertEqual(len(rows), count)
            base = (("collections", "meiji", "kanju", "drafts")
                    if cid == "kanju"
                    else ("collections", "edo", "seimyo", "drafts"))
            for row in rows:
                cells = [c.strip() for c in row.strip("|").split("|")]
                try:
                    n = int(cells[0])
                    cell = cells[1]
                    file_part = int(cell[0])
                    rank_part = "abcdefghi".index(cell[1]) + 1
                except (ValueError, IndexError):
                    bad.append((cid, row[:20], "unparsable"))
                    continue
                path = os.path.join(ROOT, *base, "%03d.json" % n)
                with open(path, encoding="utf-8") as f:
                    rec = json.load(f)
                bd, _ = validate.parse_sfen(rec["sfen"].replace("?", "1"))
                ksq = validate.find_king(bd, "w")
                if ksq != (file_part, rank_part):
                    bad.append((cid, n, cell, ksq))
                if "?=" in cells[3]:
                    q = int(cells[3].split("?=")[1].rstrip("）").strip())
                    if q != rec["sfen"].count("?"):
                        bad.append((cid, n, "q", q,
                                    rec["sfen"].count("?")))
        self.assertEqual(bad, [], "status doc drift: %s" % bad[:5])

    def test_row_sets_match_json(self):
        doc = os.path.join(ROOT, "docs", "first-move-status.md")
        with open(doc, encoding="utf-8") as f:
            text = f.read()

        def load(name):
            with open(os.path.join(ROOT, "docs", name), encoding="utf-8") as f:
                return json.load(f)

        kanju = {m["number"] for m in load("kanju-first-moves.json")["moves"]}
        seimyo = {m["number"] for m in load("seimyo-first-moves.json")["moves"]}
        for heading, stop, expected in (
            ("## 将棋貫珠 詰手", "## 将棋精妙", kanju),
            ("## 将棋精妙 下巻", "## 集計", seimyo),
        ):
            a = text.index(heading)
            b = text.index(stop, a)
            rows = {}
            for line in text[a:b].splitlines():
                if not line.startswith("| ") or line.startswith("| 番 "):
                    continue
                cells = [c.strip() for c in line.strip("|").split("|")]
                if not cells or not cells[0].isdigit():
                    continue
                rows[int(cells[0])] = cells[2] if len(cells) > 2 else ""
            verified = {n for n, move in rows.items() if move not in ("—", "")}
            self.assertEqual(verified, expected,
                             "%s rows drift: %s" % (heading, sorted(
                                 verified ^ expected)[:5]))

    def test_totals_match_json(self):
        doc = os.path.join(ROOT, "docs", "first-move-status.md")
        with open(doc, encoding="utf-8") as f:
            text = f.read()

        def load(name):
            path = os.path.join(ROOT, "docs", name)
            with open(path, encoding="utf-8") as f:
                return json.load(f)

        import head_check
        kanju = sum(1 for m in load("kanju-first-moves.json")["moves"]
                    if head_check.check("kanju", m["number"], m)[0] in ("OK", "OK(drop)"))
        seimyo = sum(1 for m in load("seimyo-first-moves.json")["moves"]
                     if head_check.check("seimyo", m["number"], m)[0] in ("OK", "OK(drop)"))
        readings = len(load("kanju-procedure-readings.json")["readings"])
        self.assertIn("検証済み %d/50" % kanju, text)
        self.assertIn("検証済み %d/100" % seimyo, text)
        self.assertIn("貫珠 %d題" % readings, text)


class TestKanjuColumnHeads(unittest.TestCase):
    KANJI = "零一二三四五六七八九"

    def test_heads_are_consistent(self):
        path = os.path.join(ROOT, "docs", "kanju-column-heads.json")
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        fpath = os.path.join(ROOT, "docs", "kanju-first-moves.json")
        with open(fpath, encoding="utf-8") as f:
            firsts = json.load(f)["moves"]
        by_number = dict((m["number"], {"moves": [m]}) for m in firsts)
        rpath = os.path.join(ROOT, "docs", "kanju-procedure-readings.json")
        with open(rpath, encoding="utf-8") as f:
            for r in json.load(f)["readings"]:
                by_number.setdefault(r["number"], r)
        bad = []
        for h in data["heads"]:
            if h.get("kind") == "cartouche" or "raw" not in h:
                continue
            if "dest" not in h:
                continue

            raw = h["raw"]
            a, b = raw[0], raw[1]
            if a not in self.KANJI or b not in self.KANJI:
                bad.append((h["leaf"], raw, "digits"))
                continue
            ai = self.KANJI.index(a)
            bi = self.KANJI.index(b)
            if h.get("order") == "file-rank":
                want = "%d%s" % (ai, self.KANJI[bi])
            else:
                want = "%d%s" % (bi, self.KANJI[ai])
            if want != h["dest"]:
                bad.append((h["leaf"], raw, h["dest"], want))
            n = h.get("problem")
            if h.get("verified") and n is not None:
                r = by_number.get(n)
                if r is None:
                    bad.append((h["leaf"], raw, "no reading"))
                elif r["moves"][0]["raw"] != raw:
                    bad.append((h["leaf"], raw,
                                "reading raw %s" % r["moves"][0]["raw"]))
        self.assertEqual(bad, [], "column heads inconsistent: %s" % bad[:5])


class TestKanjuHeadLeaves(unittest.TestCase):
    # RID -> problem range, from the observed labels in
    # docs/kanju-transcription.md 5. A head assigned to a problem must sit
    # on a leaf that actually carries that problem (2026-11-20: two heads
    # recorded on R8 were assigned to 6 and 34 from the old leaf map).
    LEAVES = {
        3: (1, 1), 4: (2, 5), 5: (6, 9), 6: (10, 12), 7: (13, 16),
        8: (17, 19), 9: (20, 22), 10: (23, 24), 11: (25, 27),
        12: (28, 31), 13: (32, 36), 14: (37, 41), 15: (42, 44),
        16: (45, 47),
    }

    def test_assigned_heads_lie_on_the_problem_leaf(self):
        with open(os.path.join(ROOT, "docs", "kanju-column-heads.json"),
                  encoding="utf-8") as f:
            heads = json.load(f)["heads"]
        bad = []
        for h in heads:
            n = h.get("problem")
            if n is None:
                continue
            try:
                leaf = int(h["leaf"].lstrip("R"))
            except (KeyError, ValueError):
                bad.append((h.get("leaf"), n, "unparsable"))
                continue
            # an end-placed cartouche continues on the next leaf's right
            # edge (e.g. 5 on R4 -> head on R5), so allow leaf and leaf-1
            ranges = [self.LEAVES.get(leaf, (0, -1)),
                      self.LEAVES.get(leaf - 1, (0, -1))]
            if not any(lo <= n <= hi for lo, hi in ranges):
                bad.append((h["leaf"], h["x_pct"], n, ranges))
        self.assertEqual(bad, [], "heads on the wrong leaf: %s" % bad[:5])


class TestSeimyoHeadLeaves(unittest.TestCase):
    KANJI = "零一二三四五六七八九"

    def number(self, label):
        t = label.replace("番", "")
        if t == "百":
            return 100
        if "十" in t:
            tens, ones = t.split("十")
            return ((self.KANJI.index(tens) if tens else 1) * 10
                    + (self.KANJI.index(ones) if ones else 0))
        return self.KANJI.index(t)

    def test_cartouches_match_the_leaf_map(self):
        import first_move_gaps as g

        with open(os.path.join(ROOT, "docs", "seimyo-column-heads.json"),
                  encoding="utf-8") as f:
            heads = json.load(f)["heads"]
        ranges = {2 + i: (lo, hi)
                  for i, (lo, hi) in enumerate(g.SEIMYO_LEAVES)}
        bad = []
        for h in heads:
            if h.get("kind") != "cartouche":
                continue
            n = self.number(h["label"])
            leaf = int(h["leaf"].lstrip("R"))
            lo, hi = ranges.get(leaf, (0, -1))
            if not lo <= n <= hi:
                bad.append((h["leaf"], h["label"], (lo, hi)))
        self.assertEqual(bad, [], "cartouches on the wrong leaf: %s" % bad[:5])


class TestFirstMoveTargets(unittest.TestCase):
    def test_doc_matches_generator(self):
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import list_first_move_targets as g

        path = os.path.join(ROOT, "docs", "first-move-targets.md")
        with open(path, encoding="utf-8") as f:
            doc = f.read()
        self.assertEqual(doc, g.build(25),
                         "regenerate with tools/list_first_move_targets.py "
                         "--out docs/first-move-targets.md")


class TestCandidatesReport(unittest.TestCase):
    def test_docs_match_generator(self):
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import candidates_report as g

        for cid, name in (("kanju", "first-move-candidates-kanju.md"),
                          ("seimyo", "first-move-candidates.md")):
            path = os.path.join(ROOT, "docs", name)
            with open(path, encoding="utf-8") as f:
                doc = f.read()
            self.assertEqual(
                doc, g.render(cid),
                "regenerate with tools/candidates_report.py "
                "--collection %s --out docs/%s" % (cid, name))

    def test_claimed_heads_are_annotated(self):
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import candidates_report as g

        # Both collections are now fully first-move-verified, so build()
        # yields no unverified rows and only the "no rows" path is live.
        # Keep the annotation source covered: the added 80 must be seen as
        # an already-claimed first move.
        self.assertEqual(g.build("seimyo"), [])
        self.assertEqual(g.build("kanju"), [])
        claimed = g.verified_first_moves("seimyo")
        self.assertIn(80, claimed.get(("B", True, 7, 1, "一七角成"), set()))


class TestDocsCounts(unittest.TestCase):
    def test_procedures_section_41_counts(self):
        with open(os.path.join(ROOT, "docs", "kanju-first-moves.json"),
                  encoding="utf-8") as f:
            kanju = len(json.load(f)["moves"])
        with open(os.path.join(ROOT, "docs", "kanju-procedure-readings.json"),
                  encoding="utf-8") as f:
            readings = len(json.load(f)["readings"])
        with open(os.path.join(ROOT, "docs", "seimyo-first-moves.json"),
                  encoding="utf-8") as f:
            seimyo = len(json.load(f)["moves"])
        with open(os.path.join(ROOT, "docs", "procedures.md"),
                  encoding="utf-8") as f:
            text = f.read()
        self.assertIn("貫珠 **%d題**" % readings, text)
        self.assertIn("精妙 **%d/100**" % seimyo, text)

    def test_documented_test_count_matches(self):
        count = unittest.defaultTestLoader.loadTestsFromModule(
            sys.modules[__name__]).countTestCases()
        with open(os.path.join(ROOT, "docs", "validation.md"),
                  encoding="utf-8") as f:
            text = f.read()
        m = re.search(r"## Suite coverage \([^,]+, (\d+) tests\)", text)
        self.assertIsNotNone(m)
        self.assertEqual(int(m.group(1)), count)
        with open(os.path.join(ROOT, "docs", "progress.md"),
                  encoding="utf-8") as f:
            self.assertIn("テスト%d件" % count, f.read())


    def test_board_fit_ink_known_cells(self):
        """Only squares with a piece are anchors; '?' is never one."""
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import board_fit_ink as b
        cells = b.known_cells("9/2k1Sg3/?l1Pppn2 b - 1")
        self.assertIn((2, 1), cells)      # k at 7二
        self.assertIn((4, 1), cells)      # S at 5二
        self.assertIn((1, 2), cells)      # l at 8三
        self.assertNotIn((0, 2), cells)   # 9三 is '?'
        self.assertEqual(len(cells), 8)

    def test_checks_from_ignores_other_attackers(self):
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import guess_first_move as g

        # 玉 1二 is already attacked by the 飛 on 1九 (illegal draft).
        bd, errs = validate.parse_sfen("9/8k/9/9/9/9/9/9/8R w - 1")
        self.assertEqual(errs, [])
        ksq = validate.find_king(bd, "w")
        self.assertEqual(ksq, (1, 2))
        self.assertTrue(validate.is_attacked(bd, ksq, "b"))
        self.assertFalse(g.checks_from(bd, ksq, 5, 5, "P"))
        self.assertTrue(g.checks_from(bd, ksq, 1, 3, "P"))

class TestSeimyoColumnHeads(unittest.TestCase):
    KANJI = "\u96f6\u4e00\u4e8c\u4e09\u56db\u4e94\u516d\u4e03\u516b\u4e5d"

    def test_heads_are_consistent(self):
        path = os.path.join(ROOT, "docs", "seimyo-column-heads.json")
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        rpath = os.path.join(ROOT, "docs", "seimyo-first-moves.json")
        with open(rpath, encoding="utf-8") as f:
            moves = {m["number"]: m for m in json.load(f)["moves"]}
        bad = []
        for h in data["heads"]:
            if h.get("kind") == "cartouche" or "raw" not in h:
                continue
            if "dest" not in h:
                continue
            raw = h["raw"]
            a, b = raw[0], raw[1]
            if a not in self.KANJI or b not in self.KANJI:
                bad.append((h["leaf"], raw, "digits"))
                continue
            ai = self.KANJI.index(a)
            bi = self.KANJI.index(b)
            if h.get("order") == "file-rank":
                want = "%d%s" % (ai, self.KANJI[bi])
            else:
                want = "%d%s" % (bi, self.KANJI[ai])
            if want != h["dest"]:
                bad.append((h["leaf"], raw, h["dest"], want))
            n = h.get("problem")
            if h.get("verified") and n is not None:
                m = moves.get(n)
                if m is None:
                    bad.append((h["leaf"], raw, "no first-move"))
                elif m["raw"] != raw:
                    bad.append((h["leaf"], raw, "first-move %s" % m["raw"]))
        self.assertEqual(bad, [], "seimyo heads inconsistent: %s" % bad[:5])



class TestFirstMoveBoardQ(unittest.TestCase):
    def test_board_q_matches_draft(self):
        bad = []
        for cid, base in (("kanju", ("collections", "meiji", "kanju",
                                    "drafts")),
                          ("seimyo", ("collections", "edo", "seimyo",
                                      "drafts"))):
            path = os.path.join(ROOT, "docs", "%s-first-moves.json" % cid)
            with open(path, encoding="utf-8") as f:
                moves = json.load(f)["moves"]
            for m in moves:
                dpath = os.path.join(ROOT, *base, "%03d.json" % m["number"])
                with open(dpath, encoding="utf-8") as f:
                    sfen = json.load(f)["sfen"]
                q = sfen.count("?")
                if q != m.get("board_q"):
                    bad.append((cid, m["number"], m.get("board_q"), q))
                want = ("board-good" if q <= 12
                        else "board-partial" if q <= 19 else "board-sparse")
                if m.get("confidence") != want:
                    bad.append((cid, m["number"], m.get("confidence"), want))
        self.assertEqual(bad, [], "board_q out of date: %s" % bad[:5])



class TestFirstMoveDigits(unittest.TestCase):
    KANJI = "零一二三四五六七八九"

    def test_raw_digits_match_file_and_rank(self):
        """The printed pair must be the file and the rank in some order.

        The digit order varies per problem, so compare the multiset only.
        """
        bad = []
        for cid in ("kanju", "seimyo"):
            with open(os.path.join(ROOT, "docs",
                                   "%s-first-moves.json" % cid),
                      encoding="utf-8") as f:
                for m in json.load(f)["moves"]:
                    raw = m["raw"]
                    try:
                        a = self.KANJI.index(raw[0])
                        b = self.KANJI.index(raw[1])
                    except (ValueError, IndexError):
                        bad.append((cid, m["number"], raw, "digits"))
                        continue
                    if sorted((a, b)) != sorted((m["file"], m["rank"])):
                        bad.append((cid, m["number"], raw,
                                    (m["file"], m["rank"])))
        self.assertEqual(bad, [], "raw digits vs dest: %s" % bad[:5])


class TestFirstMovePieceNames(unittest.TestCase):
    KANJI = {
        "飛": ("R", False), "龍": ("R", True),
        "角": ("B", False), "馬": ("B", True),
        "銀": ("S", False), "金": ("G", False),
        "香": ("L", False), "桂": ("N", False),
        "歩": ("P", False), "と": ("P", True),
        "玉": ("K", False),
    }

    def expected(self, raw):
        if raw.endswith("打"):
            raw = raw[:-1]
        if raw.endswith("成"):
            if raw[-2] not in self.KANJI:
                return None
            return (self.KANJI[raw[-2]][0], True)
        return self.KANJI.get(raw[-1])

    def test_piece_names_match_codes(self):
        bad = []
        for cid in ("kanju", "seimyo"):
            with open(os.path.join(ROOT, "docs",
                                   "%s-first-moves.json" % cid),
                      encoding="utf-8") as f:
                for m in json.load(f)["moves"]:
                    want = self.expected(m["raw"])
                    if want != (m["piece"], bool(m["promoted"])):
                        bad.append((cid, m["number"], m["raw"], want))
            with open(os.path.join(ROOT, "docs",
                                   "%s-column-heads.json" % cid),
                      encoding="utf-8") as f:
                for h in json.load(f)["heads"]:
                    if "raw" not in h or "dest" not in h:
                        continue
                    want = self.expected(h["raw"])
                    if want != (h["piece"], bool(h.get("promoted"))):
                        bad.append((cid, h["leaf"], h["raw"], want))
        self.assertEqual(bad, [], "piece names disagree with codes: %s" % bad[:5])


class TestHeadAssignment(unittest.TestCase):
    def test_no_problem_assigned_twice(self):
        for cid in ("kanju", "seimyo"):
            with open(os.path.join(ROOT, "docs",
                                   "%s-column-heads.json" % cid),
                      encoding="utf-8") as f:
                heads = json.load(f)["heads"]
            seen = {}
            bad = []
            for h in heads:
                n = h.get("problem")
                if not h.get("verified") or n is None:
                    continue
                if n in seen:
                    bad.append((cid, n, seen[n], h["x_pct"]))
                seen[n] = h["x_pct"]
            self.assertEqual(bad, [],
                             "problem assigned to two heads: %s" % bad[:5])

    def test_assigned_problem_is_verified_and_unique_position(self):
        for cid in ("kanju", "seimyo"):
            with open(os.path.join(ROOT, "docs",
                                   "%s-column-heads.json" % cid),
                      encoding="utf-8") as f:
                heads = json.load(f)["heads"]
            with open(os.path.join(ROOT, "docs",
                                   "%s-first-moves.json" % cid),
                      encoding="utf-8") as f:
                done = {m["number"] for m in json.load(f)["moves"]}
            rpath = os.path.join(ROOT, "docs",
                                 "%s-procedure-readings.json" % cid)
            if os.path.exists(rpath):
                with open(rpath, encoding="utf-8") as f:
                    done |= {r["number"] for r in json.load(f)["readings"]}
            unverified = [(h["leaf"], h["x_pct"], h.get("raw"),
                           h["problem"]) for h in heads
                          if h.get("problem") is not None
                          and h["problem"] not in done]
            self.assertEqual(unverified, [],
                             "%s heads assigned to unverified problems: %s"
                             % (cid, unverified[:5]))
            seen = set()
            dup = []
            for h in heads:
                key = (h["leaf"], h["page"], h["x_pct"])
                if key in seen:
                    dup.append(key)
                seen.add(key)
            self.assertEqual(dup, [], "%s duplicate head positions: %s"
                             % (cid, dup[:5]))


class TestHeadPositions(unittest.TestCase):
    def test_same_reading_does_not_overlap_on_one_page(self):
        """Two heads with the same reading must not sit on the same column.

        An overlapping pair on one page means the same column was recorded
        twice (the R21 二八金 case): one of the two x measurements is a
        copy error.
        """
        bad = []
        for cid in ("kanju", "seimyo"):
            with open(os.path.join(ROOT, "docs",
                                   "%s-column-heads.json" % cid),
                      encoding="utf-8") as f:
                heads = [h for h in json.load(f)["heads"] if "raw" in h]
            groups = {}
            for h in heads:
                a, b = [float(v) for v in h["x_pct"].split("-")]
                key = (h["leaf"], h.get("page"), h["raw"])
                groups.setdefault(key, []).append((a, b, h.get("problem")))
            for key, spans in groups.items():
                spans.sort()
                for i in range(len(spans) - 1):
                    if spans[i + 1][0] < spans[i][1]:
                        bad.append((cid, key, spans[i], spans[i + 1]))
        self.assertEqual(bad, [], "overlapping duplicate heads: %s"
                         % bad[:5])

    def test_x_ranges_are_well_formed(self):
        import re

        bad = []
        for cid in ("kanju", "seimyo"):
            with open(os.path.join(ROOT, "docs",
                                   "%s-column-heads.json" % cid),
                      encoding="utf-8") as f:
                for h in json.load(f)["heads"]:
                    x = h.get("x_pct", "")
                    m = re.fullmatch(r"(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)", x)
                    if not m:
                        bad.append((cid, h.get("leaf"), x, "format"))
                        continue
                    a, b = float(m.group(1)), float(m.group(2))
                    if not 0 < a < b < 100:
                        bad.append((cid, h.get("leaf"), x, "range"))
                    if not re.fullmatch(r"R\d{7}", h.get("leaf", "")):
                        bad.append((cid, h.get("leaf"), "leaf"))
                    if h.get("page") not in ("right", "left"):
                        bad.append((cid, h.get("leaf"), "page"))
                    if h.get("kind") not in (None, "cartouche"):
                        bad.append((cid, h.get("leaf"), "kind"))
        self.assertEqual(bad, [], "malformed head fields: %s" % bad[:5])


class TestImageRefs(unittest.TestCase):
    def test_procedure_leaves_have_images(self):
        for cid, pid in (("seimyo", "861217"), ("kanju", "861192")):
            for name in ("%s-column-heads.json" % cid,
                         "%s-first-moves.json" % cid):
                path = os.path.join(ROOT, "docs", name)
                with open(path, encoding="utf-8") as f:
                    data = json.load(f)
                items = data.get("heads") or data.get("moves") or []
                missing = []
                for item in items:
                    leaf = item.get("leaf")
                    if not leaf:
                        continue
                    img = os.path.join(ROOT, "web", "images",
                                       "%s_%s.jpg" % (pid, leaf))
                    if not os.path.exists(img):
                        missing.append(leaf)
                self.assertEqual(sorted(set(missing)), [],
                                 "%s %s lacks images" % (cid, name))

    def test_every_source_rid_has_image(self):
        import re
        bad = []
        for path in glob.glob(os.path.join(ROOT, "collections", "*", "*",
                                           "drafts", "*.json")):
            with open(path, encoding="utf-8") as f:
                page = json.load(f).get("source", {}).get("page") or ""
            for pid, rid in re.findall(r"PID:(\d{6})\s*(R\d{7})", page):
                img = os.path.join(ROOT, "web", "images",
                                   "%s_%s.jpg" % (pid, rid))
                if not os.path.exists(img):
                    bad.append((os.path.basename(path), pid, rid))
        self.assertEqual(bad, [], "source images missing: %s" % bad[:5])



class TestDraftProvenance(unittest.TestCase):
    def test_drafts_carry_policy_note(self):
        marker = "NDL\u753b\u50cf\u76f4\u63a5\u8aad\u53d6\u306e\u307f\u3092\u6839\u62e0\u3068\u3059\u308bdraft"
        bad = []
        paths = glob.glob(os.path.join(ROOT, "collections", "*", "*",
                                       "drafts", "*.json"))
        self.assertGreater(len(paths), 300)
        for path in paths:
            with open(path, encoding="utf-8") as f:
                notes = json.load(f).get("notes") or []
            if not notes or marker not in notes[0]:
                bad.append(os.path.basename(path))
        self.assertEqual(bad, [], "drafts without policy note: %s" % bad[:5])



    def test_drafts_have_page_refs(self):
        bad = []
        for path in glob.glob(os.path.join(
                ROOT, "collections", "*", "*", "drafts", "*.json")):
            page = (load_json(path).get("source") or {}).get("page")
            if not page:
                bad.append(os.path.basename(path))
        self.assertEqual(bad, [])

    def test_all_drafts_flagged_for_review(self):
        bad = []
        for path in glob.glob(os.path.join(ROOT, "collections", "*", "*",
                                           "drafts", "*.json")):
            with open(path, encoding="utf-8") as f:
                if json.load(f).get("needs_manual_review") is not True:
                    bad.append(os.path.basename(path))
        self.assertEqual(bad, [], "drafts not flagged: %s" % bad[:5])

    def test_draft_kings_are_not_in_check_at_the_start(self):
        bad = []
        for path in glob.glob(os.path.join(
                ROOT, "collections", "*", "*", "drafts", "*.json")):
            rec = load_json(path)
            sfen = rec.get("sfen", "")
            if "?" in sfen:
                continue
            bd, errs = validate.parse_sfen(sfen)
            if errs:
                continue
            k = validate.find_king(bd, "w")
            if k is not None and validate.is_attacked(bd, k, "b"):
                bad.append((rec.get("collection_id"), rec.get("number")))
        self.assertEqual(bad, [], "gote king in check at the start: %s" % bad)

    def test_summary_q_totals_match(self):
        import re
        with open(os.path.join(ROOT, "docs", "progress.md"),
                  encoding="utf-8") as f:
            text = f.read()
        rows = {}
        for l in text.splitlines():
            if "staging drafts" not in l or not l.startswith("| "):
                continue
            cells = [c.strip() for c in l.strip("|").split("|")]
            m = re.match(r"([a-z]+)", cells[0])
            if not m:
                continue
            try:
                rows[m.group(1)] = int(cells[3].split("(")[0].replace(",", ""))
            except (IndexError, ValueError):
                pass
        bad = []
        for cid, want in rows.items():
            total = 0
            for path in glob.glob(os.path.join(ROOT, "collections", "*", cid,
                                               "drafts", "*.json")):
                with open(path, encoding="utf-8") as f:
                    total += json.load(f)["sfen"].count("?")
            if total != want:
                bad.append((cid, want, total))
        self.assertEqual(bad, [], "summary ? totals out of sync: %s" % bad)

    def test_readme_counts_match_json(self):
        import re
        import head_check
        seimyo = sum(1 for m in load_json(os.path.join(
            ROOT, "docs", "seimyo-first-moves.json"))["moves"]
            if head_check.check("seimyo", m["number"], m)[0] in ("OK", "OK(drop)"))
        kanju = sum(1 for m in load_json(os.path.join(
            ROOT, "docs", "kanju-first-moves.json"))["moves"]
            if head_check.check("kanju", m["number"], m)[0] in ("OK", "OK(drop)"))
        with open(os.path.join(ROOT, "docs",
                               "kanju-procedure-readings.json"),
                  encoding="utf-8") as f:
            readings = len(json.load(f)["readings"])
        with open(os.path.join(ROOT, "README.ja.md"),
                  encoding="utf-8") as f:
            ja = f.read()
        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as f:
            en = f.read()
        self.assertIn("**%d\u984c** \u3092\u539f\u5178\u5207\u51fa" % seimyo, ja)
        self.assertIn("**%d\u984c**\uff08%d\u984c\u306f\u76e4\u9762\u691c\u8a3c"
                      % (kanju + readings, kanju), ja)
        self.assertIn("**%d of 100**" % seimyo, en)
        self.assertIn("**%d of 50**" % kanju, en)

class TestWebRefs(unittest.TestCase):
    def test_local_links_resolve(self):
        import re
        bad = []
        for page in ("web/index.html", "web/drafts.html", "web/procedures.html"):
            path = os.path.join(ROOT, page)
            with open(path, encoding="utf-8") as f:
                text = f.read()
            base = os.path.dirname(path)
            for m in re.finditer(r'(?:href|src)="([^"#?]+)"', text):
                url = m.group(1)
                if url.startswith(("http://", "https://", "mailto:",
                                   "data:")) or "${" in url:
                    continue
                if url.startswith("/"):
                    continue
                target = os.path.normpath(os.path.join(base, url))
                if not os.path.exists(target):
                    bad.append((page, url))
        self.assertEqual(bad, [], "missing local links: %s" % bad[:5])


class TestDocsTextHygiene(unittest.TestCase):
    def test_no_stray_control_characters(self):
        """Docs are written from agents and shells, so stray BEL, TAB or BS are
        a real risk; one already slipped in through PowerShell escaping."""
        files = (glob.glob(os.path.join(ROOT, "docs", "*.json"))
                 + glob.glob(os.path.join(ROOT, "docs", "*.md"))
                 + [os.path.join(ROOT, "README.md"),
                    os.path.join(ROOT, "README.ja.md"),
                    os.path.join(ROOT, "CONTRIBUTING.md")])
        bad = []
        for p in files:
            with open(p, encoding="utf-8") as f:
                s = f.read()
            for ch in s:
                if ord(ch) < 32 and ch not in "\n\r":
                    bad.append((os.path.basename(p), hex(ord(ch))))
                    break
        self.assertEqual(bad, [], "control characters in docs: %s" % bad[:5])


class TestToolsCompile(unittest.TestCase):
    def test_tools_compile(self):
        import glob
        import py_compile
        bad = []
        for path in sorted(glob.glob(os.path.join(ROOT, "tools", "*.py"))):
            try:
                py_compile.compile(path, doraise=True)
            except py_compile.PyCompileError as exc:
                bad.append((os.path.basename(path), str(exc)))
        self.assertEqual(bad, [], "tools with syntax errors: %s" % bad[:3])

    def test_tools_import_cleanly(self):
        import subprocess
        names = [os.path.splitext(os.path.basename(p))[0]
                 for p in sorted(glob.glob(os.path.join(ROOT, "tools", "*.py")))]
        code = ("import sys; sys.path.insert(0, 'tools'); import "
                + ", ".join(names))
        res = subprocess.run([sys.executable, "-c", code], cwd=ROOT,
                             capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stderr[-800:])

    def test_every_tool_handles_help(self):
        import subprocess
        env = dict(os.environ, PYTHONIOENCODING="utf-8")
        bad = []
        for path in sorted(glob.glob(os.path.join(ROOT, "tools", "*.py"))):
            res = subprocess.run([sys.executable, path, "--help"], cwd=ROOT,
                                 capture_output=True, text=True, env=env,
                                 errors="replace", timeout=60)
            if res.returncode != 0:
                bad.append((os.path.basename(path), res.returncode))
        self.assertEqual(bad, [])


class TestFileEncoding(unittest.TestCase):
    def test_no_utf8_bom(self):
        bad = []
        for base in ("collections", "docs", "tools", "tests", "web"):
            for pattern in ("*.json", "*.md", "*.py", "*.html", "*.css", "*.js"):
                for path in glob.glob(os.path.join(
                        ROOT, base, "**", pattern), recursive=True):
                    with open(path, "rb") as f:
                        if f.read(3) == b"\xef\xbb\xbf":
                            bad.append(os.path.relpath(path, ROOT))
        for name in ("README.md", "README.ja.md"):
            with open(os.path.join(ROOT, name), "rb") as f:
                if f.read(3) == b"\xef\xbb\xbf":
                    bad.append(name)
        self.assertEqual(bad, [])


class TestCollectionCounts(unittest.TestCase):
    def test_counts_match_problem_count(self):
        import glob
        for col in sorted(glob.glob(os.path.join(
                ROOT, "collections", "*", "*", "collection.json"))):
            with open(col, encoding="utf-8") as f:
                rec = json.load(f)
            base = os.path.dirname(col)
            n = 0
            for sub in ("drafts", "problems"):
                d = os.path.join(base, sub)
                if os.path.isdir(d):
                    n += len(glob.glob(os.path.join(d, "*.json")))
            self.assertEqual(
                n, rec.get("problem_count"),
                "%s: %d files vs problem_count %s"
                % (col, n, rec.get("problem_count")))


class TestKanjuFirstMoves(unittest.TestCase):
    def test_first_moves_check_the_king(self):
        path = os.path.join(ROOT, "docs", "kanju-first-moves.json")
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        self.assertTrue(data["moves"])
        bad = []
        for m in data["moves"]:
            if m.get("head_unassigned"):
                continue
            draft = os.path.join(ROOT, "collections", "meiji", "kanju",
                                 "drafts", "%03d.json" % m["number"])
            with open(draft, encoding="utf-8") as f:
                rec = json.load(f)
            bd, errs = validate.parse_sfen(rec["sfen"].replace("?", "1"))
            if bd is None:
                bad.append((m["number"], "sfen: %s" % errs))
                continue
            ksq = validate.find_king(bd, "w")
            if ksq is None:
                bad.append((m["number"], "no gote king"))
                continue
            if not first_move_checks(m, bd, ksq):
                bad.append((m["number"], "move does not check"))
        self.assertEqual(bad, [], "first-move checks failed: %s" % bad[:5])


class TestKanjuReadingsDisjoint(unittest.TestCase):
    def test_first_moves_and_readings_do_not_overlap(self):
        """A problem is either board-checked or read-only, not both.

        The published counts (50 = board-checked + read-only) rely on this.
        """
        with open(os.path.join(ROOT, "docs", "kanju-first-moves.json"),
                  encoding="utf-8") as f:
            moves = {m["number"] for m in json.load(f)["moves"]}
        with open(os.path.join(ROOT, "docs",
                               "kanju-procedure-readings.json"),
                  encoding="utf-8") as f:
            readings = {r["number"] for r in json.load(f)["readings"]}
        self.assertEqual(sorted(moves & readings), [],
                         "problems in both first-moves and readings")


class TestKanjuProcedureReadings(unittest.TestCase):
    def test_readings_are_notation_consistent(self):
        path = os.path.join(ROOT, "docs", "kanju-procedure-readings.json")
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        # the list empties out once every first move is board-checked
        self.assertIsInstance(data["readings"], list)
        kanji = "零一二三四五六七八九"
        bad = []
        for r in data["readings"]:
            draft = os.path.join(ROOT, "collections", "meiji", "kanju",
                                 "drafts", "%03d.json" % r["number"])
            with open(draft, encoding="utf-8") as f:
                rec = json.load(f)
            bd, errs = validate.parse_sfen(rec["sfen"].replace("?", "1"))
            if bd is None:
                bad.append((r["number"], "sfen: %s" % errs))
                continue
            ksq = validate.find_king(bd, "w")
            for i, m in enumerate(r["moves"]):
                want = "sente" if i % 2 == 0 else "gote"
                if m["side"] != want:
                    bad.append((r["number"], i, "side order"))
                rank, file = m["dest"]["rank"], m["dest"]["file"]
                if not (1 <= rank <= 9 and 1 <= file <= 9):
                    bad.append((r["number"], i, "dest range"))
                if m["raw"].startswith("同"):
                    if m["dest"] != r["moves"][i - 1]["dest"]:
                        bad.append((r["number"], i, "同 dest mismatch"))
                elif not m["raw"].startswith(
                        (kanji[file] + kanji[rank])
                        if m.get("order") == "file-rank"
                        else (kanji[rank] + kanji[file])):
                    bad.append((r["number"], i, "raw/dest mismatch"))
                if m.get("attacks_gote_king"):
                    if ksq is None:
                        bad.append((r["number"], i, "no gote king"))
                        continue
                    probe = bd.clone()
                    probe.sq.pop(ksq, None)
                    probe.sq[(file, rank)] = ["b", m["piece"],
                                               bool(m.get("promoted"))]
                    if ksq not in validate.pseudo_targets(
                            probe, (file, rank)):
                        bad.append((r["number"], i, "claimed check fails"))
                if m["side"] == "gote" and m["piece"] == "K":
                    if ksq is None:
                        bad.append((r["number"], i, "no gote king"))
                        continue
                    bd.sq.pop(ksq, None)
                    bd.sq[(file, rank)] = ["w", "K", False]
                    ksq = (file, rank)
                elif m["side"] == "sente":
                    bd.sq.pop((file, rank), None)
                    bd.sq[(file, rank)] = ["b", m["piece"], False]
        self.assertEqual(bad, [], "procedure readings failed: %s" % bad[:5])


class TestGuessFirstMove(unittest.TestCase):
    def test_candidates_match_known_readings(self):
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import guess_first_move as g

        bd, _ = validate.parse_sfen(
            g.load("kanju", 13)["sfen"].replace("?", "1"))
        cand = g.candidates(bd, validate.find_king(bd, "w"))
        self.assertIn((8, 1), cand["S"], "kanju 13: 8一 must check with 銀")

        bd, _ = validate.parse_sfen(
            g.load("kanju", 14)["sfen"].replace("?", "1"))
        cand = g.candidates(bd, validate.find_king(bd, "w"))
        self.assertEqual(cand.get("N"), [(2, 3)],
                         "kanju 14: only 2三 桂 checks")

    def test_probe_pair_resolves_order(self):
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import guess_first_move as g
        import io as _io
        import contextlib

        bd, _ = validate.parse_sfen(
            g.load("kanju", 18)["sfen"].replace("?", "1"))
        ksq = validate.find_king(bd, "w")
        buf = _io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = g.probe_pair(bd, ksq, "三一", "S", True)
        out = buf.getvalue()
        self.assertEqual(rc, 0)
        self.assertIn("1c 王手にならない", out)
        self.assertIn("3a 王手", out)

    def test_discovered_movers_finds_the_blocker(self):
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import guess_first_move as g

        # seimyo 59: the 飛 on 5五 blocks the 角's diagonal to the 6六 king
        bd, _ = validate.parse_sfen(
            g.load("seimyo", 59)["sfen"].replace("?", "1"))
        ksq = validate.find_king(bd, "w")
        self.assertIn((5, 5), g.discovered_movers(bd, ksq))


class TestFirstMoveGaps(unittest.TestCase):
    def test_unassigned_head_yields_both_orders(self):
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import first_move_gaps as g

        # no order recorded: both 段→筋 and 筋→段 readings
        self.assertEqual(g.dest_of({"raw": "三五飛", "piece": "R"}),
                         [(5, 3), (3, 5)])
        self.assertEqual(
            g.dest_of({"raw": "三五飛", "piece": "R", "order": "rank-file"}),
            [(5, 3)])
        self.assertEqual(
            g.dest_of({"raw": "三五飛", "piece": "R", "dest": "3五"}),
            [(3, 5)])
        self.assertEqual(g.dest_of({"raw": "五", "piece": "R"}), [])



class TestHeadCheck(unittest.TestCase):
    """Regression tests for tools/head_check.py (mover, path, discovered check)."""

    def move(self, cid, n):
        d = load_json(os.path.join(ROOT, "docs",
                                   "%s-first-moves.json" % cid))
        for m in d["moves"]:
            if m["number"] == n:
                return m
        raise AssertionError("no move %d in %s" % (n, cid))

    def test_discovered_check_is_detected(self):
        import head_check
        # 精妙 五十九: the 5五 rook blocks the 3三 bishop; moving it opens check
        st, det = head_check.check("seimyo", 59, self.move("seimyo", 59))
        self.assertEqual(st, "OK", det)
        self.assertIn("discovered", det)
        st, det = head_check.check("seimyo", 80, self.move("seimyo", 80))
        self.assertEqual(st, "OK", det)
        self.assertIn("discovered", det)

    def test_promoting_move_finds_the_unpromoted_mover(self):
        import head_check
        # 貫珠 三十四: 五一金 is a gold *drop*; 四十四 promotes/uses a rook.
        st, det = head_check.check("kanju", 34, self.move("kanju", 34))
        self.assertEqual(st, "OK(drop)", det)
        st, det = head_check.check("kanju", 44, self.move("kanju", 44))
        self.assertEqual(st, "OK(drop)", det)

    def test_kanju_has_no_unexplained_block(self):
        import head_check
        d = load_json(os.path.join(ROOT, "docs", "kanju-first-moves.json"))
        bad = []
        for m in d["moves"]:
            st, det = head_check.check("kanju", m["number"], m)
            if st in ("NO MOVER", "NO CHECK", "OWN PIECE", "PRE-CHECK"):
                bad.append((m["number"], st))
        self.assertEqual(bad, [])

    def test_known_no_mover_set(self):
        """No head is left in the NO MOVER state: all are marked unassigned."""
        import head_check
        d = load_json(os.path.join(ROOT, "docs", "seimyo-first-moves.json"))
        found = []
        for m in d["moves"]:
            st, det = head_check.check("seimyo", m["number"], m)
            if st == "NO MOVER":
                found.append(m["number"])
        self.assertEqual(sorted(found), [])


class TestCheckMoves(unittest.TestCase):
    """tools/check_moves.py enumerates legal checking moves.

    Regression guards for two bugs that produced wrong audits: promoted
    movers were demoted when the piece was moved, and drops ignored nifu.
    """

    @staticmethod
    def moves(sfen):
        import check_moves
        bd, errs = validate.parse_sfen(sfen.replace("?", "1"))
        assert not errs, errs
        return [check_moves.fmt(c) for c in check_moves.checks(bd)]

    def test_promoted_mover_stays_promoted(self):
        # seimyo 72: the tokin on 6三 gives check from 7二.  A demoted pawn
        # there does not, so this also guards the promotion handling.
        got = self.moves("lkp1r4/s3s4/1p1+P5/P1P?5/B8/2?6/9/3L5/9 b 3P 1")
        self.assertIn("+P72<-63", got)

    def test_drops_respect_nifu_and_dead_squares(self):
        # seimyo 18: file 8 already carries a sente pawn on 8九, so P*8f is
        # nifu; the position must expose no legal check at all.
        got = self.moves("4n4/5s?2/np?4?1/6p2/1kB2P3/P8/1?1P1sP2/3S5/1P7 b P 1")
        self.assertEqual(got, [])


class TestAdoptBoard(unittest.TestCase):
    """tools/adopt_board.py must refuse bad SFENs and stay section-scoped."""

    def test_rejects_malformed_sfen(self):
        import adopt_board
        # kanju 3's stored candidate: rank 4 had 10 files, rank 7 had 8
        bad = "7R1/Pk5?1/2sl?4/1N1P2pppP/1ppp1N2N/2s?1P3/2G1p?2/3L1L3/6+P2 b R 1"
        with self.assertRaises(ValueError):
            adopt_board.check_sfen(bad)

    def test_rejects_dead_piece_sfen(self):
        import adopt_board
        # a sente pawn on the last rank could never move again
        with self.assertRaises(ValueError):
            adopt_board.check_sfen("P8/9/9/9/9/9/9/9/8k b - 1")

    def test_rejects_over_material_sfen(self):
        import adopt_board
        # five golds on the board plus one in hand: a set has four
        with self.assertRaises(ValueError):
            adopt_board.check_sfen("4G4/9/4G4/9/4G4/9/4G4/9/4G4 b G 1")

    def _adopt_fixture(self, tmp, sfen):
        d = os.path.join(tmp, "collections", "edo", "seimyo", "drafts")
        os.makedirs(d)
        os.makedirs(os.path.join(tmp, "docs"))
        with open(os.path.join(d, "001.json"), "w", encoding="utf-8") as f:
            json.dump({"sfen": sfen, "notes": [], "verification": {}}, f)
        with open(os.path.join(tmp, "docs", "seimyo-first-moves.json"), "w",
                  encoding="utf-8") as f:
            json.dump({"moves": [{"number": 1, "raw": "一五歩", "file": 5,
                                   "rank": 1, "piece": "P"}]}, f)

    def test_apply_refuses_changing_a_known_square(self):
        """An undeclared overwrite of an already-read square is refused."""
        import adopt_board
        saved = adopt_board.ROOT
        with tempfile.TemporaryDirectory() as tmp:
            adopt_board.ROOT = tmp
            self._adopt_fixture(tmp, "9/9/9/9/P8/9/9/9/8k b - 1")
            try:
                with self.assertRaises(ValueError):
                    adopt_board.apply("seimyo", 1,
                                      "9/9/9/9/L8/9/9/9/8k b - 1",
                                      "test", dry_run=True)
            finally:
                adopt_board.ROOT = saved

    def test_apply_allows_a_declared_correction(self):
        """A correction is allowed when the square is named in rewrite."""
        import adopt_board
        saved = adopt_board.ROOT
        with tempfile.TemporaryDirectory() as tmp:
            adopt_board.ROOT = tmp
            self._adopt_fixture(tmp, "9/9/9/9/P8/9/9/9/8k b - 1")
            try:
                out = adopt_board.apply("seimyo", 1,
                                        "9/9/9/9/L8/9/9/9/8k b - 1",
                                        "test", dry_run=True,
                                        rewrite=[(9, 5)])
                self.assertEqual(out["q"], 0)
            finally:
                adopt_board.ROOT = saved

    def test_rejects_missing_king(self):
        import adopt_board
        with self.assertRaises(ValueError):
            adopt_board.check_sfen("9/9/9/9/9/9/9/9/9 b - 1")

    def test_status_rows_are_section_scoped(self):
        import adopt_board
        with open(os.path.join(ROOT, "docs", "first-move-status.md"),
                  encoding="utf-8") as f:
            text = f.read()
        # rows 1..50 exist in both tables; editing kanju must leave seimyo alone
        out, _ = adopt_board.replace_in_section(
            text, *adopt_board.STATUS_SECTIONS["kanju"],
            pattern=r"^\| 30 \| .*\|$", replacement="| 30 | 1a | X | board-good（?=0） |")
        self.assertIn("| 30 | 1a | X | board-good（?=0） |", out)
        seimyo_part = out[out.index("## 将棋精妙 下巻"):]
        self.assertNotIn("| 30 | 1a | X |", seimyo_part)
        self.assertEqual(out.count("| 30 | 1a | X |"), 1)


    def test_totals_patterns_each_match_once(self):
        """sync_totals raises unless every public total is found exactly once."""
        import adopt_board
        t = adopt_board.sync_totals(dry_run=True)
        self.assertEqual(set(t), {"seimyo", "kanju"})
        for cid in t:
            self.assertEqual(len(t[cid]), 3)


class TestReadmeTotals(unittest.TestCase):
    """The README's ? totals are easy to leave stale; tie them to the data."""

    def test_readme_unknown_counts_match_data(self):
        import re
        import status_report
        for path, cid in (("README.md", None), ("README.ja.md", None)):
            text = io.open(os.path.join(ROOT, path), encoding="utf-8").read() \
                if False else open(os.path.join(ROOT, path), encoding="utf-8").read()
            for cid2, boards in (("seimyo", 100), ("kanju", 50)):
                st = status_report.collection(cid2)
                if path == "README.md":
                    pat = r"(\d+) `\?` squares remain \((\d+) of %d boards have no `\?`\)" % boards
                else:
                    pat = r"`\?` 残は合計(\d+)升（%d題中(\d+)題は `\?` なし）" % boards
                m = re.search(pat, text)
                self.assertIsNotNone(m, (path, cid2))
                self.assertEqual(int(m.group(1)), st["unknown"], (path, cid2))
                self.assertEqual(int(m.group(2)), st["complete"], (path, cid2))


class TestOpenIssues(unittest.TestCase):
    """docs/open-issues.json is the hand-off list; it must stay well formed."""

    def test_ids_are_unique(self):
        d = load_json(os.path.join(ROOT, "docs", "open-issues.json"))
        ids = [x["id"] for x in d["items"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_candidate_sfens_parse(self):
        d = load_json(os.path.join(ROOT, "docs", "open-issues.json"))
        bad = []
        for it in d["items"]:
            sfen = it.get("candidate_sfen") or ""
            if not sfen:
                continue
            bd, errs = validate.parse_sfen(sfen.replace("?", "1"))
            if errs or bd is None or not validate.find_king(bd, "w"):
                bad.append((it["id"], errs))
        self.assertEqual(bad, [])

    def test_every_item_names_a_problem(self):
        d = load_json(os.path.join(ROOT, "docs", "open-issues.json"))
        bad = [x["id"] for x in d["items"]
               if x.get("collection") not in ("seimyo", "kanju", "gyokuzu")
               or not isinstance(x.get("problem"), int)]
        self.assertEqual(bad, [])

    def test_board_q_matches_the_current_draft(self):
        d = load_json(os.path.join(ROOT, "docs", "open-issues.json"))
        bad = []
        for it in d["items"]:
            if it.get("board_q") is None:
                continue
            hits = glob.glob(os.path.join(
                ROOT, "collections", "*", it["collection"], "drafts",
                "%03d.json" % it["problem"]))
            if not hits:
                bad.append((it["id"], "no draft"))
                continue
            cur = load_json(hits[0])["sfen"].count("?")
            if cur != it["board_q"]:
                bad.append((it["id"], it["board_q"], cur))
        self.assertEqual(bad, [])


class TestReplayLine(unittest.TestCase):
    """tools/replay_line.py: transcribed lines must replay to a mate."""

    def test_seimyo_67_three_moves(self):
        import replay_line as r
        import check_moves as cm
        ok, rows = r.replay(cm.load_sfen("seimyo", 67, False),
                            "三五金 同玉 三六金打".split())
        self.assertTrue(ok)
        self.assertTrue(rows[-1][3])

    def test_kanju_6_five_moves(self):
        import replay_line as r
        import check_moves as cm
        ok, rows = r.replay(cm.load_sfen("kanju", 6, False),
                            "一六銀 六三王 二六角成 四五王 六五香打".split())
        self.assertTrue(ok)

    def test_explain_lists_the_only_reply(self):
        """After 1.三五金 gote has exactly one legal move: 玉35 (4e3e)."""
        import replay_line as r
        import check_moves as cm
        bd, _ = validate.parse_sfen(cm.load_sfen("seimyo", 67, False))
        self.assertIsNone(validate.apply_usi(bd, "2f3e"))
        bd.side = "w"
        moves = r.legal_moves(bd, "w")
        self.assertEqual(len(moves), 1)
        self.assertEqual(moves[0], ("4e3e", "玉35"))

    def test_piece_first_notation_is_accepted(self):
        """mate_lines prints 金35/金打36; replay must read that too."""
        import replay_line as r
        import check_moves as cm
        ok, rows = r.replay(cm.load_sfen("seimyo", 67, False),
                            "金35 玉35 金打36".split())
        self.assertTrue(ok)

    def test_wrong_second_move_is_rejected(self):
        """Codex read 同飛 for seimyo 67; no gote rook can reach 3五."""
        import replay_line as r
        import check_moves as cm
        ok, rows = r.replay(cm.load_sfen("seimyo", 67, False),
                            "三五金 同飛 三六金打".split())
        self.assertFalse(ok)
        self.assertIsNone(rows[1][2])


class TestDropLegality(unittest.TestCase):
    """A drop must not land on an occupied square, a dead rank, or a nifu file."""

    def test_occupied_square_is_skipped_for_the_other_digit_order(self):
        """金打21 on seimyo 9: (1,2) holds a gote pawn, so (2,1) must be chosen."""
        import replay_line as r
        import check_moves as cm
        ok, rows = r.replay(cm.load_sfen("seimyo", 9, False), ["金打21"])
        self.assertTrue(ok)
        self.assertEqual(rows[0][2], (2, 1))
        self.assertTrue(rows[0][3])

    def test_pawn_drop_on_the_last_rank_is_refused(self):
        import replay_line as r
        import check_moves as cm
        ok, rows = r.replay(cm.load_sfen("seimyo", 76, False), ["歩打71"])
        self.assertFalse(ok)
        self.assertIsNone(rows[0][2])


class TestProcedureReplay(unittest.TestCase):
    """A single-problem procedure record must replay to mate on its board."""

    KANJI = "零一二三四五六七八九"

    def token(self, m):
        import replay_line as rl
        name = m["piece"]
        for kanji, code in rl.KIND.items():
            if code == m["piece"]:
                name = kanji
                break
        mark = {"d": "打", "+": "成", "-": ""}.get(m.get("marker"), "")
        if m["dest"] == "same":
            return "同" + name + mark
        f, r = int(m["dest"][0]), int(m["dest"][1])
        return "%s%s%s%s" % (self.KANJI[f], self.KANJI[r], name, mark)

    def test_single_problem_records_replay(self):
        import check_moves as cm
        import replay_line as rl
        checked = 0
        for path in glob.glob(os.path.join(ROOT, "collections", "*", "*",
                                           "procedures", "*.json")):
            rec = load_json(path)
            covers = rec.get("covers_problems") or []
            cols = {m["col"] for m in rec["moves"]}
            if len(cols) != 1 or len(covers) != 1:
                continue  # leaf-level records span several problems
            n = covers[0]
            toks = [self.token(m) for m in rec["moves"]]
            ok, rows = rl.replay(cm.load_sfen(rec["collection_id"], n, False), toks)
            self.assertTrue(ok, "%s #%d does not replay to mate: %s" % (path, n, rows[-3:]))
            checked += 1
        self.assertGreaterEqual(checked, 2)


class TestProcedureFirstMoveFits(unittest.TestCase):
    """A procedure's first move must check a problem it claims to cover."""

    # known-unverified record: see docs/open-issues.json seimyo-proc-002
    EXCEPTIONS = {("seimyo", "002.json")}

    def test_first_move_checks_a_covered_problem(self):
        import check_moves as cm
        bad = []
        for path in glob.glob(os.path.join(ROOT, "collections", "*", "*",
                                           "procedures", "*.json")):
            rec = load_json(path)
            cid = rec["collection_id"]
            if (cid, os.path.basename(path)) in self.EXCEPTIONS:
                continue
            covers = rec.get("covers_problems") or []
            firsts = [m for m in rec["moves"] if m.get("n") == 1]
            if not covers or not firsts:
                continue
            ok = False
            for m in firsts:
                dest = (int(m["dest"][0]), int(m["dest"][1]))
                for n in covers:
                    bd, errs = validate.parse_sfen(
                        cm.load_sfen(cid, n, False).replace("?", "1"))
                    if errs:
                        continue
                    for c in cm.checks(bd):
                        if (c[0].rstrip("*") == m["piece"] and c[2] == dest
                                and bool(c[3]) == (m.get("marker") == "+")):
                            ok = True
                            break
                    if ok:
                        break
                if ok:
                    break
            if not ok:
                bad.append((cid, os.path.basename(path), covers))
        self.assertEqual(bad, [])


class TestMoveEngine(unittest.TestCase):
    """replay_line's move generator must follow the shogi rules."""

    def test_pawn_drop_mate_is_excluded(self):
        """Seimyo 24: P*1b would mate, but 打ち歩詰め is illegal."""
        import replay_line as rl
        import check_moves as cm
        bd, _ = validate.parse_sfen(cm.load_sfen("seimyo", 24, False).replace("?", "1"))
        usis = [u for u, _ in rl.legal_moves(bd, "b")]
        self.assertNotIn("P*1b", usis)

    def test_legal_gold_drop_mate_is_included(self):
        """Seimyo 9: G*2a is a legal mate in 1 (defended by the knight)."""
        import replay_line as rl
        import check_moves as cm
        bd, _ = validate.parse_sfen(cm.load_sfen("seimyo", 9, False).replace("?", "1"))
        usis = [u for u, _ in rl.legal_moves(bd, "b")]
        self.assertIn("G*2a", usis)

    def test_defender_promotions_are_generated(self):
        import replay_line as rl
        bd, errs = validate.parse_sfen("9/9/9/9/9/9/5p3/9/4k4 w - 1")
        self.assertEqual(errs, [])
        notes = [n for _, n in rl.defender_moves(bd)]
        self.assertIn("歩48", notes)   # keep it a pawn
        self.assertIn("と48", notes)   # or promote

    def test_nifu_drop_is_excluded(self):
        import replay_line as rl
        # gote has a pawn on 5i and another in hand: dropping on file 5 is nifu
        bd, errs = validate.parse_sfen("9/9/9/9/9/9/9/9/4kp3 w P 1")
        self.assertEqual(errs, [])
        usis = [u for u, _ in rl.defender_moves(bd)]
        self.assertNotIn("P*5a", usis)


class TestMateLines(unittest.TestCase):
    """tools/mate_lines.py is an AND/OR prover, not a line sampler."""

    def test_seimyo_67_forcing_line(self):
        import mate_lines as ml
        import check_moves as cm
        bd, _ = validate.parse_sfen(cm.load_sfen("seimyo", 67, False))
        good, memo, _ab = ml.first_moves(bd, 5)
        self.assertEqual(len(good), 1)
        line = [(good[0][0], good[0][1])]
        ml.pv(ml.apply(bd, good[0][0], "b"), 4, memo, line)
        self.assertEqual([n for _, n in line], ["金35", "玉35", "金打36"])

    def test_seimyo_4_has_no_short_mate(self):
        """The sampler used to report a 3-ply mate here; the prover agrees
        with the solver that there is none within 5 plies."""
        import mate_lines as ml
        import check_moves as cm
        bd, _ = validate.parse_sfen(cm.load_sfen("seimyo", 4, False))
        good, _memo, _ab = ml.first_moves(bd, 5)
        self.assertEqual(good, [])

    def test_kanju_34_unique_first_move_within_5(self):
        import mate_lines as ml
        import check_moves as cm
        bd, _ = validate.parse_sfen(cm.load_sfen("kanju", 34, False))
        good, _memo, _ab = ml.first_moves(bd, 5)
        self.assertEqual(len(good), 1)
        self.assertEqual(good[0][1], "金打25")


class TestMaterialAudit(unittest.TestCase):
    """tools/material_audit.py: a position cannot use more than a full set."""

    def test_gold_excess_is_flagged(self):
        import material_audit as m
        # five golds on the board plus one in hand = six, but a set has four
        sfen = "4G4/9/4G4/9/4G4/9/4G4/9/4G4 b G 1"
        self.assertEqual(m.excess(sfen), {"G": 6})

    def test_caps_are_the_standard_forty_piece_set(self):
        """18+4+4+4+4+2+2+2 = 40: the caps are totals for BOTH players.

        A shogi set holds 18 pawns, 4 lances, 4 knights, 4 silvers, 4 golds,
        2 bishops, 2 rooks and 2 kings *in total*, so raising a cap to
        "4 per side" would be wrong and would hide a real over-material board.
        """
        import material_audit as m
        self.assertEqual(sum(m.MAX.values()), 40)

    def test_promoted_pieces_count_as_their_base_type(self):
        import material_audit as m
        # 18 pawns on the board (9 + 9) plus one in hand = 19
        sfen = "PPPPPPPPP/PPPPPPPPP/9/9/9/9/9/9/4k4 b P 1"
        self.assertEqual(m.excess(sfen), {"P": 19})

    def test_ordinary_position_passes(self):
        import material_audit as m
        self.assertEqual(m.excess("4k4/9/9/9/9/9/9/9/4K4 b - 1"), {})

    def test_real_drafts_are_reported(self):
        """The four known over-material drafts must stay visible."""
        import material_audit as m
        found = set()
        for cid in ("seimyo", "kanju"):
            for n, _q, _bad in m.audit(cid):
                found.add((cid, n))
        # 2026-11-25: kanju 30 is fixed - 5-4 is 全 (promoted silver), not a gold,
        # so the five-gold board is now materially legal.  The set is empty.
        self.assertEqual(found, set())
        # fixed 2026-11-25: 2-2 was a promoted lance, and row 3 was re-read
        self.assertNotIn(("kanju", 50), found)
        # fixed 2026-11-25: 6-9 is a gold, not a dead lance
        self.assertNotIn(("seimyo", 75), found)
        # fixed 2026-11-25: 4五 is a tokin and 2五 a promoted lance (nifu gone)
        self.assertNotIn(("kanju", 38), found)
        self.assertNotIn(("kanju", 22), found)  # fixed: 9三 is a lance, not a pawn
        # fixed by reading 全/杏/と/龍 correctly:
        self.assertNotIn(("kanju", 8), found)
        self.assertNotIn(("seimyo", 96), found)

    def test_rule_violation_set_is_pinned(self):
        """Any *new* rule violation (e.g. from a bad re-read) must fail CI."""
        import material_audit as m
        found = set()
        for cid in ("seimyo", "kanju"):
            for n, _q, _bad in m.audit(cid):
                found.add((cid, n))
        self.assertEqual(found, set())

    def test_nifu_is_detected(self):
        import material_audit as m
        # two sente pawns on file 7 (ranks 3 and 7)
        self.assertEqual(m.nifu("2P6/9/2P6/9/9/9/9/9/8k b - 1"), [(7, "b", 2)])
        self.assertEqual(m.nifu("4k4/9/9/9/9/9/9/9/4K4 b - 1"), [])

    def test_dead_piece_is_detected(self):
        import material_audit as m
        # gote lance on the last rank: dead
        self.assertEqual(m.dead_pieces("9/9/9/9/9/9/9/9/3l5 b - 1"), [(6, 9, "wL")])
        self.assertEqual(m.dead_pieces("3P5/9/9/9/9/9/9/9/8k b - 1"), [(6, 1, "bP")])
        self.assertEqual(m.dead_pieces("4k4/9/9/9/9/9/9/9/4K4 b - 1"), [])



class TestBoardCellInk(unittest.TestCase):
    """tools/board_cell_ink.py: the per-cell ink measurement decides placements.

    Three separate misreads came from judging a cell by eye in a wide crop, so
    the measurement itself has to be trustworthy: a drawn square must read as
    ink and blank paper must read as zero, and the SFEN grid it labels cells
    with must come out the right way round.
    """

    @classmethod
    def setUpClass(cls):
        try:
            import numpy  # noqa: F401
            from PIL import Image, ImageDraw  # noqa: F401
        except ImportError:
            raise unittest.SkipTest("numpy/Pillow not installed")
        import board_cell_ink
        cls.m = board_cell_ink

    def test_sfen_grid_reads_promoted_pieces_and_unknowns(self):
        g = self.m.sfen_grid("4k4/9/9/9/+P2?5/9/9/9/4K4 b - 1")
        self.assertEqual(g[0][4], "k")
        self.assertEqual(g[4][0], "+P")       # file 9 of the fifth rank
        self.assertEqual(g[4][3], "?")
        self.assertEqual(g[8][4], "K")
        self.assertEqual(len(g), 9)
        self.assertTrue(all(len(row) == 9 for row in g))

    def test_sfen_grid_rejects_a_short_rank(self):
        with self.assertRaises(ValueError):
            self.m.sfen_grid("4k3/9/9/9/9/9/9/9/4K4 b - 1")

    def test_ink_matrix_separates_drawn_cells_from_paper(self):
        from PIL import Image, ImageDraw
        im = Image.new("L", (1800, 1800), 255)
        d = ImageDraw.Draw(im)
        # rank 1 file 8 (r0 c1) and rank 6 file 2 (r5 c7): fill the whole cell
        # a glyph-like blob: the cell must stay mostly paper, as a printed
        # piece does, so the median-relative threshold keeps its meaning
        d.rectangle([270, 60, 330, 140], fill=0)
        d.rectangle([1470, 1060, 1530, 1140], fill=0)
        cells = self.m.ink_matrix(im)
        self.assertGreater(cells[0, 1], 0.2)
        self.assertGreater(cells[5, 7], 0.2)
        self.assertLess(cells[4, 4], 0.05)
        self.assertLess(cells[8, 0], 0.05)

    def test_agreement_counts_matches_and_ignores_unjudged_cells(self):
        import numpy as np
        cells = np.zeros((9, 9))
        cells[0, 0] = 0.4
        grid = [[""] * 9 for _ in range(9)]
        grid[0][0] = "P"
        self.assertEqual(self.m.agreement(cells, grid), (81, 81))
        cells[0, 1] = 0.3                      # ink where the draft is empty
        self.assertEqual(self.m.agreement(cells, grid), (80, 81))
        cells[1, 1] = -1.0                     # a cell outside the square
        self.assertEqual(self.m.agreement(cells, grid), (79, 80))

    def test_shift_moves_the_sampling_window(self):
        from PIL import Image, ImageDraw
        im = Image.new("L", (1800, 1800), 255)
        d = ImageDraw.Draw(im)
        # the ink sits exactly one cell below where the nominal grid looks
        d.rectangle([70, 260, 130, 340], fill=0)
        self.assertLess(self.m.ink_matrix(im)[0, 0], 0.05)
        self.assertGreater(self.m.ink_matrix(im, dy=1.0)[0, 0], 0.2)

    def test_warp_follows_the_named_corners(self):
        from PIL import Image, ImageDraw
        # a 400x400 page whose board frame sits in a 200..300 box
        im = Image.new("L", (400, 400), 255)
        d = ImageDraw.Draw(im)
        d.rectangle([200, 200, 300, 300], fill=128)
        corners = [(50.0, 50.0), (75.0, 50.0), (75.0, 75.0), (50.0, 75.0)]
        sq = self.m.warp(im, "pct:0,0,100,100", corners, side=180)
        # the centre of the named quad is grey in the source, so it is grey here
        self.assertLess(abs(sq.getpixel((90, 90)) - 128), 12)


class TestRemainingCandidatesDoc(unittest.TestCase):
    """docs/remaining-candidates.md is generated from the drafts and the rules."""

    def test_table_is_in_sync(self):
        import remaining_candidates
        old = open(os.path.join(ROOT, "docs", "remaining-candidates.md"), encoding="utf-8").read()
        self.assertEqual(remaining_candidates.build(), old,
                         "docs/remaining-candidates.md out of sync")


class TestMirrorGrid(unittest.TestCase):
    """gyokuzu numbers files from the left; --mirror reverses the columns."""

    def test_mirror_swaps_the_edges(self):
        import board_cell_ink as b
        grid = b.sfen_grid("L8/9/9/9/9/9/9/9/8R b - 1")
        assert grid[0][0] == "L" and grid[8][8] == "R"
        m = b.mirror_grid(grid)
        self.assertEqual(m[0][8], "L")
        self.assertEqual(m[8][0], "R")

    def test_mirror_twice_is_the_original(self):
        import board_cell_ink as b
        grid = b.sfen_grid("1P1+Ppp3/2nG1P3/1L2LG3/1G2+b4/2B+pk4/1p1p1N3/4P1N2/5S3/9 b G 1")
        self.assertEqual(b.mirror_grid(b.mirror_grid(grid)), grid)


class TestFrameAuditDoc(unittest.TestCase):
    """docs/frame-audit.md is generated from the frames stored in the drafts."""

    def test_in_sync(self):
        import remeasure_board
        old = open(os.path.join(ROOT, "docs", "frame-audit.md"), encoding="utf-8").read()
        self.assertEqual(remeasure_board.build_doc(remeasure_board.all_rows()), old,
                         "docs/frame-audit.md out of sync")


class TestBoardFrames(unittest.TestCase):
    """Drafts read from a measured frame carry it, so the read can be repeated."""

    def test_frames_are_well_formed(self):
        import glob as g
        import json as j
        bad = []
        for path in g.glob(os.path.join(ROOT, "collections", "*", "*", "drafts", "*.json")):
            rec = j.load(open(path, encoding="utf-8"))
            frame = rec.get("source", {}).get("frame")
            if not frame:
                continue
            c = frame.get("corners") or []
            if (len(c) != 8 or not frame.get("pid") or not frame.get("rid")
                    or not isinstance(frame.get("mirror"), bool)):
                bad.append(path)
                continue
            xs, ys = c[0::2], c[1::2]
            if not (0 <= min(xs) and max(xs) <= 100 and 0 <= min(ys) and max(ys) <= 100
                    and max(xs) - min(xs) > 10 and max(ys) - min(ys) > 10):
                bad.append(path)
        self.assertEqual(bad, [])


class TestMaterialAuditDoc(unittest.TestCase):
    """docs/material-audit.md is generated over every collection."""

    def test_table_is_in_sync(self):
        import material_audit
        old = open(os.path.join(ROOT, "docs", "material-audit.md"), encoding="utf-8").read()
        self.assertEqual(material_audit.build_material(), old,
                         "docs/material-audit.md out of sync")

    def test_every_collection_with_drafts_is_audited(self):
        import material_audit
        for cid in ("seimyo", "kanju", "gyokuzu", "kinza", "meijin", "shiroto"):
            self.assertIn(cid, material_audit.BASES)


class TestViolationSquaresDoc(unittest.TestCase):
    """docs/violation-squares.md is generated and names the cells to re-read."""

    def test_table_is_in_sync(self):
        import material_audit
        old = open(os.path.join(ROOT, "docs", "violation-squares.md"), encoding="utf-8").read()
        self.assertEqual(material_audit.build_squares(), old,
                         "docs/violation-squares.md out of sync")

    def test_nifu_names_both_squares(self):
        import material_audit as m
        # sente pawns on 3三 and 3八: one file, one side
        sfen = "9/9/6P2/9/9/9/9/6P2/9 b - 1"
        self.assertEqual(m.violation_squares(sfen), [(u"二歩 3筋 先手", [(3, 3), (3, 8)])])


class TestPerSideAuditDoc(unittest.TestCase):
    """docs/per-side-audit.md is generated; one player cannot hold two sets."""

    def test_table_is_in_sync(self):
        import material_audit
        old = open(os.path.join(ROOT, "docs", "per-side-audit.md"), encoding="utf-8").read()
        self.assertEqual(material_audit.build_per_side(), old,
                         "docs/per-side-audit.md out of sync")

    def test_ten_black_pawns_are_flagged(self):
        import material_audit as m
        # ten sente pawns: under the 18-pawn total, over one player's nine
        sfen = "PPPPPPPPP/9/9/9/9/9/9/9/P8 b - 1"
        self.assertEqual(m.side_excess(sfen), [("b", "P", 10)])

    def test_hand_counts_toward_the_side(self):
        import material_audit as m
        # eight pawns on the board plus two in hand is ten for one player
        sfen = "PPPPPPPP1/9/9/9/9/9/9/9/9 b 2P 1"
        self.assertEqual(m.side_excess(sfen), [("b", "P", 10)])


class TestUnassignedHeadsDoc(unittest.TestCase):
    """docs/unassigned-heads.md is generated; it must match the head records."""

    def test_tables_are_in_sync(self):
        import build_unassigned_heads
        old = open(os.path.join(ROOT, "docs", "unassigned-heads.md"), encoding="utf-8").read()
        self.assertEqual(build_unassigned_heads.build(old), old,
                         "docs/unassigned-heads.md out of sync")


class TestProcedureMachineCheck(unittest.TestCase):
    """Each procedure's `machine_check` must match a fresh replay of its own moves.

    The block is what tells a reader whether a line is a complete forcing proof or
    a cut variation, so it may not drift away from the moves it describes.
    """

    def _tokens(self, proc):
        K = "零一二三四五六七八九"
        KIND = {"G": "金", "S": "銀", "N": "桂", "L": "香", "P": "歩", "B": "角",
                "R": "飛", "K": "玉", "Q": "と", "X": "杏", "Y": "圭", "Z": "全",
                "M": "馬", "H": "龍"}
        out = []
        for m in proc["moves"]:
            tok = (u"同" + KIND[m["piece"]]) if m["dest"] == "same" else (
                K[int(m["dest"][0])] + K[int(m["dest"][1])] + KIND[m["piece"]])
            if m.get("marker") == "+":
                tok += u"成"
            elif m.get("marker") == "d":
                tok += u"打"
            out.append(tok)
        return out

    def test_recorded_counts_match_a_fresh_replay(self):
        import replay_line
        bad = []
        for path in sorted(glob.glob(os.path.join(ROOT, "collections", "*", "*",
                                                  "procedures", "*.json"))):
            proc = load_json(path)
            mc = proc.get("machine_check")
            if not mc:
                continue
            if any(m["piece"] == "?" or m["dest"] == "?" for m in proc["moves"]):
                continue
            cid, num = proc["collection_id"], proc["covers_problems"][0]
            base = "edo" if cid == "seimyo" else "meiji"
            sfen = load_json(os.path.join(ROOT, "collections", base, cid, "drafts",
                                          "%03d.json" % num))["sfen"]
            bd, errs = validate.parse_sfen(sfen.replace("?", "1"))
            self.assertFalse(errs, (path, errs))
            side, prev, counts, applied = "b", None, [], True
            for tok in self._tokens(proc):
                digits, kind, marker = replay_line.parse_token(tok)
                cands = [prev] if digits == u"同" else [
                    (replay_line.KANJI.index(digits[1]), replay_line.KANJI.index(digits[0])),
                    (replay_line.KANJI.index(digits[0]), replay_line.KANJI.index(digits[1]))]
                chosen = None
                for sq in cands:
                    if not sq or not (1 <= sq[0] <= 9 and 1 <= sq[1] <= 9):
                        continue
                    b2 = replay_line.apply_move(bd, side, kind, marker, sq)
                    if b2 is None:
                        continue
                    king = validate.find_king(b2, "w" if side == "b" else "b")
                    if side == "b" and not (king and validate.is_attacked(b2, king, side)):
                        continue
                    chosen = (sq, b2)
                    break
                if not chosen:
                    applied = False
                    break
                sq, bd = chosen
                prev = sq
                if side == "b":
                    bd.side = "w"
                    counts.append(len(replay_line.legal_moves(bd, "w")))
                    bd.side = "b"
                side = "w" if side == "b" else "b"
            if not applied:
                bad.append((path, "line does not replay"))
                continue
            if counts != mc.get("defender_replies"):
                bad.append((path, counts, mc.get("defender_replies")))
        self.assertEqual(bad, [], "machine_check out of date")


class TestBoardGridFinder(unittest.TestCase):
    """tools/board_grid_finder.py must find the grid, not the frame around it.

    The frame of a printed board often sits a whole cell outside the grid, so a
    fit anchored on the outermost line is off by one.  The synthetic page here
    has that shape deliberately.
    """

    def test_finds_the_ten_rules_and_skips_the_frame(self):
        from PIL import Image, ImageDraw
        import board_grid_finder as bgf

        im = Image.new("L", (500, 500), 255)
        d = ImageDraw.Draw(im)
        for k in range(10):
            y = 60 + k * 40
            d.line([(20, y), (460, y)], fill=0, width=1)
            x = 60 + k * 40
            d.line([(x, 20), (x, 460)], fill=0, width=1)
        d.line([(20, 20), (460, 20)], fill=0, width=2)
        d.line([(20, 460), (460, 460)], fill=0, width=2)
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "page.png")
            im.save(path)
            hs, vs, _ = bgf.find(path, (0, 0, 500, 500))
        self.assertIsNotNone(hs)
        self.assertIsNotNone(vs)
        for fit in (hs, vs):
            self.assertEqual(fit["hits"], 10)
            self.assertAlmostEqual(fit["step"], 40.0, places=1)
            self.assertAlmostEqual(fit["start"], 59.0, delta=1.5)
            self.assertAlmostEqual(fit["positions"][-1], 419.0, delta=1.5)


class TestHumanChecklist(unittest.TestCase):
    """docs/human-checklist.md is the hand-off list for squares the scan cannot settle.

    It once missed two boards while every test stayed green, so the coverage is
    pinned here: a draft with any `?` must have a row, and every row must name a
    real draft.
    """

    def _rows(self):
        text = open(os.path.join(ROOT, "docs", "human-checklist.md"), encoding="utf-8").read()
        rows = set()
        for line in text.splitlines():
            if not (line.startswith("| seimyo |") or line.startswith("| kanju |")):
                continue
            cells = [c.strip() for c in line.strip("|").split("|")]
            try:
                rows.add((cells[0], int(cells[1])))
            except (IndexError, ValueError):
                pass
        return rows

    def _drafts(self):
        out = {}
        for path in glob.glob(os.path.join(ROOT, "collections", "*", "*", "drafts", "*.json")):
            rec = load_json(path)
            cid = rec.get("collection_id")
            if cid in ("seimyo", "kanju"):
                out[(cid, rec["number"])] = rec["sfen"]
        return out

    def test_every_board_with_unknowns_is_listed(self):
        rows = self._rows()
        missing = sorted(k for k, sfen in self._drafts().items()
                         if "?" in sfen and k not in rows)
        self.assertEqual(missing, [], "boards with ? missing from human-checklist.md")

    def test_every_listed_row_names_a_draft(self):
        drafts = self._drafts()
        extra = sorted(k for k in self._rows() if k not in drafts)
        self.assertEqual(extra, [], "checklist rows without a matching draft")


class TestMateScanReports(unittest.TestCase):
    """docs/*-mate-scan*.txt must only mention figures that exist."""

    def _numbers(self):
        nums = set()
        for path in glob.glob(os.path.join(ROOT, "collections", "*", "*", "drafts", "*.json")):
            rec = load_json(path)
            nums.add(rec["number"])
        return nums

    def _scan_rows(self, rel):
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            return []
        rows = []
        with io.open(path, encoding="utf-8") as f:
            for line in f:
                m = re.match(r"\s*(\d+)\s+(mate|no mate|unknown)", line)
                if m:
                    rows.append(int(m.group(1)))
        return rows

    def test_scan_reports_only_name_existing_figures(self):
        have = self._numbers()
        for rel in ("docs/shiroto-mate-scan.txt",
                    "docs/shiroto-mate-scan-deep.txt",
                    "docs/shiroto-mate-scan-d15.txt"):
            extra = sorted({n for n in self._scan_rows(rel) if n not in have})
            self.assertEqual(extra, [], "%s mentions missing figures" % rel)

    def test_no_figure_is_reported_twice_in_one_scan(self):
        # the main report keeps the first pass and the deep pass in separate
        # sections, so a figure may legitimately appear twice there
        for rel in ("docs/shiroto-mate-scan-deep.txt",
                    "docs/shiroto-mate-scan-d15.txt"):
            nums = self._scan_rows(rel)
            dup = sorted({n for n in nums if nums.count(n) > 1})
            self.assertEqual(dup, [], "%s repeats figures" % rel)


class TestDfpnUniqueReports(unittest.TestCase):
    """docs/*-unique-dfpn.txt: figures exist and header totals match rows."""

    def _paths(self):
        return sorted(glob.glob(os.path.join(ROOT, "docs",
                                             "*-unique-dfpn.txt")))

    def _numbers(self):
        nums = set()
        for path in glob.glob(os.path.join(ROOT, "collections", "*", "*",
                                           "drafts", "*.json")):
            nums.add(load_json(path)["number"])
        return nums

    def test_reports_only_name_existing_figures(self):
        have = self._numbers()
        for path in self._paths():
            with io.open(path, encoding="utf-8") as f:
                for line in f:
                    m = re.match(r"\s*(\d+)\s+(unique|multiple|NO_MATE|"
                                 r"UNKNOWN|HISSHI|SKIP)", line)
                    if m:
                        self.assertIn(int(m.group(1)), have, path)

    def test_header_totals_match_rows(self):
        for path in self._paths():
            with io.open(path, encoding="utf-8") as f:
                lines = f.read().splitlines()
            head = [l for l in lines if l.startswith("# ")
                    and "=" in l][-1]
            declared = {k: int(v) for k, v in
                        re.findall(r"(\w+)=(\d+)", head)}
            rows = {}
            for line in lines:
                m = re.match(r"\s*(\d+)\s+(unique|multiple|NO_MATE|"
                             r"UNKNOWN|HISSHI|SKIP)", line)
                if m:
                    key = m.group(2)
                    if key == "SKIP":
                        key = "SKIP_Q"
                    rows[key] = rows.get(key, 0) + 1
            self.assertEqual(declared, rows, path)


class TestHonSolutions(unittest.TestCase):
    """The 正本 solution lines must replay to mate (無駄合い included)."""

    def test_every_solution_replays(self):
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import replay_solutions as r
        bad = []
        total = 0
        for coll in r.COLLS:
            for path in sorted(glob.glob(os.path.join(
                    ROOT, "collections", coll, "problems", "*.json"))):
                rec = load_json(path)
                total += 1
                problem = r.replay(rec)
                if problem:
                    bad.append((coll, rec["number"], problem))
        self.assertEqual(total, 200)
        self.assertEqual(bad, [], bad[:5])


class TestFirstMoveRecheck(unittest.TestCase):
    """docs/first-move-recheck.md counts must match the boards."""

    def _ok(self, cid, coll):
        moves = load_json(os.path.join(ROOT, "docs",
                                       "%s-first-moves.json" % cid))["moves"]
        ok = 0
        total = 0
        for m in moves:
            rec = load_json(os.path.join(ROOT, "collections", coll, "drafts",
                                         "%03d.json" % m["number"]))
            if "?" in rec["sfen"]:
                continue
            total += 1
            bd, errs = validate.parse_sfen(rec["sfen"])
            self.assertEqual(errs, [])
            kw = validate.find_king(bd, "w")
            pos = bd.clone()
            pos.sq[(m["file"], m["rank"])] = ["b", m["piece"],
                                              bool(m["promoted"])]
            if kw is not None and validate.is_attacked(pos, kw, "b"):
                ok += 1
        return ok, total

    def test_doc_counts_match(self):
        text = io.open(os.path.join(ROOT, "docs", "first-move-recheck.md"),
                       encoding="utf-8").read()
        for cid, coll, label in (("seimyo", "edo/seimyo", "精妙"),
                                 ("kanju", "meiji/kanju", "貫珠")):
            ok, total = self._ok(cid, coll)
            m = re.search(r"\| %s \| (\d+) \| (\d+) \| (\d+)" % label, text)
            self.assertIsNotNone(m, cid)
            self.assertEqual(int(m.group(1)), ok, cid)
            self.assertEqual(int(m.group(2)), total - ok, cid)


    def test_flags_match_failures(self):
        """Every record that no longer checks is flagged needs_recheck."""
        for cid, coll in (("seimyo", "edo/seimyo"), ("kanju", "meiji/kanju")):
            moves = load_json(os.path.join(ROOT, "docs",
                                           "%s-first-moves.json" % cid))["moves"]
            for m in moves:
                rec = load_json(os.path.join(
                    ROOT, "collections", coll, "drafts",
                    "%03d.json" % m["number"]))
                if "?" in rec["sfen"]:
                    continue
                bd, errs = validate.parse_sfen(rec["sfen"])
                kw = validate.find_king(bd, "w")
                pos = bd.clone()
                pos.sq[(m["file"], m["rank"])] = ["b", m["piece"],
                                                  bool(m["promoted"])]
                ok = kw is not None and validate.is_attacked(pos, kw, "b")
                self.assertEqual(bool(m.get("needs_recheck")), not ok,
                                 (cid, m["number"]))


class TestProgressCounts(unittest.TestCase):
    """The progress table's 詰み證明 column must match the mate index."""

    def test_mate_column_matches_index(self):
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import build_mate_index as b
        data = b.build()["collections"]
        text = io.open(os.path.join(ROOT, "docs", "progress.md"),
                       encoding="utf-8").read()
        for line in text.splitlines():
            if "staging drafts" not in line or not line.startswith("| "):
                continue
            cells = [c.strip() for c in line.strip("|").split("|")]
            m = re.match(r"([a-z]+)", cells[0])
            if not m:
                continue
            cid = m.group(1)
            if cid not in data:
                continue
            self.assertEqual(int(cells[5]), len(data[cid]["mate"]), cid)


class TestMateIndex(unittest.TestCase):
    """docs/mate-index.json must equal what the generator produces."""

    def test_index_is_current(self):
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import build_mate_index as b
        path = os.path.join(ROOT, "docs", "mate-index.json")
        with io.open(path, encoding="utf-8", newline="") as f:
            actual = f.read().replace("\r\n", "\n")
        self.assertEqual(actual, b.render(b.build()))

    def test_scan_partitions_every_figure(self):
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import build_mate_index as b
        data = b.build()["collections"]
        for coll, block in data.items():
            total = sum(len(block[k]) for k in
                        ("mate", "no_mate", "unknown", "skipped", "hisshi"))
            self.assertEqual(total, 100 if coll != "kanju" else 50, coll)


    def test_hisshi_flag_matches_the_scan(self):
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import build_mate_index as b
        data = b.build()["collections"]
        bad = []
        for coll, block in data.items():
            flagged = set(block.get("hisshi", []))
            for path in glob.glob(os.path.join(ROOT, "collections", "*", coll,
                                               "drafts", "*.json")):
                rec = load_json(path)
                is_hisshi = ((rec.get("features") or {}).get("problem_kind")
                             == "hisshi")
                if is_hisshi != (rec["number"] in flagged):
                    bad.append((coll, rec["number"]))
        self.assertEqual(bad, [])


class TestQuietWin(unittest.TestCase):
    """features.quiet_win must be a legal quiet move whose replies all mate."""

    def test_quiet_win_moves_hold(self):
        bad = []
        for path in glob.glob(os.path.join(ROOT, "collections", "*", "*",
                                           "drafts", "*.json")):
            rec = load_json(path)
            mv = (rec.get("features") or {}).get("quiet_win")
            if not mv:
                continue
            bd, errs = validate.parse_sfen(rec["sfen"])
            if errs:
                bad.append((rec["id"], "sfen"))
                continue
            pos = bd.clone()
            e = validate.apply_usi(pos, mv)
            if e:
                bad.append((rec["id"], "illegal: %s" % e))
                continue
            kw = validate.find_king(pos, "w")
            if kw is not None and validate.is_attacked(pos, kw, "b"):
                bad.append((rec["id"], "gives check"))
                continue
            replies = validate.gen_replies(pos)
            if not replies:
                bad.append((rec["id"], "no replies"))
                continue
            depth = (rec.get("features") or {}).get("quiet_win_depth")
            if depth != 1:
                # deeper quiet wins are checked by hisshi_scan; here we only
                # pin the cheap invariants (legal, quiet, has replies).
                continue
            for reply in replies:
                t = pos.clone()
                if validate.apply_usi(t, reply):
                    bad.append((rec["id"], "reply %s illegal" % reply))
                    break
                mate1 = False
                for a in validate.gen_replies(t):
                    u = t.clone()
                    if validate.apply_usi(u, a) is None and validate.is_mate(u):
                        mate1 = True
                        break
                if not mate1:
                    bad.append((rec["id"], "reply %s escapes" % reply))
                    break
        self.assertEqual(bad, [])


    def test_quiet_wins_match_the_drafts(self):
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import build_mate_index as b
        data = b.build()["collections"]
        for coll, block in data.items():
            expected = []
            for path in glob.glob(os.path.join(
                    ROOT, "collections", b.COLL_PATHS[coll], "drafts",
                    "*.json")):
                rec = load_json(path)
                f = rec.get("features") or {}
                if f.get("quiet_win"):
                    expected.append((rec["number"], f["quiet_win"],
                                     f.get("quiet_win_depth", 1)))
            got = [(q["number"], q["move"], q["depth"])
                   for q in block["quiet_wins"]]
            self.assertEqual(sorted(expected), sorted(got), coll)


class TestDocLinks(unittest.TestCase):
    """Every local Markdown link must point at a file that exists."""

    def test_links_resolve(self):
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import check_doc_links
        bad = check_doc_links.check()
        self.assertEqual(bad, [], bad[:10])


class TestVerifyPv(unittest.TestCase):
    """Every published DF-PN line must replay to a mate with the validator."""

    def test_all_published_lines_replay(self):
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import verify_pv
        checked, problems = verify_pv.check()
        self.assertGreater(checked, 300)
        self.assertEqual(problems, [])


class TestSolutionsDoc(unittest.TestCase):
    """docs/shiroto-solutions.md must match what the generator produces."""

    def test_solutions_docs_are_current(self):
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import build_solutions_doc as b
        for coll in sorted(b.COLLS):
            path = os.path.join(ROOT, "docs", "%s-solutions.md" % coll)
            with io.open(path, encoding="utf-8", newline="") as f:
                actual = f.read().replace("\r\n", "\n")
            self.assertEqual(actual, b.build(coll), path)


class TestPrintedFirstMoveReports(unittest.TestCase):
    """docs/*-first-move-check.txt: figures exist and totals match rows."""

    def _paths(self):
        return sorted(glob.glob(os.path.join(ROOT, "docs",
                                             "*-first-move-check.txt")))

    def _numbers(self):
        nums = set()
        for path in glob.glob(os.path.join(ROOT, "collections", "*", "*",
                                           "drafts", "*.json")):
            nums.add(load_json(path)["number"])
        return nums

    def test_only_existing_figures(self):
        self.assertTrue(self._paths(), "no first-move reports found")
        have = self._numbers()
        for path in self._paths():
            with io.open(path, encoding="utf-8") as f:
                for line in f:
                    m = re.match(r"\s*(\d+)\s+([A-Z_]+)\s", line)
                    if m:
                        self.assertIn(int(m.group(1)), have, path)

    def test_header_totals_match_rows(self):
        for path in self._paths():
            with io.open(path, encoding="utf-8") as f:
                lines = f.read().splitlines()
            head = lines[0]
            declared = {k: int(v) for k, v in re.findall(r"(\w+)=(\d+)", head)}
            declared.pop("MATCH", None)
            rows = {}
            for line in lines[1:]:
                m = re.match(r"\s*(\d+)\s+([A-Z_]+)\s", line)
                if m:
                    rows[m.group(2)] = rows.get(m.group(2), 0) + 1
            self.assertEqual(declared, rows, path)


class TestShirotoLayoutTable(unittest.TestCase):
    """docs/shiroto-layout.md must agree with the drafts it describes."""

    def _rows(self):
        path = os.path.join(ROOT, "docs", "shiroto-layout.md")
        rows = {}
        with io.open(path, encoding="utf-8") as f:
            for line in f:
                m = re.match(r"\| (\d+) \|", line)
                if m:
                    rows[int(m.group(1))] = line
        return rows

    def _scan_depths(self):
        depths = {}
        for rel in ("docs/shiroto-mate-scan.txt",
                    "docs/shiroto-mate-scan-long.txt"):
            path = os.path.join(ROOT, rel)
            if not os.path.exists(path):
                continue
            with io.open(path, encoding="utf-8") as f:
                for line in f:
                    m = re.match(r"\s*(\d+)\s+mate proven at depth (\d+)", line)
                    if m:
                        depths[int(m.group(1))] = int(m.group(2))
        return depths

    def test_mate_depth_matches_scan(self):
        rows = self._rows()
        depths = self._scan_depths()
        bad = []
        for n, depth in depths.items():
            row = rows.get(n, "")
            m = re.search(r"確定（(\d+)手詰", row)
            if m and int(m.group(1)) != depth:
                bad.append((n, int(m.group(1)), depth))
        self.assertEqual(bad, [], "docs mate depth disagrees with the scan")

    def test_state_matches_board_and_mate(self):
        rows = self._rows()
        bad = []
        pattern = os.path.join(ROOT, "collections", "taisho", "shiroto",
                               "drafts", "*.json")
        for path in sorted(glob.glob(pattern)):
            rec = load_json(path)
            n = rec["number"]
            row = rows.get(n, "")
            full = "?" not in (rec.get("sfen") or "")
            has_mate = any(re.search(r"\d+手詰|で詰み證明", x)
                           for x in rec.get("notes") or [])
            if full != (u"確定" in row):
                bad.append((n, "board")) 
            if has_mate != bool(re.search(r"確定（\d+手詰", row)):
                bad.append((n, "mate"))
        self.assertEqual(bad, [], "shiroto-layout rows disagree with drafts")


class TestHandNotation(unittest.TestCase):
    """SFEN hands here use repeated letters; external tools need counts."""

    def test_repeated_letters_become_counts(self):
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import dfpn_scan
        self.assertEqual(dfpn_scan.normalize_hand("GGL"), "2GL")
        self.assertEqual(dfpn_scan.normalize_hand("PP"), "2P")
        self.assertEqual(dfpn_scan.normalize_hand("S2P"), "S2P")
        self.assertEqual(dfpn_scan.normalize_hand("RRB"), "2RB")
        self.assertEqual(dfpn_scan.normalize_hand("-"), "-")

    def test_solver_sfen_keeps_board_and_side(self):
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import dfpn_scan
        s = "9/9/9/9/9/9/9/9/9 b GGL 1"
        self.assertEqual(dfpn_scan.solver_sfen(s),
                         "9/9/9/9/9/9/9/9/9 b 2GL 1")


class TestUchifuzume(unittest.TestCase):
    """打ち歩詰め: dropping a pawn to mate at once is illegal shogi."""

    def _board(self, sfen):
        bd, errs = validate.parse_sfen(sfen)
        self.assertEqual(errs, [])
        return bd

    def test_pawn_drop_mate_is_rejected(self):
        # 素人42: the old Python proof ended with P*9h, a pawn-drop mate.
        rec = load_json(os.path.join(ROOT, "collections", "taisho",
                                     "shiroto", "drafts", "042.json"))
        pos = self._board(rec["sfen"]).clone()
        err = validate.apply_usi(pos, "P*9h")
        self.assertIsNotNone(err)
        self.assertIn("uchifuzume", err)

    def test_pawn_drop_check_is_allowed_when_it_does_not_mate(self):
        bd = self._board("4k4/9/9/9/9/9/9/9/4K4 b P 1")
        pos = bd.clone()
        self.assertIsNone(validate.apply_usi(pos, "P*5b"))
        self.assertFalse(validate.is_mate(pos))

    def test_gen_replies_skips_the_pawn_drop_mate(self):
        rec = load_json(os.path.join(ROOT, "collections", "taisho",
                                     "shiroto", "drafts", "042.json"))
        bd = self._board(rec["sfen"])
        # The drop is a mating move, so it must not appear among legal moves.
        self.assertNotIn("P*9h", validate.gen_replies(bd))


if __name__ == "__main__":
    unittest.main(verbosity=2)
