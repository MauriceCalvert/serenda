## 2026-08-02 (22:03) — Harmonic grammar campaign: rows A1-A6 measured, the fifths cursor excised, the register followed

Rows A1-A6 measured on the rebuilt corpus, each independently re-derived; steps 2, 3 and 4
built and measured. Continues the Step 0 entry earlier today.

## The rows (docs/Tier3_Design/harmonic_grammar_campaign.md S3.1 has the full table)

Four rows confirmed outright, one partially, and TWO of the six closed by a DECISION rather
than by a build -- which is section 0's own rule working.

* **A2 -- do not build the function labeller.** The gate fails 4.7x over (`other` = 23.685%,
  and no subsetting reaches 0.05) and the column is not repairable by re-labelling: 68% of
  `other` is a chord-IDENTIFICATION artefact -- 51.21% of harmony rows rest on a bare 2-pc
  dyad -- and 29.4% is `augmented`, a chord Bach does not write, from a transposition-DEPENDENT
  tie-break. Decisively, the transition matrix REPRODUCES the marginal, so the column carries
  no sequential information; a grammar mined from it would encode the labeller. Express the
  filler as raw root intervals, which need nothing that does not exist.
* **A4 -- harmonic rhythm stays fixed; do not build the axis.** ~1 chord/bar in every genre
  once the labelling artefact is removed; the genre spread collapses 3.2x -> 1.35x AND
  INVERTS (proving the raw spread was note density); no end-of-piece acceleration anywhere.
* **A1 -- the gate was measuring a tautology.** `is_final = 1` is emitted unconditionally --
  1,221 of 1,221 movements, a CERTIFIED invariant (D017), not a detection. Interior coverage
  is 58.7%, and firing is governed by TEXTURE: 26 of the 27 preludes whose bass never reaches
  5x the median have ZERO interior cadences while BWV 846 at 16x gets 44 in 35 bars. Same
  defect class as #0257 one layer down. Restate the gate; repair the corpus writer, not a new
  detector (A009 forbids corpus -> analysis, so a detector beside it could never feed back).
* **A5 -- the circle-device rule.** Rare (1.05-1.07 per 100 bars; 60.6% of movements contain
  none), short (89.7% are 2-3 barlines), mid-piece, entered from a step/third and left to a
  step/third, departing a dominant (2.17x), landing on a predominant (1.94x), NOT on the tonic.
  Withdrawn on confirmation: the chain-end cadence ratio, which rests on 4-5 events.
* **A6 -- ONE grammar, not per-slice.** 50 containments out of 50 over ten slices; between-slice
  sd is a quarter of within-slice. It also CORRECTS section 1.1: "longest run anywhere is 5" is
  true of the WTC-49 only -- the corpus reaches 12 (prelude) and 21 (toccata). The check is now
  mean < 2.0 with a hard ceiling of 4.2, and our 10.71 is outside the entire corpus.
* **A3 -- robust half actionable, one clause held.** P(step|step) 0.474 vs P(fifth|fifth) 0.239;
  0.569 of step->step REVERSES (a neighbour, not a walk) and 0.557 of fifth->fifth likewise,
  which IS the mechanism behind Bach's 1.39-bar chains; prolongation first-class at 0.147. HELD:
  "reserve the fifth for cadences" falls from 1.43x to 1.11x once the cadence-flooded movements
  are dropped, so it waits on A1.

## Steps 2 and 3 -- built

`common/constants_harmonic_grammar.py` (the measured distributions, normative) and
`planner/harmonic_grammar.py` (the authored sampler: class transition, direction rule, two
endpoint anchors). Nothing fitted; the corpus informs an explicit design.

The cut is `device_isa.next_progression`'s shared `_FIFTHS_CYCLE` cursor -- measured at a fifth
on **1.000** of that path's barlines, unbroken across every span boundary. It is GONE. The body's
roots are planned once and sliced per device, the plan-once-slice-per-span shape
`fortspinnung_layout` already used, which removes the shared mutable cursor entirely.

The ear-approved circle pieces are untouched BY CONSTRUCTION: the circle-of-fifths minuet
(@9b97c8c) keeps GAIT_PROGRESSION_CYCLES, the fortspinnung wheel (@828de47) keeps
_WHEEL_STATIONS, and neither reaches the new module. `wtc_prelude` was deliberately left on
STATIONS_SPIN as an unchanged control.

## Measured, 36-piece sweep (6 keys x 3 seeds x 30 bars), BLAS capped

    prelude_fortspinnung   before -> after      Bach     wtc_prelude (control)
    fifth                  0.657 -> 0.138       0.178    0.598
    step                   0.059 -> 0.437       0.381    0.075
    third                  0.065 -> 0.195       0.241    0.103
    same                   0.086 -> 0.224       0.147    0.103
    mean circle chain     10.71  -> 1.14        1.39     2.42
    longest chain            13  -> 3           5        6

## Step 4 -- the falsification test PASSES

Section 4 said: if the root motion moves to Bach's distribution and the register does NOT follow,
section 1.4's mechanism is wrong and must be SAID rather than patched. It followed. Median
per-bar figure register move **4.06 -> 3.17** toward Bach's 2.46, with NO seat change; the
unchanged control sits at 4.50. Six failed register cures are now explained rather than abandoned.

## The follow-on faults, and where I stopped

The sweep went from 0 hard errors to 5. Both follow-ons were diagnosed, not tweaked:

1. **Fixed at source.** The held support ranks a clear candidate above a near one (#0244) and
   ranks voice-leading LAST, over a two-octave window, with NO physical-leap bound -- so it could
   answer a clearance by leaping 25 semitones. `Instrument.physical_max_leap` existed and the
   generator never consulted it (D010: generators prevent). Now filtered, and seeded across the
   span seam from the SpunCarry, because `prev_pos` is per-span state that resets to None exactly
   where the leaps were. That removed one of five.
2. **FILED, not fixed -- #0272.** The remaining four are one shape: bar 19->20, `spun_gesture`
   handing to `spun_parallel`, in four of eighteen pieces. The parallel shadow does not CHOOSE a
   pitch -- it tracks the figure at a locked diatonic sixth -- so it has no voice-leading state at
   all and no candidate set to filter. This is the SECOND follow-on on one change, which
   way_of_working names as a hard stop, and the three honest fixes each move a line, so all three
   are ear-gated. Pre-existing gap, newly exposed: the adjacency and the seam-blindness both
   predate this work; the grammar just puts bar 19's support lower more often.

## Gates

74 targeted checks green (device_isa, device_schedule_model, the four spun textures, the
clearance suite, fortspinnung, prelude_arch, the register trajectory). Two contract tests were
rewritten rather than deleted: the cursor's non-repetition guarantee is now asserted one layer up
(no two adjacent spun spans share a progression) and the develop-break continuity is asserted
against the planned slice.

## Owed

The ear, on all of it. The root-motion mix is a FLOOR, not the goal -- every register cut in this
space passed its metrics and was refused by the ear. Blind A/B, `.note` only, per Step 6.
And #0272 needs a ruling on which of its three options to take.
