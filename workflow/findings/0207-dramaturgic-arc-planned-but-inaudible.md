---
id: 0207
slug: dramaturgic-arc-planned-but-inaudible
severity: high
disposition: open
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
