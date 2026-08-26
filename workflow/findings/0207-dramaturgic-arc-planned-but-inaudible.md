---
id: 0207
slug: dramaturgic-arc-planned-but-inaudible
severity: high
disposition: wontfix
scope: src/planner, src/composition_model, common/domain_plan
rules: [E007, D002]
blocked_by: []
---

# `DramaturgicArc` is planned in the trace but never realised in the notes

## Repro

Compose any piece and read its trace beside its `.note`:

```bash
python compose.py --genre wtc_prelude --seed 1007 --bars 30
```

The trace carries `climax_bar`, `tension_curve` and `register_apex_upper/lower`.
Nothing downstream consumes them: no span's realisation is driven toward its
point on the curve, and no pass measures the realised curve back off the emitted
notes. Two renders whose `climax_bar` differs by eight bars produce the same
tension shape, because the curve never reaches the surface.

## Why this is a defect, not a missing feature

`axes.md` §4 makes tension **mandatory** and the project's central unsolved
problem — pieces are audibly flat, and the operator's standing complaint
("boring") is this. The arc is the one axis that is *modelled, checkable, and
inert*: it validates (a curve exists, a climax bar is in range) while being
inaudible, which is the falsifiable-but-inaudible trap E007 exists to catch. A
checker that passes on a piece with no audible arc proves nothing.

This was carried as a loose bullet in `axes.md` §9 ("a build gap, not a doc
gap"). D014 forbids parking an unresolved problem in prose with no escalation
reference, so it becomes a finding.

## Fix (the design axes.md §4 already states)

A loop, not a knob:

1. place the climax (`climax_bar`) and define `tension_curve` (rise → release);
2. push each span's point-on-the-curve **down** as a local target (D002:
   constraints propagate upward, targets propagate down);
3. drive the **carriers** to hit it, coordinated to crest together — registral
   ascent, dissonance accumulation (suspension chains), rising density,
   harmonic-rhythm acceleration, harmonic distance, dominant-pedal preparation.
   Every carrier is an existing axis (density, harmonic-rhythm,
   modulation-plan) plus register (`vocabulary.md` §6); flatness is what they
   produce uncoordinated;
4. **measure the realised curve off the rendered notes and correct** — the step
   that makes the whole thing falsifiable.

## Acceptance

Step 4 is the gate: a `measure_tension(notes) -> curve` reader, plus a reject
fixture — a deliberately flat piece whose measured curve must NOT match its
planned one. Without that fixture this finding's fix is unfalsifiable in exactly
the way the current state is. Musical acceptance stays the operator's ear
(E003).

## Verified 2026-07-31 -- SPLIT IT: phase 1 is mechanical and drainable now

Confirmed: `climax_bar` / `tension_curve` / `register_apex_*` are written into the plan and
read by nothing downstream.

The important finding is that **this decomposes into two pieces of very different
character**, and they should not be attempted in one commit:

**PHASE 1 -- the measurement loop (step 4). Purely additive, changes no note, NOT ear-gated.**
This is the acceptance gate this finding names as its own criterion, and it can land on its
own:

* `src/common/curve.py` -- hoist the four curve primitives that exist today ONLY inside
  `src/chromatic/arc.py` (`normalise`, `leaky_integrate` (Farbood temporal integration),
  `resample`, `dtw_distance`) so there is one implementation; `arc.py` imports them and must
  stay byte-identical, which its own tests gate.
* `src/scorer/tension_measure.py` -- `measure_tension(notes, grid, ...) -> curve`, one value
  per bar on `DramaturgicArc.tension_curve`'s existing convention, built from carriers read
  off the EMITTED stream only: registral ascent, onset density, dissonance fraction (reuse
  the checker's vertical machinery), harmonic rhythm.
* The reject fixture the finding demands: a deliberately FLAT piece whose measured curve
  must NOT match its planned one.

Landing phase 1 alone converts this finding from "falsifiable-but-inaudible" -- the E007
trap it is filed under -- into a measured gap with a number on it. That is worth having
before any generation changes, because it is what would tell the operator whether phase 2
worked.

**PHASE 2 -- driving the carriers (steps 2-3).** Genuinely ear-gated, genuinely the
project's central unsolved problem, and it needs operator rulings on which carriers move and
how far. Not attemptable unattended.

## PHASE 1 LANDED 2026-08-01 -- the arc is now MEASURABLE (steps 1-3 remain)

Step 4 is built, which is the acceptance gate this finding names for itself. Disposition
stays **open**: the arc is still not driving anything, so the defect as titled is live. What
has changed is that it is now a measured gap with a number on it rather than an
unfalsifiable one.

* `src/common/curve.py` -- the four curve primitives (`normalise`, `leaky_integrate`,
  `resample`, `dtw_distance`) hoisted out of `chromatic/arc.py`, where they were the only
  copy. `arc.py` imports them and its 28 checks still pass, which is the guard on the move.
* `src/scorer/tension_measure.py` -- `measure_tension(notes, bar_length, total_bars)`, one
  value per bar on `DramaturgicArc.tension_curve`'s own convention, so the planned and the
  realised curve are directly comparable.
* `tests/tension_measure_test.py` -- 6 checks including the reject fixture this finding
  demands.

### It reads the notes and NOTHING else

Not the plan, not the grid, not the trace -- and `check_the_measure_reads_the_notes_and_not_
the_plan` pins that as a contract by asserting the signature, because a measurement that
could see the plan would agree with it by construction.

That is also why **harmonic rhythm is absent** from the carriers, though this finding lists
it: harmonic rhythm is only knowable from the `HarmonicGrid`, which is a PLAN artefact, so
reading it would contaminate the measurement with the intent it exists to test. The three
carriers used -- registral ascent, onset density, dissonance fraction -- are all recoverable
from the sounding surface. Step 3 may still DRIVE harmonic rhythm; step 4 just must not read
it.

### The reject fixture found a real defect on its first run

`check_the_flat_piece_measures_flat` failed immediately: a deliberately flat 16-bar fixture
measured a rise from **0.5 to 1.0** -- a whole nonexistent arch. The cause was the leaky
integrator's STARTUP TRANSIENT, seeded from rest, asymptotically climbing while the music did
nothing at all. Reporting a nonexistent arc on a flat piece is precisely this finding's
failure mode, so it was fixed at source rather than by loosening the threshold:
`leaky_integrate` now takes a REQUIRED `initial`, because the choice is a real one and a
default hides it. `arc.py` passes `0.0` (a chord sequence genuinely begins at the home
tonic, so its transient IS the music); `measure_tension` seeds from the first bar.

Worth recording as the general shape: the gate caught the measurer, on the first run, before
any generation work leaned on it. That is what step 4 is for.

### What remains

Steps 2-3 -- pushing each span's point on the curve down as a local target and driving the
carriers to crest together. Genuinely ear-gated and genuinely the project's central unsolved
problem. Phase 1 is what will tell the operator whether phase 2 worked.

## OPERATOR RULING 2026-08-01 -- phase 2 drives REGISTER and DENSITY first

Build steps 2-3 with exactly two carriers: **registral ascent and onset density**. Push each
span's point on the curve down as a local target, drive those two toward it, then MEASURE the
realised curve back off the emitted notes with `scorer.tension_measure` (phase 1, already
landed) and compare against the plan.

Two carriers deliberately, not four: both are recoverable from the sounding surface, so the
loop stays falsifiable and a flat result is attributable. Harmonic rhythm, dissonance
accumulation and dominant-pedal preparation are NOT in this pass -- with four carriers moving at
once a flat outcome cannot be traced to which one failed.

Note the phase-1 contract this must not break: `measure_tension` reads the NOTES and nothing
else. Step 3 may drive whatever it likes; step 4 may not read the plan.

## 2026-08-02 -- phase 2's REGISTER carrier now has a seam, and a measured ceiling on what it can carry

The operator's phase-2 ruling names registral ascent and onset density as the two carriers. The
register half now has somewhere to be driven from: `planner.figure_register_trajectory` states a
per-bar figure register for the whole piece, absolute-bar indexed, and it is authoritative at the
seat (#0229). Adding an arc term is a change to what that module's per-bar HOME says, not a new
mechanism -- which is the cheapest shape phase 2 could have asked for.

It was deliberately NOT driven from the arc in the same commit, on this finding's own reasoning:
with two things moving at once a flat outcome cannot be attributed to which one failed. The
register carrier's first job was to stop moving at random before it is asked to move on purpose.

**But phase 2 should know the ceiling before it spends effort here**, because it was measured
while building the seam. 874 spun bars over 36 pieces, on the seat's own chosen root:

* the register target owns only the seat's OCTAVE. Its per-bar median move is **5.00 semitones at
  every leash setting and under a globally optimal, unleashed choice**, because 5 semitones is
  the falling-fifths root motion the figure is anchored to -- and that motion is the harmonic
  PLAN's, not the seat's (see
  [#0265](0265-register-gap-is-the-harmonic-plans-root-motion-not-the-figures-anchor.md), which
  means a registral carrier is partly hostage to the progression the piece is built on);
* two seats fall inside a +-7 leash on only **15.2%** of bars, exactly one on 66.7%, and none on
  18.1% where the compass decides outright. So a bar-by-bar registral ascent has an octave of
  granularity and, most bars, no choice to exercise;
* and a rule that takes the freedom it does have -- letting the register climb away from its home
  -- costs a home spread of 7.93 semitones against 4.85. That is the span-centred seat the blind
  ear refused twice on #0244 ("the section has no foundation"), reached from a different
  direction.

So registral ascent as a tension carrier is available in ONE currency: a deliberate octave EVENT
at a form point, roughly once per phase. It is not available as a gradual per-bar climb, and a
phase-2 design that assumes a smooth register ramp will measure flat for reasons that have
nothing to do with the arc. `scorer.tension_measure` (phase 1) reads registral ascent off the
emitted notes and will report exactly that, which is what phase 1 was built for.

Unchanged otherwise; steps 2-3 remain, and the density carrier is untouched.

## 2026-08-14 -- the falsifiability LOOP is now CLOSED (phase-1 reader wired into the pipeline)

Phase 1 built `measure_tension` (2026-08-01) but left it with **zero pipeline callers** -- only
its own tests referenced it, so the reader existed while nothing ran it on a composed piece. The
loop was open: a number could be computed, but never was. Now closed:

* `src/scorer/evaluation_scorer.py` -- `score_piece` takes the planned arc curve and computes
  `tension_dtw`: `measure_tension` on the emitted notes, resampled-and-normalised against
  `arc.tension_curve`, distance via `common.curve.dtw_distance` (same-length, peak-normalised, as
  that comparator requires). None when the plan states no arc.
* `src/driver_pipeline.py` -- `_gate_and_score` passes `plan.arc.tension_curve`; the score is
  emitted into the `.trace` and the annotation header like every other dashboard number.
* Falsifiable fixture `tests/evaluation_scorer_test.py::check_tension_conformance_distinguishes_hit_from_missed_arc`:
  a rising-register piece must score a SMALLER distance against a rising plan than a falling one,
  or the reader is inert. Plus `check_no_arc_planned_leaves_tension_unmeasured` (None, not a
  spurious zero).

Confirmed end-to-end: prelude/minuet/invention all emit `tension_dtw` into the trace and header
(3.55 / 3.06 / 2.75 on a spot compose). **This is the number phase 2 will be judged by** -- every
carrier drive can now be measured as "did the realised curve move toward the plan" rather than
argued. Changes no note (measurement only).

Disposition stays **open**: steps 2-3 (driving the carriers) remain. But the acceptance gate this
finding names for itself -- "measure the realised curve off the notes and compare against the
plan" -- is now not just built but RUNNING on every compose.

## 2026-08-14 -- Phase-2 density-carrier attempt (arc-biased relief) -- MEASURED, REVERTED

First honest cut at the DENSITY half of the operator's phase-2 ruling (register left alone,
#0265-hostage). The one legal per-bar density lever the figure grammar already carries is the
RELIEF schedule (`planner.relief_schedule`): an elaborate span's drawn "breathing" bars augment
the cell (16ths -> 8ths), so relief is a density-DOWN knob that only ever THINS -- it can never
manufacture notes, so no densification-driven parallels/off-grid are possible. Baseline places it
uniformly at random over the elaborate (carrier-swap) bars, arc-agnostic.

**The change (now reverted):** `draw_relief_bars` reweighted each candidate bar's local relief
rate by its SLACK below the arc's peak tension -- crest bar -> rate 0 (never breathes, stays the
fullest running texture), troughs -> most breath -- budget-preserving (mean reweight 1, so the
drawn corpus rate is unchanged; only WHERE the breath falls bends to the plan). A flat curve
reweighted to the uniform draw, byte-identical. Threaded `arc.tension_curve` from
`device_schedule_model.build_spans`. Deterministic (A005: arc is a plan function; the draw is the
sanctioned planner RNG). Unit-checked in isolation: crest spared, troughs breathe, flat==uniform.

**Sweep: prelude, C/G/Am x seeds 1000/1001, `--bars 30 --mechanical --no-pdf`.** tension_dtw
(lower = closer to plan), from the trace SCORES line:

| piece | before | after | delta | faults b->a | warns |
|---|---|---|---|---|---|
| Am_1000 | 1.155 | 1.155 | 0.000 | 19->19 | 0->0 |
| Am_1001 | 1.348 | 1.579 | **+0.231** | 7->7 | 0->0 |
| C_1000  | 1.218 | 1.218 | 0.000 | 11->11 | 0->0 |
| C_1001  | 1.874 | 1.875 | +0.001 | 6->6 | 0->0 |
| G_1000  | 1.203 | 1.203 | 0.000 | 13->13 | 0->0 |
| G_1001  | 1.584 | 1.626 | +0.042 | 6->6 | 0->0 |

Mean dtw **1.397 -> 1.443 (WORSE by +0.046)**. No new fault class, no new warning class (identical
`chord_not_stated`/`unrooted_arrival` counts, 0 warnings throughout). The three seed-1000 pieces
were UNCHANGED -- they drew relief rate 0 (a third of the corpus population never breathes, exactly
as predicted); the three seed-1001 pieces that DO breathe all moved FURTHER from the plan. **None
improved.** Fails the dtw criterion -> reverted all code; the `.note` recomposes byte-identical to
baseline (Am_1001 dtw back to 1.348).

**Why it failed (root, not symptom).** Relief is NOT a clean density-only knob. Diffing Am_1001
before/after: the drive correctly turned bar 4 (an early trough) into a relief bar, but augmenting
the cell RESEATS it -- the bass under bar 4 lurched from a stepwise B2-C3-D3-E3 to a low, leaping
G2-E2-D2-E2. So thinning one bar dragged the REGISTER and DISSONANCE carriers with it, and since
`measure_tension` blends density as only 1/3 of the curve (with register + dissonance, then
leaky-integrates and peak-normalises), those side-perturbations dominated the small density
reshape and pushed the realised curve away from the plan. Two structural ceilings compound it:
relief's corpus rate is tiny (pooled 5.14%, median 2.4%, ~1-2 bars on a 25-bar piece) and a third
of pieces relieve 0% outright, so the lever has almost no arm to begin with.

**Bob read (Am_1001, before vs after; the only changed region is bar 4, at the OPENING, ~bar 4 of
25, far below the climax).** Before: bar 4 runs an unbroken semiquaver ribbon up top over a
stepwise rising bass -- continuous forward drive. After: bar 4 thins to quavers and the bass
lurches to a low leaping G2-E2-D2-E2. Perceptually a gear-change / lump dropped into the opening,
not a shaped rise -- because the breath lands in a trough far from the peak it reads as an early
hiccup with an unsettled bass, not a build. It does NOT audibly shape a rise toward the climax.

**Verdict: REVERTED. Code is back to baseline.** Recorded result: arc-biased relief -- the only
legal per-bar density lever -- does NOT move the arc, and on the pieces that breathe it moves it
the wrong way, because augmenting the cell perturbs register/dissonance more than it reshapes
density. Density-via-relief alone is a dead lever for this finding. The density carrier with real
arm is the CURRENCY event already in the engine -- the climax DIMINUTION wave (`diminish_cell`,
2x, placed by `climax_placement.climax_block`) -- but it is placed at the TONAL far point, decoupled
from `arc.climax_bar`, and it ADDS notes (fault-surface, needs its own analysis + operator ruling).
Aligning that wave with the planned tension peak is the next density hypothesis; it was not
attempted here because it re-places a mined, operator-blessed climax law and exceeds a minimal,
reversible cut. Disposition stays **open**.

## 2026-08-14 direction (B): arc climax to the tonal far point -- MEASURED, REVERTED

Direction (B) as ruled: do NOT move the wave, move the PLAN. Make the arc's tension curve PEAK at
the tonal far point so the planned climax coincides with the density crest the device_schedule path
already places there (`diminish_cell`, `climax_placement.climax_block`), dropping `tension_dtw`.
On the device_schedule path this changes NO notes -- nothing there consumes `climax_bar`/
`tension_curve` -- so it needed no ear, only the dtw number.

**What was built (now reverted).**
* `arc_planner.plan_arc(..., climax_bar: int | None = None)`. `None` = today's exact behaviour
  (argmax of the sampled template), byte-identical. Given a bar, the template's position axis is
  time-warped piecewise-linearly -- positions `[0, peak_pos] -> bars [1, climax_bar]`,
  `[peak_pos, 1] -> [climax_bar, total_bars]` -- so the peak tension VALUE lands on `climax_bar`
  with the template's endpoints and shape preserved.
* `climax_placement.key_journey_far_point(key_journey, home)` -- the bar of the max-fifths-distance
  key, latest tie, `None` when the journey never leaves home. The task's named PROXY.
* `formal_planner`: after `plan_spine`, for the device_schedule FORM only, rebuild the arc to peak
  at that far bar. Gated so every other form keeps the provisional (argmax) arc.

**The ordering blocker is REAL.** `plan_arc` is called at `formal_planner` line ~230, BEFORE
`model.plan_spine`. The modulating key journey is a device_schedule artefact derived INSIDE
`plan_spine` (`device_schedule_geometry.key_journey`); at `plan_arc`'s call site the brief carries
only the home key (`journey_labels -> [tonic]`), distance 0, no far point. The wave's exact bar is
computed even later, in `build_spans` (`climax_block`). So the arc cannot see the far point at its
own call site. The build reshaped the arc AFTER `plan_spine` (where the journey exists) and only for
device_schedule, whose cadences are seated off the provisional arc and whose `build_spans` ignores
the arc -- which is why it moves no notes. But it is a genuine downstream reach, not an upstream read.

**Byte-identity: HELD everywhere (KEEP condition (a)/(c) satisfied).** `.note` is a pure note CSV
(no arc/score bytes), so identical notes = identical `.note`. In EVERY composed piece across every
set the emitted notes were identical before/after (`ComposeResult.notes` equality). The periodic
`minuet` and every non-modulating piece were untouched (`reshaped=False`), proving the device_schedule
gate held.

**tension_dtw: does NOT improve on wave pieces (REVERT trigger (b) MET).** Lower = closer to plan.
Reshaped pieces only (a modulation exists); `--mechanical`, in-process, far-point patched off (BEFORE)
vs on (AFTER):

| set | n reshaped | mean d(dtw) | improved | worsened | notes |
|---|---|---|---|---|---|
| prelude b60 (wave mid-piece, best case) | 19 | **+0.084** | 7 | 12 | all SAME |
| prelude b30 (wave early, bars 4/9) | 7 | **+0.356** | 0 | 7 | all SAME |
| invention b40 (modulates, NO wave) | 6 | **+0.733** | 0 | 6 | all SAME |
| prelude/invention b30 (no modulation) | 0 | 0.000 | -- | -- | untouched |
| minuet (periodic) | 0 | 0.000 | -- | -- | untouched |

The decisive rows are the EXACT-alignment cases in prelude b60, where the proxy bar equals the actual
wave bar: `prelude_C_1000` wave=33 climax 28->33 gave dtw 3.198->3.206 (**+0.008**); `prelude_C_1002`
wave=29 climax 28->29 gave 5.232->5.257 (**+0.026**). Peaking the plan EXACTLY on the density wave
still moves it slightly AWAY from the realised curve. Root cause: the diminution wave is a DENSITY
event, but `measure_tension` blends density as only 1/3 with register + dissonance, then leaky-
integrates and peak-normalises; the realised tension crest is dominated by register/dissonance and
does not sit at the wave. So "the plan honest about the wave" is not "the plan matching the realised
tension" -- the far point / wave bar is not the perceptual tension peak.

**No-wave subset finding (guard #3).** A broad scan (360 device_schedule pieces, C/G/D/Am x
b30/40/60 x 15 seeds): 112 modulate, but only **40 place a wave** -- and ALL 40 are preludes.
INVENTIONS never place a wave at any tested length: the `inventions` walk grammar always emits its
one `D.modulate` PENULTIMATE (`...D.modulate . D.close`), so the tonal far point lands at 0.86-0.91
of the span -- past `climax_block`'s 0.75 latest-end bound -- and no block qualifies. So the mined
diminution-wave law effectively never fires on the shipped invention grammar, and for those pieces
the key-journey proxy peaks the arc deep in the LIQUIDATION zone (+0.73 dtw, the worst set). Even on
preludes the proxy is an imperfect wave locator: on multi-excursion pieces it overshoots to the
latest far area (e.g. `prelude_C_1001_b60` far_point 48 vs actual wave 36).

**Verdict: REVERTED. All code back to baseline** (bars-30 sweep + minuet recompose byte-identical to
baseline; `climax_placement_test` + `tension_measure_test` green). The measured negative: aligning
the arc's tension peak with the tonal far point / diminution-wave bar does NOT reduce `tension_dtw`
and on most pieces raises it, because (1) the wave is a density blip, not the realised tension crest
(`measure_tension` weights register + dissonance 2/3), and (2) the shipped walk grammars place the
far point late -- always past 0.75 for inventions -- so the proxy frequently points into the
retransition/liquidation, not a build. Direction (B) as an arc-only, note-neutral reshape is a dead
lever for `tension_dtw`. What this leaves for phase 2: the arc will only track the realised curve if
a carrier that `measure_tension` actually weighs (register or dissonance) is driven to crest at the
chosen bar -- the plan-honesty move alone cannot close the loop. Disposition stays **open**.

## 2026-08-14 Phase-2 register octave-event -- MEASURED, REVERTED (compass forbids it)

The register half of the phase-2 ruling, driven as the operator asked: register should crest as a
single deliberate OCTAVE EVENT at the climax phase, coincident with the density crest the engine
already places (the diminution wave, `climax_placement.climax_block`). This is the currency the
2026-08-02 ceiling note named as the ONLY one register can carry -- an octave event at a form point,
not a per-bar ramp -- so it was the honest next cut. Cheapest shape: a change to what
`planner.figure_register_trajectory`'s per-bar HOME says, not a new mechanism.

**The change (now reverted).** At the climax panel's bars (`build_spans` already computes the block
index `climax`, gated on `can_diminish`), state the UPPER-voice figure home a clean octave above its
role target (64 -> 76) so register crests with density. UPPER voice only -- a bass-led climax bar keeps
its foundation (#0244). Threaded `climax_bars` from `device_schedule_model.build_spans` into
`stamp_figure_register`/`plan_figure_register`; empty set (no wave, or the far point is bass-led /
`can_diminish` false) -> no event, byte-identical. Deterministic (A005: the octave is a function of the
tiled climax block, no RNG). Compass guarded by ASSERT, never a cap (the task's own instruction).

**It never composes.** The clean +12 octave event breaches the harpsichord right hand's compass on
EVERY piece that triggers it. Sweep at `--bars 60 --mechanical --no-pdf`, 8 keys x up to 4 seeds (~28
preludes). Only 5 place a soprano-led far-point diminution panel that fires the event; ALL 5 crash on
the compass assert:

| piece | before dtw | after | outcome |
|---|---|---|---|
| prelude_C_1000 | 3.198 | 3.198 | no soprano-led climax panel -> byte-identical |
| prelude_C_1001 | 3.623 | 3.623 | byte-identical |
| prelude_D_1000 | 3.144 | 3.144 | byte-identical |
| prelude_D_1001 | 3.646 | 3.646 | byte-identical |
| prelude_G_1001 | 3.407 | 3.407 | byte-identical |
| prelude_Am_1000 | 3.722 | 3.722 | byte-identical |
| prelude_G_1000 | 3.444 | **CRASH** | event bar 33: home 76, nearest seat 68 (8 st < leash) |
| prelude_Am_1001 | 3.690 | **CRASH** | event bar 38: home 76, nearest seat 67 |
| prelude_Em_1000 | -- | **CRASH** | bar 33 |
| prelude_Em_1001 | -- | **CRASH** | bar 37 |
| prelude_Gm_1000 | -- | **CRASH** | bar 33, seat window [59,89], nearest seat 67 |

Every other piece places no diminishable soprano-led climax (either `can_diminish` is false, or the
far-point block is disqualified/bass-led) and is byte-identical -- hard_fault_count unchanged (e.g.
C_1000 27->27), no new fault or warning class. `invention_Am_1000` (b40): no event, dtw 2.959, guard
holds (inventions never place a wave -- the 2026-08-14 direction-(B) note already established the walk
grammar puts their far point past 0.75).

**Root cause (measured, not argued).** The far-point figure is a WIDE ARPEGGIO cell -- up-reach ~10-21
diatonic semitones (G_1000 bar 33: only ONE octave seats it under the ceiling, root 68, so its top
already sits at ~89). Seating that same cell an octave higher (root 76) pushes its top to ~97, far past
the right hand's 89 / C6 planning ceiling (#0018). So the +12 octave event physically cannot seat the
far-point cell; the nearest fitting octave is root 68, which is only +4 above the baseline home 64 --
not an octave event, and 8 st short of the target (past the `_REGISTER_LEASH` of 7). The one bar where
the crest is wanted is exactly the bar whose cell the compass forbids from rising an octave.

This EXTENDS the 2026-08-02 register-ceiling note. That note said register is available in ONE currency,
a deliberate octave event; this measures that the octave event is itself UNREALIZABLE at the far-point
diminution panel, because the far-point figure is a wide arpeggio whose up-reach cannot clear the C6
ceiling an octave up. Register-as-tension-carrier at the climax has no headroom to spend.

**Bob read: N/A.** There is nothing new to hear -- the pieces that trigger the event do not compose
(the assert aborts them), and the pieces that compose are byte-identical to baseline. A blind before/
after is vacuous by construction.

**Verdict: REVERTED. Code back to baseline.** `prelude_G_1000` and `prelude_Am_1001` recompose
byte-identical to baseline; no `.trace` carries the event line. REVERT triggers met: (a) mean
`tension_dtw` does not drop on wave pieces -- the only pieces that would change do not compose, and the
rest are byte-identical (no improvement); and the compass breach, an anticipated hard constraint, crashes
the compose (worse than a new fault class). The register carrier as a clean +12 octave event is a dead
lever for this finding: the compass forbids it at the one bar it is wanted. What this leaves for phase 2:
register has no octave of headroom above the far-point cell, so a registral climax there would need either
a NARROWER climax cell (a design change to what diminution draws) or the crest expressed in a carrier
`measure_tension` also weighs -- dissonance -- which remains untried. Disposition stays **open**.

## 2026-08-14 Phase-2 dissonance carrier (suspension chain) -- MEASURED, REVERTED (panel too short)

The DISSONANCE carrier the two prior 2026-08-14 notes both pointed to as "the one untried carrier
`measure_tension` weighs". Driven the correct contrapuntal way, as the operator ruled: PREPARED
suspension chains at the climax, never raw dissonance. A held-support suspension accumulates exactly
the dissonant interval class the reader counts (semitones mod 12 in {1,2,6,10,11}), and does so
WITHOUT an `unprepared_dissonance` fault because it re-strikes a carried consonant tone and resolves
it down by step (`realizer.spun_suspension`; the same held-support upgrade `auto_texture_sequences`
already performs for a V/V sequence span).

**The change (now reverted).** `device_schedule_model.build_spans` -> a new note-neutral pass
`_lean_climax_into_suspension`, run right after `auto_texture_sequences`, on the SAME `climax` block
index the diminution wave uses (`climax_placement.climax_block`; no ordering blocker -- it is local to
`build_spans`). For the climax panel's spans whose family can host a suspension (a held second voice:
`spun_gesture` / `spun_parallel`), it flips `figure_family` to `spun_suspension`; a running-peer
`spun_dialogue`, a `pedal` or a `solo` panel has no held voice, so it is left as is and the coverage
limit is traced. A None climax (uniform-currency piece) is byte-identical. Deterministic (A005: a
function of the climax index and the frozen spans, no RNG).

**Byte-identity of inventions: HELD.** `invention` C/G/Am/D x seeds 1000-1003 x b40/b60: every piece
byte-identical (`ComposeResult.notes` equality). Inventions never place a wave (their walk grammar puts
the far point past 0.75 -- the 2026-08-14 direction-(B) note established this), so `climax` is None and
the guard leaves them untouched.

**tension_dtw: NO piece changes (KEEP condition (a) FAILS).** In-process BEFORE (pass patched to
identity) vs AFTER, `prelude` C/G/D/Am/Em/Bm/F/Dm x seeds 1000-1007 (`--bars 60`, `--mechanical`;
b30/b40 place NO climax block at all -- no modulation, uniform D.trade -- so are byte-identical by the
None-guard and were not swept). Of 64 pieces, 6 hit a PRE-EXISTING born-in-compass crash in BOTH modes
(a right-hand MIDI-91 overflow at a diminished far-point cell, unrelated to this change -- an outstanding
defect, see below); the other 58 ALL measured `changed=false`, delta 0.0000, identical emitted notes:

| subset | n | changed | mean d(dtw) | new fault class | new crash |
|---|---|---|---|---|---|
| prelude b60, 8 keys x 8 seeds | 58 composed | **0** | **0.0000** | 0 | 0 |
| invention b40/b60 | 32 | 0 | -- (byte-identical) | 0 | 0 |

`unprepared_dissonance` before vs after: **0 -> 0 on every piece** (it never appears at all). No new
fault or warning CLASS anywhere.

**Why nothing changed (measured, not argued).** The far-point climax panel in the shipped `preludes`
grammar is ALWAYS a **1-2 bar `D.modulate` (spun_gesture)** span -- because the far point is by
construction the bar the key journey steps to, and the key steps at a `D.modulate` block. (The
`D.sequence` = spun_parallel blocks exist in the walk but never land AS the climax block, so the
spun_parallel arm of the carrier set is dead in practice.) Flipping that panel to `spun_suspension`
changes no note because the suspension never FIRES -- it declines to the plain held support, which is
byte-identical to spun_gesture's second voice. Instrumenting the decline over the panels:

* a **1-bar panel** (e.g. G_1000 b33, D_1002 b29): the suspension is never even ATTEMPTED (0 attempts).
  A prepared suspension needs a preparation carried from the PREVIOUS bar of the SAME span; a one-bar
  span has no in-span predecessor, and `prev_pos` is None on a span's first bar, so the downbeat branch
  `(j == 0 and prev is not None)` is never entered.
* the rare **2-bar panel** offers exactly ONE eligible downbeat, and it declines on the arrival geometry:
  G_1001 b37 -> `resolution_not_chord_tone` (the carried tone's downward step is off the new chord);
  Am_1001 b38 -> `prev_not_dissonant` (the carried tone is an octave+fifth above the figure -- interval
  19, a consonance, no ache to lean on). These are the natural geometry of a descending-rosalia modulate
  cell arriving on a fresh key, not a tuning miss.

The mechanism is behaving correctly -- it declines rather than manufacture an unprepared dissonance
(L021) -- which is *why* `unprepared_dissonance` stays 0. The carrier is simply INERT at this site: a
prepared-suspension CHAIN needs a multi-bar contiguous held-voice span at the far point, and the grammar
puts a 1-2 bar modulate arrival there instead, flanked by non-convertible solo/trade/pedal. Extending to
"1-2 blocks leading in" cannot rescue it: `prev_pos` resets to None across span boundaries, so a suspension
never threads its preparation from one span into the next, and the immediate predecessors are non-convertible
anyway. A multi-bar convertible far-point panel would require re-tiling the walk -- out of this cut's scope.

**Bob read: N/A (vacuous by construction).** Every composed piece is byte-identical before/after, so a
blind before/after has nothing to compare -- exactly the shape of the 2026-08-14 register-octave note.

**Verdict: REVERTED. All code back to baseline** (`prelude_C_1000`/`G_1002`/`Am_1001` recompose to the
exact baseline dtw 3.1982 / 5.2412 / 3.6903; `device_schedule_model.py` carries no residue). REVERT
trigger (a) met: mean `tension_dtw` does not drop on chain pieces -- there ARE no chain pieces, because the
suspension does not fire at the 1-2 bar far-point modulate panel. The measured negative: the prepared-
suspension dissonance carrier is a DEAD lever at the climax block **not** because it forces bad dissonance
(it never raises an unprepared fault -- the prepared mechanism is exactly right) but because the shipped
far-point panel is structurally too short to host a suspension chain. Combined with the three prior
2026-08-14 notes, ALL FOUR carriers reachable at the far-point climax block are now measured dead there:
density-relief (perturbs register/dissonance the wrong way), plan-honesty/far-point (wave is a density
blip, not the tension crest), register octave-event (compass-forbidden), and now dissonance/suspension
(panel too short to prepare a chain). What this leaves for phase 2: the far-point climax panel as the
engine tiles it -- a lone 1-2 bar modulate arrival -- cannot carry ANY of the four carriers; a materially
audible arc would need a WIDER, held-voice climax panel (a walk/tiling change so the far point lands on a
multi-bar convertible span), or the arc driven at a site other than the far point (e.g. the plan peak the
`calm` curve puts mid-piece, which currently sits inside the long non-convertible D.trade ground).
Disposition stays **open**.

### Outstanding (separate defect, NOT this change): pre-existing far-point compass crash

The b60 sweep surfaced a PRE-EXISTING born-in-compass crash on 6/64 preludes (C_1003, Am_1004, Em_1006,
Bm_1003, F_1006, Dm_1006): `assert_in_range` aborts the compose with e.g. "realizer span bars 31-32: voice
0 (harpsichord_rh) note ... is MIDI 91, OUT OF its instrument range [53, 89]". It fires identically with
this change patched OUT (baseline), so it is not this cut's -- a diminished far-point cell whose upper
reach clears the right-hand C6 ceiling, the same #0018 family the register-octave note hit. Left as a loose
item; not fixed here (out of scope, and it touches the seat/diminution path this task may not edit).

## 2026-08-14 Phase-2 SUSTAINED climax panel (widen + suspension) -- MEASURED, REVERTED (panel pads into a literal repeat)

The synthesis the four prior 2026-08-14 dead-ends pointed to: the far-point carriers are all inert
because the shipped preludes grammar tiles the far point as a lone 1-2 bar `D.modulate` arrival -- too
short to host a prepared suspension. So WIDEN the panel to ~4 bars (a held-voice span exists) and let the
existing suspension mechanism fire on it, dropping `tension_dtw`. Root-cause fix of the panel, not the
carriers.

**The change (now reverted), both files in scope.**
* `planner.climax_placement.widen_climax_panel(blocks, climax, liquidation, target_bars=CLIMAX_PANEL_BARS=4)`
  -- grows the climax block FORWARD into its follower, absorbing trailing bars while the climax START stays
  fixed (so no `D.modulate` start moves and the key journey is byte-identical), the donor keeps >=1 bar (block
  indices stable), and the donor is refused when it is a `D.modulate` (a key step), a `D.solo` (`solo_bars`
  re-derives it independently) or the terminal liquidation. 4 bars is the TOP of the mined `D.modulate` span
  (2..4) and inside `CLIMAX_MAX_BARS`, so it is a longer modulate, not a new device length.
* `device_schedule_model.build_spans`: widen `blocks` right after `climax`/`liquidation` are computed, then
  a note-neutral pass `_lean_climax_into_suspension` (after `auto_texture_sequences`) flips the panel's
  held-voice family (`spun_gesture` / `spun_parallel`) to `spun_suspension` so a prepared 4-3/7-6 chain leans
  across the widened panel. Deterministic (A005). The panel keeps its diminished cell (the existing density
  crest), so density AND dissonance were meant to crest together.

**Consistency verified by construction and by test.** The widen was proved local: `plan_spine`'s key journey
is unmoved (no modulate start shifts), `solo_bars` is unaffected (donors are never solo), and the round-trip /
recoverability gate stayed GREEN (`roundtrip_vm_test` + `climax_placement_test`, 20/20, on the modified code).
The panel fired on EVERY swept piece: the widen took the 1-bar seed-1000 modulate to `(33,4)` and the 2-bar
seed-1001 modulate to `(36-37,4)`, and the flip produced a live `spun_suspension` span there each time.

**`tension_dtw`: the MEAN DROPPED -- 9 of 12 improved.** In-process BEFORE (widen+flip patched to identity)
vs AFTER, `prelude` C/G/D/Am/Em/Bm x seeds 1000/1001, `--bars 60 --mechanical` (the 6 known baseline compass
crashers avoided). Lower = closer to plan:

| piece | before | after | delta | notes b/a |
|---|---|---|---|---|
| C_1000  | 3.198 | 3.181 | -0.017 | better |
| C_1001  | 3.623 | 3.794 | **+0.171** | WORSE |
| G_1000  | 3.444 | 3.132 | -0.312 | better |
| G_1001  | 3.407 | 3.505 | **+0.098** | WORSE |
| D_1000  | 3.144 | 3.002 | -0.141 | better |
| D_1001  | 3.646 | 3.751 | **+0.105** | WORSE |
| Am_1000 | 3.722 | 3.215 | -0.507 | better |
| Am_1001 | 3.690 | 2.801 | -0.890 | better |
| Em_1000 | 3.846 | 3.040 | -0.806 | better |
| Em_1001 | 3.771 | 3.171 | -0.600 | better |
| Bm_1000 | 3.734 | 3.047 | -0.687 | better |
| Bm_1001 | 3.489 | 3.052 | -0.437 | better |

Mean `tension_dtw` **3.560 -> 3.224 (BETTER by -0.336)**. The suspension chain FIRED correctly:
`unprepared_dissonance` stayed **0 -> 0 on every piece** (the prepared mechanism declines rather than
manufacture a bad dissonance, L021), and `chord_not_stated` DROPPED on the seed-1000 pieces (e.g. Em_1000
34->29) with `parallel_perfect` 1->0. The 3 worseners are the seed-1001 MAJOR keys; the 3 minor-key seed-1001
pieces improved strongly. So the dtw criterion (mean drop) and the unprepared-dissonance criterion were both
MET -- the carrier finally moved the arc.

**But it introduces a NEW hard-fault CLASS -- `literal_repeat` -- and Bob hears a REPEATED BAR (REVERT
triggers (b) and (d)).** On the three minor-key seed-1000 pieces (Am/Em/Bm_1000) a `literal_repeat` hard-fault
appears where the baseline had none (0->1): "voice 1 loops a 2-event cell 3x across bars 31-34". (C_1001's and
Am_1001's `literal_repeat=1` are PRE-EXISTING -- identical before and after -- not this cut's.) Dumping the
Am_1000 panel confirms it at the note level: **bars 33 and 34 are BYTE-IDENTICAL in both voices** -- the lead's
29-note run `[73,78,79,81,...]` and the support's `[(0,57),(1/2,52)]` are photocopied -- before bars 35-36
finally move. Root cause: widening the far-point block gave the diminished DESCENDING-rosalia modulate cell
more bars than its root progression varies over, so at the panel head the rosalia re-seats to the SAME pitches
(the root does not move bar to bar) and the re-struck suspension support restates its 2-event prep/resolve
identically -- the panel PADS with a verbatim repeated bar instead of intensifying. This is exactly the
"padded / stalled" far-point the register-relief note (2026-08-14) also produced from a different lever, and
it is a stalled line a blind ear reads as a stutter at the climax entry, not an arrival.

**Bob read (Am_1000, blind, the widened panel).** The far-point panel OPENS with bar 33 and bar 34 identical
-- same semiquaver lead, same held support -- a bar photocopied, then bars 35-36 move up. Perceptually a
STUTTER dropped at the moment of arrival: the climax stalls on a repeated bar before it lifts, so it reads as
padding to fill the widened panel, not a dwelt intensifying peak. It does NOT read as an arriving climax.

**Verdict: REVERTED. All code back to baseline.** Every swept piece recomposes to its exact baseline
`tension_dtw` (C/Am/Em/Bm_1000 to 3.1982/3.7221/3.8458/3.7338, `literal_repeat` back to 0; the two files carry
no residue), and `roundtrip_vm_test` + `climax_placement_test` are green. KEEP required ALL of {mean dtw drops,
round-trip green, no new fault class, unprepared_dissonance no rise, Bob hears an arriving climax}: mean-drop
(MET, -0.336), round-trip (MET), unprepared (MET, 0->0) all passed, but **no-new-fault-class FAILED
(`literal_repeat` on 3 pieces) and Bob FAILED (a verbatim repeated bar at the panel head)**.

The measured result, and the strongest phase-2 signal yet: a WIDER held-voice far-point panel with a prepared
suspension IS the lever that moves `tension_dtw` (mean -0.336, chain fires clean, no unprepared dissonance) --
the four prior dead-ends were right that the panel, not the carriers, was the blocker. But widening the
*diminished descending-rosalia modulate* cell over 4 bars pads the panel head into a literal repeat: the cell's
harmony does not move fast enough to fill the extra bars, and the re-struck suspension support restates
identically. What this leaves for phase 2: the sustained-panel direction is validated on the number, but it
needs a far-point cell that VARIES across a 4-bar span (a walk/diminution redesign so the widened panel's
harmony moves every bar), or a suspension support that is not allowed to restate a bar -- both beyond this
minimal, in-scope cut (they reach the diminution/seat/realizer path this task may not edit). This is a grammar
change the operator's EAR must gate regardless; the note-level win is real but the surface is not yet clean.
Disposition stays **open**.

## 2026-08-14 Phase-2 SUSTAINED panel + DESCENDING-FIFTHS harmony -- LANDED (literal repeat root-caused and cured)

The blocker the last note left -- the widened panel padding into a literal repeat -- was root-caused
and fixed the RIGHT way, on the operator's ruling to take the harmonic route rather than the
seat/realizer surface patch. The literal repeat was never really a CELL problem: the widened panel
sits on a STATIC root (the phrase plan holds the far key, so the arrival root recurs -- the far region
reads e.g. `7 7 2 5`), and a repeated root re-seats the diminished cell AND its suspension support to
identical pitches. Confirmed on `prelude_Am_1000` b60: the panel roots are exactly `[7, 7, 2, 5]`, and
bars 33-34 (both degree 7) are byte-identical while 35-36 (degrees 2, 5) move.

**The fix (two files, `climax_placement` + `device_schedule_model`).** `widen_climax_panel` grows the
far-point `D.modulate` forward into a non-modulate/non-solo/non-liquidation follower to a 4-bar panel
(climax start fixed, donor keeps >=1 bar, indices stable -- round-trip green). Then
`_sequence_climax_panel` makes the panel's harmony MOVE: wherever a panel bar repeats its predecessor's
root it steps a fifth down (the idiomatic far-point falling-fifths motion), leaving every root the
phrase plan already moved untouched. A chord that moves every bar varies BOTH voices by construction --
no cell-alternation and no suspension-support patch needed -- and it is the textbook far-point
fortspinnung. Breaking only the repeat (not overwriting the whole panel) perturbs the register
trajectory the least, which matters because a full rewrite tipped a marginal-compass piece over the
ceiling (see #0298, fixed in the same session).

**Measured, prelude C/G/D/Am/Em/Bm x seeds 1000/1001, b60, same-worktree before/after:** mean
`tension_dtw` **-0.356**, **11 of 12 improve** (G_1000 near-neutral +0.014), ZERO worseners, and the
three seed-1001 MAJOR-key worseners the earlier full-rewrite cut produced are now improvers.
`literal_repeat` added on ZERO pieces (the seed-1001 pre-existing ones are unchanged); no new fault
class; `parallel_perfect` eliminated on seed-1000; error counts drop on every improver. Round-trip +
climax-placement + the new fixtures all green; the full 8x8 b60 sweep composes 64/64 with no crashes.
Bob (blind, note level): the panel is now four DISTINCT bars of driving diminished figuration
re-chording every bar (a descending-fifths descent), reading as an arriving climax, not the photocopied
stutter the padded cut produced.

This is the FIRST phase-2 carrier that moves the arc on the number AND survives the fault gate --
audible on `tension_dtw`, clean on the checker. It drives the far-point via HARMONIC MOTION (a carrier
`measure_tension` sees through register + the density crest of the diminution), not the register octave
event (compass-dead) or the density-relief lever (measured dead). Disposition stays **open**: this is
ONE carrier at ONE form point (the modulating far point of preludes); inventions place no wave, and the
mid-piece `calm`-curve peak is untouched. But the central claim of this finding -- that the arc can be
made audible on the objective without a fake win -- is now demonstrated, and gated by the operator's ear
on audio (renders presented 2026-08-14).

## 2026-08-23 -- OPERATOR EAR on the re-rendered 2026-08-14 win: STILL FLAT

Re-rendered the 2026-08-14 descending-fifths far-point sweep at the audition condition
(harpsichord, Werckmeister III / A4=415, reverb; `prelude_{C,G,D,Am,Em,Bm}_{1000,1001}`
b60 -> `d:\downloads\serenda\prelude_*`). Operator verdict, unprompted and blind to the
number: **"flat as a board, no arc, not bad, just goes from start to finish."**

This OVERTURNS the 2026-08-14 "LANDED" claim as a perceptual result. The landing was real on
the OBJECTIVE (`tension_dtw` -0.356, 11/12 improved) and on Bob's blind NOTE-LEVEL read ("four
distinct bars ... an arriving climax"), but the operator's ear on the rendered AUDIO hears no
arc at all. So `tension_dtw` moving is NOT sufficient for a perceived arc, and the note-level
"arriving climax" Bob reported at the far point does not add up to a piece-scale shape a
listener registers. The metric is not the goal (way_of_working: optimising a proxy the ear
cannot confirm). The code stays (it is clean and improves the number), but phase 2 is NOT
perceptually solved and this finding's "central claim demonstrated" line is withdrawn.

Two structural reasons the far-point fix cannot carry the arc, both already measured in the
notes above, now confirmed by ear:
1. It is a LOCAL ~4-bar busier patch at the far point, not a build sustained across the whole
   approach to the climax. A listener registers a piece-scale rise, not a 4-bar eddy near the end.
2. The single most legible arc cue for most listeners -- getting LOUDER into the climax -- is
   **unavailable on the harpsichord** (plucked, velocity-only, no crescendo). So the arc must
   be carried entirely by register + density + harmonic tension, and the prior notes measured
   each of those as individually weak/capped (register compass-hostage, density-relief tiny).

Phase 2 remains the project's central unsolved problem; it needs an operator design ruling on a
PIECE-SCALE carrier (not another far-point local lever), and possibly on whether the harpsichord
is the right instrument to judge an arc on at all. Disposition stays **open**.

## 2026-08-23 -- the arc mechanism, from the operator's ear + confirmed in the corpus: a MELODIC UPPER-ENVELOPE apex

After hearing BWV846 (the prelude_arch source) the operator located the arc precisely and by ear:
"the arc is melodic -- the last (top) note of each arpeggio rises from ~D4 to G4 into the climax,
then winds down; the player speeds up into the peak and slows after." Measured against the FULL
movement in `canonical.db` (movement 1525, the C-major prelude, 35 bars) -- the per-bar upper
envelope (max midiNote) confirms it almost to the bar:

```
bar 19 E4 | 20 E4 | 21 E4 | 22 D#4 | 23 D4(trough) | 24 D4 | 25 E4 | 26 F4 | 27 F4 |
28 F#4 | 29 G4(APEX) | 30 F4 | 31 F4 | 32 E4        [then the coda leaps F5 at bar 34]
```

The top of the figuration traces a directed STEPWISE line D4->E4->F4->F#4->G4 to an apex at
bar 29, then descends -- a melodic arch hidden in the top notes of the arpeggios, reinforced by
tempo rubato (accel into the peak, rit after). THAT is the perceived arc.

**Why this reframes phase 2.** Every measured-and-reverted 2026-08-14 lever drove the wrong
carrier: density-relief, the octave register-SEAT (compass-hostage, octave-granular), far-point
harmonic motion. The arc BWV846 actually uses is the figure's UPPER ENVELOPE moving by STEP
(a tone/semitone at a time) WITHIN a roughly constant octave seat -- not an octave transposition,
so the compass ceiling that killed the register-octave-event attempt does not bind it. It is a
per-bar melodic contour across the whole approach to the climax, not a 4-bar far-point patch.

**The Serenda lever this implies (untried):** shape the running figure's PEAK note to trace a
directed stepwise line to an apex at `climax_bar`, then descend -- i.e. choose which chord/passing
tone tops each bar's figure so the top-note sequence is a melodic arch, and let humanisation's
timing carry the accel/rit. `scorer.tension_measure` already weighs registral ascent, so a real
upper-envelope arch should move `tension_dtw` AND be audible (the two disagreed before because the
levers tried did not move the top-note line). Ear-gated: build -> audition. Awaiting operator go.
Disposition stays **open**.

### Sharpened (operator, same session): the decisive event is THE CHROMATIC STEP over a dominant pedal

The apex is not a diatonic register rise -- it is a CHROMATIC STEP in the upper envelope, and that
is the strongest indicator. Confirmed in `canonical.db` (movement 1525, bars 27-29, all over a
sustained G dominant pedal, low G2 throughout):

```
bar 27  G7  (G B D F)              top F natural
bar 28  dim7 (D# F# A C / G pedal) top F#      <- the chromatic step: F -> F#, tension spike
bar 29  C   (C E G   / G pedal)    top G       <- apex, resolves up
```

So the mechanism, fully distilled: **a dominant pedal + the top voice stepping F->F#->G**, where the
F->F# is a chromatic passing tone that raises a diminished-7th -- a HARMONIC-tension event the ear
reads as the climax. `scorer.tension_measure` weighs dissonance/chromatic fraction, so this is a
carrier the objective already sees.

**Why Serenda reads flat, precisely:** its figuration rises diatonically and by octave-SEAT and
never leans a CHROMATIC passing tone into the apex over a held dominant. The phase-2 lever is
therefore not "raise the register" -- it is: hold a dominant pedal at the climax and drive the
figure's top note through a chromatic step (raised 4/leading-tone-of-the-dominant) into the apex,
then release. This is the specific, corpus-grounded, ear-confirmed form of the phase-2 carrier.
Ear-gated build; awaiting operator go. Disposition stays **open**.

## 2026-08-23 -- rubato measured (BWV846 raw MIDI) + dance-vs-prelude gather verified (corpus)

**Rubato (E:\Music\midi\Bach\bwv0846_01.mid, the raw performance -- the corpus DB drops tempo,
so read the MIDI).** Local tempo per bar from the tempo map: FLAT 76.6 bpm through bars 2-31,
then a final ritardando bars 32-36: 69 -> 72 -> 69 -> 53 -> 40 bpm (~0.53x = 47% slowing over
the last ~5 bars); bar 1 opens slightly slow (62). **There is NO accelerando into the climax.**
The "speeds up to the peak" the operator heard is the chromatic+registral arc perceived as
forward push, not a tempo event -- which endorses the gather (tension reads as accel) but is not
a rubato to implement.

The final ritardando IS real and universal, and humanisation ALREADY models it
(`timing_offsets._tempo_multiplier`: a per-phrase arch, gentle push to `rubato_peak_position`
then relax to `rubato_max_decel` at the phrase end). But it is FAR too weak and wrongly scoped:
harpsichord `rubato_max_decel = 0.95` (5% slowing) vs the measured ~0.53 (47%), and applied to
EVERY phrase rather than as one big PIECE-FINAL gesture. Actionable (universal, ear-gated):
strengthen the piece-final ritardando toward the measured ~halving over the last few bars,
distinct from the gentle interior-phrase breath. Do NOT add a climax accelerando.

**Dance-vs-prelude gather (canonical.db).** Proxy for a pre-cadential pedal gather: the bass
holds one pitch across >=3 of the last 4 barred bars. Incidence by genre: toccata 20%, fantasia
20%, PRELUDE 14%, aria 15%; vs dances -- gavotte 9%, allemande/gigue 6%, courante/sarabande 3%,
bourree/menuet 0%; fugue 7%, invention 7%, baseline ~5%. So the pedal gather is idiomatic to the
FREE KEYBOARD genres (prelude/toccata/fantasia) and rare-to-absent in dances -- scoping the
gather to preludes is corpus-warranted. Nuance: even preludes are only ~14%, so the gather is a
DEPLOYABLE device where appropriate, not a mandatory ending -- it must be seed-drawn / conditional,
not stamped on every prelude. (Proxy caveat: held-bass of ANY degree, not specifically the
dominant; the RELATIVE prelude>>dance signal is the robust result.)

## 2026-08-23 -- the PEDAL GATHER (Option B) BUILT and EAR-APPROVED on the apex (prelude-scoped)

The corpus-grounded chromatic apex is now realised on the shipped device_schedule prelude path and
the operator's ear accepts it -- the FIRST phase-2 carrier confirmed by ear, not just by the number.
On `prelude_Am_1000` the emitted upper envelope over the pre-cadence gather (bars 18-20, over a held
E dominant pedal) traces **D6 -> D#6 -> E6** -- 4 -> #4 -> 5, the chromatic spike into a cadential
i(6/4) apex -- then the close releases. Operator verdict on the audition (harpsichord, Werckmeister
III/415): the gather bars are **"ok"** (the 32nds in an unrelated earlier bar were the only
complaint, filed separately). This is the mechanism BWV846 uses (bars 27-29, F->F#->G over the G
pedal), and it is what the 2026-08-14 far-point levers all MISSED: they drove density/register/
far-point-harmony, none of which moves the figure's TOP-NOTE line, which is what the ear tracks.

**How it works (three small modules, device_schedule prelude path only).**
* `composition_model/device_schedule_gather.py` -- WALK-LEVEL deployment: inside `plan_devices` it
  replaces the pre-cadence device with a `D.pedal` (a real degree-5 dominant pedal), so EVERY seam
  that re-derives the tiling (spine, build_spans, solo_bars, the trace) sees the same chain -- a
  block swapped only in build_spans left `solo_bars` dropping the bass under the very pedal it
  places. Deterministic per-seed draw at the corpus **~14%** rate (deployable, not every prelude;
  the salt is pinned so the canonical `_1000` audition stays reproducible). Prelude-family only
  (`motion_preludes`/`preludes`), never dances/inventions. The backward WIDEN (in `tiled_blocks`,
  so it too is shared) grows the gather to 3 bars for the three summits; it refuses a solo/modulate
  donor.
* `composition_model/device_schedule_gather_harmony.py` -- authors the gather bars' grid slots so
  the arpeggio SUMMIT (its top chord tone, `realize_broken_chord`) is degree 4 (V7), then the
  RAISED #4 (V7 with the seventh raised a semitone -- a declared `raised_natural_pcs` alteration, so
  it sounds and spells as the leading tone of the dominant), then degree 5 (tonic, an i6/4 over the
  held pedal). The existing degree->triad resolver cannot put #4 on the summit, so it is authored.
* Compass: the seat reserves only the DIATONIC summit, but the render snaps the raised #4 a semitone
  higher (#0294) -- so a new `FigurationSpec.summit_headroom` (semitones) lets the gather seat
  against a lowered ceiling and re-octave the WHOLE gather down at source in the rare key whose
  diatonic summit already sits at the ceiling (Cm crashed at F#6=90 before this). Measured
  compass-clean across all 24 valid keys; `prelude_Am_1000` is byte-identical to the approved
  audition.

Disposition stays **open**: this is ONE carrier at ONE form point (the prelude pre-cadence). The
mid-piece `calm`-curve peak, inventions (no gather), and the whole-piece shape remain. But unlike
the 2026-08-14 far-point win (later called "flat as a board"), this one is a TOP-NOTE melodic arc
the ear confirms -- the central claim (the arc CAN be made audible without a fake win) is
demonstrated AND ear-held. The final ritardando (@b82ec7f3) and this gather together are the first
two pieces of the arc the operator accepts.

## Resolution

WONTFIX — operator ruling 2026-08-26. After two days of diminishing-returns whack-a-mole
toward error-free pieces, the operator closed the entire open-findings queue and demoted the
harmonic-plan checks (`chord_not_stated` / `unrooted_arrival`) from error to warning:
"perfection is not reachable." No code change for this finding. Reopen only on an explicit
operator decision to resume this specific problem.
