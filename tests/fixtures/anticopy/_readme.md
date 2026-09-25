# tests/fixtures/anticopy/

The fixtures of the anti-copy gate's test (`tests/analysis/anticopy_test.py`; `docs/Tier3_Design/cello_prelude_passage.md`
§7.8). The HARD must-rejects are built in the test from Bach's own bars, read from `canonical.db`; these files hold the
rest.

- **`landmark_cases.yaml`** — the landmark rule's must-report and must-not-report cases: each a placement's frame trace
  lines (keys, pedals, passages, and each departure-class passage's first-bar voicing -- M1's, and in C2's shape M3's
  and M4's), CONSTRUCTED from the bars its placement fixes, never from a compose of a registered pair, and the exact
  report it must give. A hit is written
  `<our role> <our bars> <source> <source bars...>`.
- **`lines/<slice>/`** — each passage-engine genre's REGISTERED lines, the gate's must-accepts: every `<stem>.note` with
  its `.trace`, identical to the composed files (the engine writes a `.trace` with CRLF endings, which the repository
  stores as LF, `.gitattributes`), and `expected.yaml`, per stem: `longest` (the longest exact
  interval run over every source), `cleared` (every contour run of four or more bars the roots clear, written
  `<source> ours <bars> source <bars>`) and `landmarks` (the landmark report); a HARD hit fails the test. The directory
  is named for the slice a roster genre names in `plan_models:`, found through the roster, never by a name in code
  (M010), and a directory no passage-engine genre names is refused. A genre gains its directory when its lines are
  registered and composed (the cello at the rewrite's commit 8).

| Directory | Lines | Provenance |
|---|---|---|
| `lines/violin_prelude/` | B 1004, G 1006, B♭ 1000, B minor 1003, D 1000, A 1006 | V1's released pieces (master `d28d7e68c`), copied from the branch-point baseline, never recomposed |
