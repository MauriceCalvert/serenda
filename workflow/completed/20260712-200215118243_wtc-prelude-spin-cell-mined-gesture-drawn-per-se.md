## 2026-07-12 (20:02) — WTC prelude SPIN cell = mined gesture drawn per seed

The prelude-arch's invariant cell is now a MINED GESTURE drawn per seed, spun
through the phase-bank arch (closes the seed-near-determinism gap: previously only
the final cadence varied across seeds).

WHAT:
- New figure family `spun_gesture` (figuration_spun_gesture.py span orchestrator +
  figuration_spun_cell.py note-making), registered in VALID_FIGURE_FAMILIES and the
  render_figuration metre-family dispatch.
- New domain type `GestureCell(intervals, durations)` (common/domain_subject.py) +
  `FigurationSpec.spun_cell` carrier.
- PreludeArchModel.build_sections draws one mined head via choose_head (the mined
  per-composer vocab, mode-congruent) off content_rng (A005) and fills the cell onto
  the HEAD + two SPIN spans; the executor is RNG-free. HEAD/SPIN switch from the
  arpeggio family to spun_gesture; GATHER/PEDAL/cadence unchanged.

HOW the cell spins: the gesture (shape + its coupled rhythm) is TILED to fill each
bar; each statement opens on the next rotation anchor (root/3rd/5th) so the cell
spins as a rising broken chord (no literal-loop stutter) and resets per bar as the
descending-fifths harmony travels. Strong/skip notes snap to chord tones (consonance);
a support voice sounds one imperfect-consonance chord tone per strong beat, clearing
the figure's whole-bar range (L004) and register-continuous into the GATHER.

DECISION (operator-chosen, option A): the cell carries shape AND coupled rhythm, so
seeds differ in contour AND rhythm. NOT the episode renderer (co-equal imitation =
the dossier's counterpole to the 846 moto perpetuo; would build an invention). Reuses
the melody-core gesture-fill snap logic (inlined to avoid a figuration<-gait import
cycle) + the register-role frame.

BUGS FOUND+FIXED while building: restart-from-anchor stutter (rotation fix); rotation
overshoot / bar-reset physical leaps (decoupled seat + rotation_anchors compass
filter); support formed a TRITONE (used "not perfect" instead of a true imperfect
consonance -> grid speller mis-raised in minor) -> now requires a real third/sixth;
spacing preference pulled the bass-led support down to hug the low figure -> dropped
(the spacing ceiling was removed as a gate anyway).

VERIFY: 9 prelude-arch tests (updated + 2 new: invariant-cell-carried, seeds-differ)
+ 50 sibling figuration/model tests green; lawcheck clean; 70/70 configs 0-error
across 7 keys; A005 determinism byte-identical; 8 distinct cells over 12 seeds.

AUDITION: wtc_prelude C seed 1000, 516 notes 0 error/warn, rendered on .human.mid
(reaper --ensemble harpsichord) -> D:/Downloads/wtc_prelude_spun_gesture_C_1000.{flac,mid}.

Bob: perpetual motion + audible arch + seeds sing different tunes; two blemishes
(SPIN says its 5 bars twice = _SPIN_STATIONS tiled 2x; every bar climbs the same
root-3rd-5th staircase = per-bar rotation reset) -- both known deferred refinements,
not faults.

Worktree serenda-wt/grammar-survey (branch s/grammar-survey). Awaiting operator
audition + commit approval.
