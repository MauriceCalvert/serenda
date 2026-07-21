## 2026-07-21 (18:44) — compose annotates by default, publish engraves clean urtext

Split the --annotate default by MODE (operator 2026-07-21): a plain compose engraves
SELF-DESCRIBING (annotate ON, unchanged), a --publish engraves a CLEAN URTEXT PDF
(annotate OFF). An explicit --annotate / --no-annotate overrides either.

- --annotate is now a tri-state BooleanOptionalAction (default None). New pure helper
  compose_run._resolve_annotate(annotate, publish) = `not publish` when unset, else the
  explicit flag -- the single source of the rule (A007), resolved once in compose.main()
  before dispatch.
- Publish previously IGNORED --annotate and HARDCODED annotate_lilypond=True (always
  annotated). Now `annotate` threads compose_run._run_publish -> publish_piece
  (annotate=False default) -> score_pdf.engrave_pdf(annotate) -> engrave_score
  (annotate_lilypond). Publish default is clean urtext; --annotate re-enables a
  self-describing published PDF. The .mxl stays clean urtext either way.
- New tests/compose_annotate_default_test.py (4 falsifiable cases: unset compose ON,
  unset publish OFF, explicit override each way).
- Docs: annotation.md ("ON by default" -> mode-dependent), digests.json --annotate
  gloss (also dropped stale .timeline.txt / plan-header text), guide HTML rebuilt.

Bundled a PRE-EXISTING stale-test fix in the same annotation area: annotation_engrave_
test.check_lilypond_carries_header_and_marks asserted `\markup \left-column` (the
plan-header dashboard REMOVED 2026-07-18 -- driver_outputs.py:144 / lilypond_writer.py:102
confirm it is no longer engraved). Renamed to check_lilypond_carries_boundary_marks,
dropping the removed-feature assertion, keeping the boundary-marks assertion. It had
been red since the header removal; unrelated to this change.

GATE: compose --help parser wiring smoke-clean; the 4 new unit tests pass; the fixed
annotation-engrave test verifying in the background.
