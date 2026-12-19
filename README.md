# Open Tsume — Public-domain tsume-shogi dataset

[日本語](README.ja.md)

**Open Tsume** is an open dataset of Edo-period tsume-shogi (mate problems)
whose copyrights have expired. Every problem is traceable to its primary
source, stored in machine-readable formats (SFEN / USI / KIF / JSON), and
checked by software validation.

- 🎯 Not tied to any single game or service. Free for games, web services,
  shogi software, engine tests, LLM/AI benchmarks, research, education,
  redistribution, and derived datasets.
- 📜 Original works: **Public Domain** (e.g. Ito Kanju, *Shogi Zuko*, 1755).
- 🗃️ This project's machine-readable records: **CC0 1.0** (see LICENSE-DATA).
- 🛠️ Validation/conversion code: **MIT License** (see LICENSE-CODE).

## Status

- *Shogi Zuko* (Ito Kanju, 1755): all 100 problems transcribed and
  validator-checked (`tools/validate.py`). Each record carries a canonical
  verified line (`solution_usi`) with `status.solution_verified` as a
  single-line guarantee only (legal moves, continuous check, final mate on
  that recorded line — not a complete branched solution; see
  `docs/validation.md`). Former futile-interposition notes (026/073/093)
  are retained in per-record `notes`; where every remaining reply allows
  immediate mate-in-1 they are recorded as verified.
  `status.unique_solution_verified` remains `false` (no yozume search in v1).
- *Shogi Musou* (Ito Sokanz III, 1734): all 100 problems transcribed and
  validator-checked. Same single-line guarantee applies. Former
  futile-interposition notes (028/031/037/043) are retained; 031/037 overlap
  with the imperfect works cited in the literature (edition/transmission
  identification is future work).
- *Shogi Gyokuzu* (Kuwahara Kimimasa, 1836): `drafts/` holds 100 drafts
  (`collections/edo/gyokuzu/drafts/001.json` … `100.json`) against the
  target 100 (`collection.json` `problem_count: 100`). The cho framework is
  fixed (upper 50 cho / lower 28 cho, 100 figures + 100 procedures → 100
  problems; see `docs/research.md` §1.5); individual `source.page` cho fill
  remains pending (`丁未確定` maintained; see
  `docs/gyokuzu-transcription.md` §4, §7.5残件3). All 100 boards are read
  (0 `?` squares remain). The DF-PN scan gives 52 mate proofs, 11 hisshi
  (quiet wins), 37 no-mate positions, and 38 unique first moves
  (`docs/gyokuzu-dfpn.txt`, `docs/gyokuzu-unique-dfpn.txt`). Intended-line
  USI rate is 0% (`intended_solution_usi: null` 100/100) and canonical-line
  rate is 0% (`solution_usi: []` 100/100). Promotion to `problems/` is 0
  (`problems/` does not exist; `problems_transcribed: []`); drafts are
  staging and never counted as promoted. All 100 drafts keep
  `needs_manual_review: true`. Details: `docs/gyokuzu-transcription.md` §6–§7,
  `docs/research.md` §1.5.
- *Shogi Kinza* (Fukushima Junki, NDL publication year missing so
  `published_year: 1800` is provisional): `drafts/` holds 54 drafts
  (`collections/edo/kinza/drafts/001.json` … `054.json`) against the
  target 54 (`collection.json` `problem_count: 54`: first volume 1–28 +
  main 29–50 + appendix 1–4). Individual cho fill remains pending
  (`丁未確定` maintained; see `docs/kinza-transcription.md` §3–§4). Board SFEN remain the all-`?` placeholder
  (no diagrams, mojifu undeciphered); intended-line USI rate 0%
  (`intended_solution_usi: null` 54/54) and canonical-line rate 0%
  (`solution_usi: []` 54/54). Promotion to `problems/` is 0
  (`problems/` does not exist; `problems_transcribed: []`). All 54 drafts
  keep `needs_manual_review: true`. Details:
  `docs/kinza-transcription.md` §7.
- *Shogi Seimyo* (8th Ito Sokin, 1883): the upper volume (PID:861216) has 100 board
  diagrams, drafted as `collections/edo/seimyo/drafts/001.json` … `100.json`.
  The lower volume (PID:861217) has no diagrams; it is a 100-problem text collection
  whose leaf-to-number mapping is now fixed for all 25 leaves (`docs/procedures.md` §1.1).
  0 `?` squares remain (100 of 100 boards have no `?`), intended-line USI rate is 0%, and all 100 drafts keep
  `needs_manual_review: true`. Notation (the printed digit pair is either rank-then-file or
  file-then-rank; the reading is resolved by whether it checks) and
  the verified-prefix convention are documented in `docs/procedures.md` §3.6.
  The first move is confirmed for **72 of 100** problems (`docs/seimyo-first-moves.json`; status in `docs/first-move-status.md`).
  The DF-PN scan gives 52 mate proofs, 11 hisshi, 37 no-mate positions, and
  47 unique first moves (`docs/seimyo-dfpn.txt`, `docs/seimyo-unique-dfpn.txt`).
- *Shogi Kanju* (Kawamura Koshi, 1877): the main volume (PID:861191) has 50 board
  diagrams, drafted as `collections/meiji/kanju/drafts/001.json` … `050.json`.
  The solution volume (PID:861192) is numbered 壹番〜五十番 and matches the main
  volume by number (`docs/kanju-transcription.md` §5). 10 `?` squares remain (43 of 50 boards have no `?`),
  intended-line USI rate is 0%, and all 50 drafts keep `needs_manual_review: true`.
  The first move is confirmed for **42 of 50** problems: `docs/kanju-first-moves.json` and `docs/kanju-procedure-readings.json`.
  The DF-PN scan gives 32 mate proofs, 2 hisshi, 9 no-mate positions, 7 cases
  skipped because of `?` squares, and 24 unique first moves
  (`docs/kanju-dfpn.txt`, `docs/kanju-unique-dfpn.txt`).
- *Meijin Tsume Shogi Hyakuban* (NDL PID:935873, 1912): `drafts/` holds 100
  drafts (`collections/taisho/meijin/drafts/001.json` … `100.json`). All 100
  boards are read (no `?` squares). The DF-PN scan gives 95 mate proofs,
  2 hisshi, 3 no-mate positions, and 61 unique first moves
  (`docs/meijin-dfpn.txt`, `docs/meijin-unique-dfpn.txt`). Intended-line and
  canonical-line USI rates are 0%; promotion to `problems/` is 0; all 100
  drafts keep `needs_manual_review: true`.
- *Shiroto Tsume Shogi* (NDL PID:963746, 1922): `drafts/` holds 100 drafts
  (`collections/taisho/shiroto/drafts/001.json` … `100.json`). 99 of 100
  boards are read (1 square remains `?`, blocked by an ink blot). The DF-PN
  scan gives 87 mate proofs, 9 hisshi, 3 no-mate positions, 1 case skipped
  because of `?` squares, and 60 unique first moves
  (`docs/shiroto-dfpn.txt`, `docs/shiroto-unique-dfpn.txt`). Intended-line
  and canonical-line USI rates are 0%; promotion to `problems/` is 0; all 100
  drafts keep `needs_manual_review: true`.
- Two-track solutions: `solution_*` = verified canonical line (mate guarantee
  on that line); `intended_*` = historical transcription (原典翻刻, legality
  replay only, `null` USI while pending). E.g. zukou-020 keeps
  `intended_solution_source` (NDL PID / canvas / columns) with null USI plus
  a lineage-mismatch warning. The viewer renders 想定解法 / 検証解 separately.
- Solver crosscheck: when applied, recorded in `verification.method`
  following the fixed template in `docs/validation.md` (engine / date /
  conditions / result / handling). It never rewrites `sfen`; corrections go
  to `corrected_sfen` + `correction_note`. Scope example: zukou-050 — the
  recorded 9-ply main line satisfies the single-line guarantee while the
  fully branched complete solution is 21 plies.
- Edition control (Zuko): two layers recorded in
  `collections/edo/zukou/collection.json` `edition_note` — Layer A: 1821
  (Bunsei 4) colophon / Hokurindo; Layer B: Meiji Yoshikawa Hanshichi reprint
  series. Until final edition identification, all records keep
  `needs_manual_review: true`.
- All 200 promoted records (Zuko + Muso) carry `needs_manual_review: true`
  until collated against national-government archive scans, and all 504
  drafts (Gyokuzu 100 + Kinza 54 + Seimyo 100 + Kanju 50 + Meijin 100 +
  Shiroto 100) likewise keep `needs_manual_review: true`.
  Records are Stage-1 reference
  transcriptions (board facts + main lines only, no commentary); see
  `docs/provenance.md`, `docs/data-policy.md`, `docs/data-acquisition.md`.

## Current verification status (DF-PN scan, 2026-12-16)

| collection | boards complete (`?`=0) | `?` squares | mate proofs | hisshi (quiet win) | no mate | unique first move |
|---|---:|---:|---:|---:|---:|---:|
| Gyokuzu | 100 / 100 | 0 | 52 | 11 | 37 | 38 |
| Seimyo | 100 / 100 | 0 | 52 | 11 | 37 | 47 |
| Meijin | 100 / 100 | 0 | 95 | 2 | 3 | 61 |
| Shiroto | 99 / 100 | 1 | 87 | 9 | 3 | 60 |
| Kanju | 43 / 50 | 10 | 32 | 2 | 9 | 24 |
| Kinza | 0 / 54 | 4,374 | 0 | — | — | — |
| Zuko / Muso | 200 / 200 | 0 | 200 (solution replay) | — | — | — |

- Mate proofs and first-move uniqueness: `docs/mate-index.json` (generated from
  `docs/<collection>-dfpn.txt` / `-unique-dfpn.txt`). "Unique first move" is
  the DF-PN uniqueness result, not the printed-head confirmation
  (Seimyo 72/100, Kanju 42/50).
- 必死 (hisshi) = positions won by a quiet move, not by a checking tsume:
  `docs/hisshi.md`.
- Every published DF-PN mate line is replayed with the stdlib validator
  (`tools/verify_pv.py`): 318/318. The 200 promoted Zuko/Muso lines are
  checked by `tools/validate.py`.
- Kinza has no board diagrams (a text collection of game records); its board
  SFEN is the all-`?` placeholder (4,374 squares) until the text is decoded.
- The web draft page exposes every draft's current diagram together with the
  cited NDL scan images (`web/drafts.html`, `web/images/`).

## Repository layout

```text
edo_era_tsume_shogi/
├── README.md / README.ja.md
├── LICENSE-DATA (CC0-1.0) / LICENSE-CODE (MIT)
├── CONTRIBUTING.md
├── docs/            research.md, methodology.md, copyright.md,
│                    provenance.md, validation.md,
│                    data-policy.md, data-acquisition.md
├── collections/
│   ├── edo/
│   │   ├── zukou/collection.json + problems/001.json … (100)
│   │   ├── musou/collection.json + problems/001.json … (100)
│   │   ├── gyokuzu/collection.json + drafts/001.json … (100, staging)
│   │   ├── kinza/collection.json + drafts/001.json … (54, staging; no diagram)
│   │   └── seimyo/collection.json + drafts/001.json … (100, staging) + procedures/
│   ├── meiji/
│   │   └── kanju/collection.json + drafts/001.json … (50, staging) + procedures/
│   └── taisho/
│       ├── meijin/collection.json + drafts/001.json … (100, staging;
│       │   名人詰将棋百番, PID 935873; all 100 boards read, 0 `?`,
│       │   95 mates proved — docs/meijin-dfpn.txt)
│       └── shiroto/collection.json + drafts/001.json … (100, staging;
│           素人詰将棋, PID 963746; 99 boards read (1 blocked by ink
│           blot), 87 mates proved, 60 of them unique first move —
│           docs/shiroto-dfpn.txt, docs/shiroto-unique-dfpn.txt)
├── schema/problem.schema.json    # JSON Schema (incl. intended_* fields)
├── tools/
│   ├── validate.py               # stdlib-only validator (schema/SFEN/solution/mate/draft checks)
│   ├── build_web.py              # generate Pages KIF/JSON/viewer index from canonical USI/SFEN
│   ├── build_drafts_page.py      # publish board drafts + NDL scan images (--check for sync)
│   ├── build_procedures_page.py  # publish procedure leaves + worksheets (--check for sync)
│   ├── build_review_page.py      # publish the human-comparison guide (--check for sync)
│   ├── dfpn_scan.py / dfpn_unique.py / verify_pv.py   # DF-PN scans + stdlib PV replay
│   ├── build_solutions_doc.py / build_mate_index.py   # solution docs + mate-index.json
│   ├── iiif_crop.py / iiif_grid.py / board_grid.py / find_columns.py / leaf_bands.py
  │   └── column_sheet.py      # proof sheet with numbered columns
│   │                             # NDL IIIF cropping, coordinate grid, board ink map, column detection
│   ├── guess_first_move.py       # list checking (piece, square) pairs / test both digit orders
│   ├── list_first_move_targets.py# list unverified problems by fewest `?`
│   ├── leaf_heads.py            # map leaf column heads to the problems they check
  └── first_move_gaps.py       # heads that check only the target, not its neighbours
├── tests/run_tests.py            # unittest suite (runs validator over dataset)
├── web/                          # GitHub Pages kifu viewer (static, no deps)
└── .github/workflows/ci.yml      # schema + SFEN + solution + provenance checks
```

## Data model (per problem)

- `id` (e.g. `zukou-001`), `collection_id`, `number`
- `sfen` — canonical position (side to move always `b`; sente hand in
  capitals + gote box in lowercase)
- `solution_usi` / `solution_moves` — canonical verified line (検証解):
  the solver-checked mating line the validator walks and mate-checks
- `intended_solution_usi` / `intended_solution_moves` /
  `intended_solution_source` — intended line (想定解法・原典翻刻):
  the solution text as read from the primary-source scan, transcribed to
  USI. Nullable while pending (`null` USI + source progress note is a
  legitimate intermediate state). Legality replay only; mate is not claimed
- `status` — object `{position_verified, solution_verified,
  unique_solution_verified, intended_solution_verified}`.
  `solution_verified: true` asserts only the single-line guarantee
  (legal, continuous check, final mate with zero replies on that line —
  no claim over off-line gote alternatives, longest defense, or yozume;
  see `docs/validation.md`). `unique_solution_verified` stays `false`
  in v1. `intended_solution_verified` asserts legality replay of the
  intended line only
- `verification` — method, tool, date, reference URLs, `needs_manual_review`.
  Solver crosschecks (if any) are recorded in `method` per the template in
  `docs/validation.md`
- `source` — original title, repository (NDL), identifier, page, URL, edition.
  `edition` carries the two-layer control (Zuko 1821 colophon vs Meiji
  reprint; Muso transmission variants)
- `rights` — `{original_work: Public Domain, dataset_record: CC0-1.0}`
- `corrected_sfen` (+ `correction_note`) — kept `null` unless a corrected
  edition exists; the original is never overwritten

See `schema/problem.schema.json`, `docs/methodology.md`, and
`docs/validation.md`.

## Use it

```bash
git clone https://github.com/tokoroten/edo_era_tsume_shogi.git
python3 tools/validate.py collections/edo/zukou/problems/001.json
python3 tools/validate.py --draft      # staging drafts (? squares allowed)
python3 tools/validate.py --procedures # 詰手 transcription structure
python3 tests/run_tests.py
```

Browse the kifu on [GitHub Pages](https://tokoroten.github.io/edo_era_tsume_shogi/) (static viewer + downloadable KIF/JSON).

## Provenance

```text
Edo-period original
↓ national-government archive (e.g. NDL)
↓ volume / page / problem number
↓ transcription (who, from what, how)
↓ machine-readable form (SFEN/USI, two tracks: intended vs solution)
↓ software validation (+ solver crosscheck where applied)
↓ Open Tsume
```

Details: `docs/provenance.md`. Data acquisition is national-archives-only
per `docs/data-policy.md`; NDL IIIF reproduction steps: `docs/data-acquisition.md`.
Records not yet collated against the original scans carry
`verification.needs_manual_review: true` and are visibly marked in the viewer.

## Contributing

See CONTRIBUTING.md. Key rules:

- National-government archives only (e.g. NDL). No scraping of modern
  sites/books. No data of unknown provenance. See `docs/data-policy.md`.
- Transcribe by direct reading of the primary-source scans in
  national-government archives (e.g. NDL); record the source.
  Third-party KIF files are not used.
- Keep the two tracks apart: `intended_*` (transcription, legality only) vs
  `solution_*` (verified mate line). Never overwrite `sfen` (original); put
  fixes in `corrected_sfen` + `correction_note`.
- Solver results go to `verification.method` (template) + `notes`; they never
  rewrite `sfen` by themselves.
- CI must pass (schema, SFEN, solution legality, final mate, provenance).
