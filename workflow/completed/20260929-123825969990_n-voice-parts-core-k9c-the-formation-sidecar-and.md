## 2026-09-29 (12:38) — N-voice parts core K9c: the .formation sidecar and bob_sheet

Stage K9c of the parts-based N-voice core (docs/Tier3_Design/nvoice_parts.md S8.3; S10.6 items 102-106; nvoice_parts_build.md K9), built under the operator's /goal delegation of 2026-09-28. Bob's FORMATION line becomes a sidecar of every piece. New files only: no existing byte moves.

Built (by an agent to my spec, reviewed by me):
- One builder of the line, `annotation.formation_line.formation_line_of_binding(binding, placeholders)` (item 103). It reads each instrument's `label:` and actuator count from its file, then calls the pure `formation_line`. `tools/print_formation_line.py` is now a thin caller of it.
- The driver writes `<stem>.formation` beside every composed `.note` (`driver_outputs._write_formation`, item 104).
  - Solo pieces are included (`formation: track 0 cello`).
  - The early `.brief` write never writes one, so a refused piece has no `.formation`.
  - The binding and its placeholder parts ride out of `driver_resolve._resolve_scoring`; the placeholders are read by the consort's name.
- The published bundle carries `.formation` (`publish._BUNDLE_SUFFIXES`, item 105).
- `tools/bob_sheet.py <piece.note> <out_dir> [--name piece_X]` assembles the multi-part blind read from the sidecar (item 106).
  - It refuses a piece with no sidecar (no fallback to the `.brief`), a one-part piece (the solo protocols are untouched), a name that carries the stem or a separator, and any overwrite.
  - It writes the neutral `.note` and the runbook's prompt, filled in.
- `tools/q1_diff.py` shows a differing `.formation` as text.
- The agent also removed a dead `REAL_HUMANISER` import in `driver_outputs`.
- Docs:
  - `workflow/runbook.md`: the outputs table, the bundle, and the multi-part read, which now goes through `bob_sheet`. A stale "six-file" bundle sentence was corrected.
  - `workflow/bob.md`: one clause (where the line comes from).
  - design S8.3 and items 103-106; the publisher, annotation and instruments readmes.
- Tests:
  - `tools/bob_sheet_test.py` (20; must-rejects for each refusal);
  - `tests/driver_formation_sidecar_test.py` (5: the one-part line, the placeholder mark, the default binding);
  - the compose-output test asserts a sidecar beside the `.note` and none on a refused compose;
  - the bundle test's suffix set.

Witness (transient): every `.formation` in the Q1 was compared with `tools/print_formation_line.py` run on its piece's `.brief`. 158 of 158 equal.

Gate: 530 targeted tests pass: every test and tool test file importing the driver's outputs, the resolver, the publisher, the formation line or the Q1 diff, plus `tests/driver_test.py` and the five periodic machinery tests. lawcheck is clean. M008 is within the caps (formation_line 38, driver_outputs 68, bob_sheet 43). validate is OK. pyflakes is clean apart from `driver.py`'s re-export facade, unchanged. Q1: every set plus SD, performed pass, against q1/k9b_after (compose tree = master 4ae7f9611). 1464 files identical. 158 files on the after side only, every one a `.formation` (one per `.note`). Exit codes identical; file counts up by exactly one wherever a `.note` exists. The prediction (one new sidecar per piece, no other byte) held.
