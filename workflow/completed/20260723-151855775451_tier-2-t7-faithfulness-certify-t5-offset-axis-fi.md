## 2026-07-23 (15:18) — Tier-2 T7: faithfulness certify + T5 offset-axis fix

Built Tier-2 layer 7 (spec bach_clean_decoration_interpretive.md T7): the faithfulness gate
+ snapshot report over the whole T1..T6 stack. Designed via a 3-agent adversarial audit
(tonal/form/vocab) that verified every invariant on the corpus AND found a real T5 bug.

CERTIFY (analysis/interpret/):
- certify.py: seven HARD checks, each recomputing INDEPENDENTLY (not trusting a stored
  label) so column drift is caught -- home_anchor (bar-1 key area == catalogue home key, by
  PITCH CLASS not string, enharmonic-safe), dominant_lt (function='dominant' => LT in
  chord_pcs), final_cadence (exactly one is_final per noted piece, D017), distinctiveness
  (tCell label == df rule), cell_spans (off_hi>=off_lo), head_count (one head/piece),
  class_coverage (one in-vocab tPieceClass/piece).
- certify_build.py: runs the gate, asserts every HARD==0 (throws with counts if RED), emits
  a snapshot report (row counts + SOFT verify-tail diagnostics).

FULL-CORPUS GATE: GREEN -- all 7 HARD checks 0/882. Snapshot: tHarmony 459,586, tNoteRole
1,040,073, tCadence 2,554, tCell 22,847, tCellOccurrence 1,032,453, tTheme 32,806,
tPieceClass 882. SOFT (verify tail, not fatal): final-unknown 39, zero-length cell spans
2,766 (chordal voices), chord@0.0 14,864, R015-flagged 44,219, keyarea conf<0.05 8,981,
answer-w/o-subject 16, class conf<0.6 376.

T5 BUG FOUND + FIXED AT SOURCE (the audit's adversarial win): cells_build + theme_build
ordered the voice stream by rawOffset but stored the QUANTISED Offset, while line.py
computed mel_interval in (Offset,midi) order -- so where quantisation reorders a pair (grace
notes / bar-ties) the spans went BACKWARDS (5,002 reversed cell-occurrence spans + 77 theme
spans) AND the interval sequence was misaligned. Fix: both builders now ORDER BY
n.Offset,n.midiNote (matching line.py) -> reversed spans 0, and cells realign (26,854 ->
22,847 -- the correct vocabulary). The T7 cell_spans gate would have correctly RED'd on the
old build.

Falsifiable validators (E007), 7 certify tests each with a reject fixture (wrong opening key;
dominant missing LT; mislabelled cell; reversed-span-only; double head; missing final;
out-of-vocab class). 18 tests (incl. re-run T5) + lawcheck clean.

Run order (COMPLETE TIER): decorate -> build -> harmony_build -> nct_build -> cadence_build
-> cells_build -> theme_build -> piececlass_build -> certify_build. This closes Tier-2
interpretive decoration T1..T7. NOT committed; awaiting approval. (This branch also re-runs
cells/theme on the real corpus once merged, since it fixes their offset axis.)
