## 2026-08-16 (10:42) — prelude_arch LANDED -- soprano cell mine + contour draw + the WTC 846 phase-bank Form

Landed the WTC 846 phase-bank Form (prelude_arch) + the two cell changes that made it draw
846's own figure, on the merged master base (operator ruling: commit/merge/ff/prune after
the ear vindicated it). vm_migration.md S5.6g is the authority; D1-D4 record decisions as
taken, S5.6g corrects where the master merge moved the ground.

Everything is prelude_arch-scoped: master had moved the shipped prelude onto the subject
GENERATOR (schedule_type motion_preludes), so it no longer reads the mined vocabulary, and
#0306 retired the idiom axis from the schedule Forms. So none of this touches shipped
behaviour.

## What landed
- extract_cell_vocab: the cell mine reads the SOPRANO only (highest-mean-pitch actuator per
  movement). Mining every voice harvested accompaniment as the figure -- BWV 922's LEFT-HAND
  broken octave [-7,7,-7] (56 occurrences in ord2, coverage 0.179) won its movement's modal
  vote. Falsifiable fixture tests/cell_vocab_soprano_test.py.
- Re-mined + re-promoted preludes_cells.yaml: 46 all-voice -> 21 soprano cells; bass octaves
  gone, 846 kept at 0.91. NO coverage floor: the operator heard all soprano cells and kept
  them (his earlier "excise tiny coverage" ruling yielded to the ear).
- device_schedule_cells.draw_cell gains prefer_contour ("arpeggio"/"scalar"): ranks the mined
  pool by leap-fraction instead of density. NOT wired to brief.idiom (retired by #0306) --
  passed explicitly by the model that wants it, so the shipped prelude's density draw is
  unchanged.
- prelude_arch model + wiring: registry, legality (forms entry + prelude legal_forms), genre
  file (no idiom), formal_planner geometry (floor DERIVED from the phase budgets as
  constants_prelude.ARCH_MIN_BODY_BARS), _LENGTH_DEBT_MODELS. Renders every phase through the
  VM; asks draw_cell for an arpeggio contour.

## Confirmed
--genre prelude_arch --home-key C --seed 1000: 35 bars, 468 notes, cell [2,3,-5] (846's
arpeggio) -- byte-for-byte the result the operator approved. Seeds 1001->BWV 887, 1002->939:
real arpeggios, robust. 32 targeted tests pass; validate OK; the 4 suite failures are
PRE-EXISTING on master (stale figuration test, composition-guide paths, cell_transforms
sub-grid -- verified identical with my work stashed).

## Open, landed anyway (operator's call)
#0305 (pedal phases sound a two-tone oscillation), the 5-bar STATIONS_SPIN periodicity, the
flat diatonic harmony. The Form's FIGURE is vindicated; its pedal close and harmonic journey
are not.
