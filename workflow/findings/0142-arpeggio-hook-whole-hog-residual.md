---
id: 0142
slug: arpeggio-hook-whole-hog-residual
severity: low
disposition: open
scope: figuration/fortspinnung
rules: []
blocked_by: []
---

# Arpeggio hook genre — whole-hog residual + deferred wide-head faults

The `arpeggio` prelude genre (Reddit-feedback build, 2026-07-07) is merged
WORKING but PARTWAY through the operator-approved "whole hog" variety plan.
It composes 0-error across seeds for its 6 mined Vordersatz hooks and was
ear-approved by the operator through **more rounds** ("vast improvement... the
first 10 bars are memorable and varied"); he then called the session (a
"rabbit hole") and asked to merge + prune.

## What landed (whole-hog stages 1-3)
- Vordersatz→Fortspinnung: a mined real-Bach hook (distinctive rhythm, all 5
  masters) is STATED as a fixed short prefix (`LegTexture.accel_at`), then the
  body SPINS a fast ≤4-note fragment of it (slot-rider window `StepFigure.start`
  forces grain 1/16; `figure_span`/`ride_slots` respect the head's own rhythm
  only for the full statement).
- Sequence (rosalia): the fragment + bass step down together (`ride_slots`
  now takes `follow_from`, on a `descending_step` spin leg).
- More rounds: `_TARGET_SPIN` 3/2→3, decoupled from the statement.
- Parallels fixed AT SOURCE: `ride_slots` seats the fragment on an interval
  IMPERFECT against the bass (`bass_pc`), so no chord boundary is a parallel
  perfect (the imperfect-endpoint invariant).

## Residual (the rest of the whole hog — NOT built)
Design + adversarial plan in the design workflow (see completed.md):
1. **Fragmentation / liquidation** into the single cadence (new liquidate.py).
2. **Ritornello** — hook returns at MORE tour stations (currently home + V only).
3. **Motivic counterpoint (capstone)** — the low voice gets its OWN invertible
   countersubject traded by the bar, replacing the still-held accompaniment
   bass. Design found `src/subject_generator/countersubject.py` (CP-SAT,
   invertibility + rhythmic-complementarity gate) is reusable; wire it into a
   new `fortspinnung/countersubject.py` + drive `dialogue.py`'s follower from it.

## Deferred faults (repro: compose the dropped hooks)
Two mined hooks were dropped from `_HOOK_HEADS` for a clean merge:
- **dona_nobis** (B-minor Mass Gratias): the WIDEST head — one top-range
  overshoot (pitch 90 > ceiling 89) at the pedal climax even after
  `_PEDAL_BUILD_RISE` 6→3, plus one parallel in the LOCK (which rides the
  CLASSIC rider `figure.ride_figure`, lacking the imperfect-seat guard
  `ride_slots` got). To re-admit wide heads: (a) clamp the figure to the
  register ceiling at the climax, and (b) port the imperfect-seat guard to
  `ride_figure`.
- **conquering_hero** (Judas Maccabaeus): operator ear-verdict "doesn't sound
  nice" — its down-a-5th march voices awkwardly on the arpeggio ladder.

## Not run
Full `runtests.cmd` was NOT run before the merge (operator ruling: flag, don't
run the suite). Targeted suites green: fortspinnung/figuration/resolver/forms
(123 passed). Recommend a full `runtests.cmd` pass.
