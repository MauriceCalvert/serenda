---
id: 476
slug: toccata-prelude-3-8-exclusion-rests-on-a-beat-count-the-code-does-not-use
severity: low
disposition: open
scope: data/genres/toccata_prelude.yaml, theory.metre_beats, realizer.spun_leapbass
rules: [E007]
blocked_by: []
assignee: operator
---

# The toccata-prelude's 3/8 exclusion rests on a beat count the code does not use

## Problem

`toccata_prelude.yaml` excludes 3/8 (prelude_break_plan.md B1a) on this reasoning: a 3/8 bar has ONE
beat, so a bass that strikes once per beat strikes once a bar -- a pedal, not a leaping bass; the little
3/8 preludes over a moving bass (BWV 935/938) move it in eighths, which is the interlocked engine's
territory (B1b).

The leaping bass does not count beats that way. `realizer.spun_leapbass._leaping_bass` strikes on
`theory.metre_beats.beat_onsets_in_range`, whose beat is one denominator unit for a SIMPLE metre and a
dotted group only for a compound one (`is_compound_metre`). 3/8 is not compound there, so a 3/8 bar has
THREE beats and the bass would strike three eighths a bar -- exactly the moving eighth bass the ruling
assigned to B1b (since retired by ear, 2026-09-16). A second beat authority disagrees again:
`output.rhythm_split.is_compound` counts 3/8 as compound.

## Repro

Read, no compose needed: `beat_onsets_in_range(start=Fraction(0), end=Fraction(3, 8), metre=(3, 8))`
walks `beat = Fraction(1, 8)` (not compound) and returns the onsets 0, 1/8 and 1/4.

## Impact

The exclusion holds, and nothing crashes; but the ruling's premise is false, so the operator decided on a
texture the code would not produce. Whether a 3/8 toccata with an eighth-note leaping bass is wanted is
an ear question, not a code one. The comment in `toccata_prelude.yaml` now states the disagreement
(2026-09-17) so it is not re-read as fact.

## Fix sketch

Ruling first: audition a 3/8 toccata-prelude (lift the exclusion on a branch, compose a few seeds) and
keep or retire 3/8 on what is heard. Separately, the two beat authorities should agree on 3/8 -- which
one is right is a notation question (`is_compound` feeds the beat split) against a bass-rhythm one.
