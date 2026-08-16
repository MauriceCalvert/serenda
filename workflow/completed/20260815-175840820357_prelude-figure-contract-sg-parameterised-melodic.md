## 2026-08-15 (17:58) — Prelude figure contract: SG parameterised, melodic score reads pitch levels, agogic lean deleted

EAR-APPROVED: prelude seed 1008, 19 bars, cell (2, 2, -1), published as
publish/014_Prelude_C_Major_Harpsichord.

The unifying finding: the subject generator was hard-coupled to fugal genres, so a
prelude asking it for a FIGURE got a fugal head's geometry, a fugal head's admission
gates, and a scorer that could not measure pitch at all.

1. INVOCATION CONTRACT (subject_generator.spun_cell.SubjectCellRequest). The caller
   states the rhythm geometry and every admission parameter; nothing is inferred from
   the genre. Two presets: subject_cell_request (fugal head, zone-sized, tunable leap
   -- the invention, byte-identical) and figure_cell_request (sized by TILING so the
   statement divides the bar; zero required leaps). Selected by a new genre field
   `cell_kind` (default `subject`), because cell_source can no longer discriminate --
   both device_schedule genres now generate.
   Grounding: the tiling rule is the invariant _fits_metre already enforces on the
   mined pool and the generator path never had; at 4/4 in 16ths it admits only 4 notes,
   removing the 3-note cells that tiled to 0, 3/16, 6/16, 9/16, 12/16 + a stub. The
   zero-leap rule is corpus-stated: BWV 863's mined figure of this very slice spans no
   interval wider than a third, so the mandatory leap refused a real Bach figure.

2. _score_melodic_quality READS PITCH LEVELS, not wrapped degrees. Its five pitch-shape
   components were measuring degrees wrapped by %7 -- which capped every span at 6
   against a span_limit of 9, folded a seventh onto a second, read a DESCENDING fifth
   from the tonic as ASCENDING, and scored a rising fourth and a falling fifth
   IDENTICALLY (they wrap to the same degrees). The tie fell to enumeration order, and
   valid_intervals lists -4 before +3, so EVERY generated prelude figure opened by
   dropping a fifth -- 8 seeds of 8. No constant changed: span_limit was always
   documented as a diatonic-STEP span and _max_leap_norm as a "raw (unwrapped)" leap,
   so the formulas were written for pitch levels and handed degrees. The bug was the
   argument. Components 6-7 (tonic economy, closing strength) stay on degrees.

3. THE ROSALIA AGOGIC LEAN (_ARTIC_LAST = 1/8) DELETED. A hardcoded rhythm literal with
   no corpus behind it and invisible to L029; a second, undrawn relief mechanism running
   beside bar_rhythm_cell's planner-drawn schedule (measured 5.14% pooled / 2.4% median)
   at a 100% rate; and it turned a 4/16 statement into 5/16, breaking the tiling on the
   MAJORITY of bars (seed 1000 develops 12 of 15). Bar 1: 13 figure notes at 0, 5/16,
   10/16, 15/16 + a stub -> 16 notes opening on beats 1/2/3/4.

RESULT (seed 1000 figure notes/bar): 16 16 9 16 16 7 16 16 16 10 8 16 8 16 8 32 32 8 4 4 3 1
-- dense running 16ths, thinned on the drawn relief and carrier-swap bars, 32nds at the
climax panel, liquidating to the close. Variety from DEVELOPMENT, not from the cell,
which is the operator's ruling.

STILL LEAPY, NOW HONESTLY SO: -4 survives in 7 of 8 seeds, on MERIT -- from the tonic the
affect's max_leap_semitones: 5 leaves only {+1,+2,+3,-4} legal and a correctly-measured
span-and-leap reward picks the widest. That is a taste question about what the seven
components should reward, not a defect.

REFUTED THIS SESSION: the design doc's step 1 (draw the subject's rhythm from the curated
km templates at speed=None) -- auditioned and rejected, "unbearably slow". A curated
template is a head rhythm for a subject that SPINS; tiled as a prelude figure it lands as
crotchets. _PRELUDE_SPEED = 1/16 stands.

Also: prelude.yaml binds `consort: harpsichord` (required to publish; composed .note
verified byte-identical, so it adds the render mix only). Dead
min_characteristic_leap_semitones argument dropped.

Docs repaired in step: prelude_subject_spine.md (what landed + step 1 refuted),
device_schedule_executor.md (cell_kind), vm_implementation.md and
recipe_driven_realizer.md (the lean removed from the "moves intact" lists).

Tests: 13 new across two files, each shipping the fixture it must reject; 194 green
across SG / spun / device_schedule / realizer. lawcheck --new-only exit 0.
