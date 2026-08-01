---
id: 0232
slug: detect-guesses-the-home-key-instead-of-reading-the-anchored-one
severity: high
disposition: open
scope: src/analysis/device/device_probe.py, src/analysis/device
rules: [D003, A007]
blocked_by: []
---

# The DETECT path GUESSES the home key, disagreeing with the corpus's anchored one on 22% of a slice

## Repro

Over `--work-genre prelude-and-fugue --ordinals 1` (77 movements), compare
`device_probe.guess_key` (Krumhansl-Schmuckler over the notes) with `tKeyArea`'s
`method='anchored'` home key, which the corpus takes from the CATALOGUE per the 2026-07-22
ruling:

> **They disagree on 17 of 77 movements (22%).**

Almost every disagreement is MODE -- `G major` vs `G minor`, `A# major` vs `A# minor`,
`E major` vs `E minor` -- plus a few tonic misses (`D major` vs `B minor`, `G major` vs
`C minor`).

## Why this is HIGH: it poisons every device label, not one

**Every degree token in the decorated text is spelled against that tonic.** A wrong home key
does not mislabel one device -- it shifts `D.sequence.up`/`.down`, `D.close` and every figure
label on that movement, and it is invisible because the labels stay internally consistent.

Measured on the newly built `D.modulate` (#0231), where the effect is quantifiable: those 17
movements produce **122 of the 204 emitted bars -- 60% of the output from 22% of the
movements** -- because reading a minor movement as major makes its true tonic chord look like a
tonicisation of the parallel minor. Restricted to the 60 movements where the two agree:

| | all 77 | 60 clean-home |
|---|---|---|
| precision vs `tKeyArea` | 0.691 | **0.805** |
| key agreement where both fire | 55.3% | **66.7%** |

The one single-key-area movement the detector fires on corpus-wide (BWV 1078, 21 of 22 bars) is
this defect, not a detector fault: `guess_key` says G minor, `tKeyArea` says F major -- the two
key finders disagree about the piece entirely.

## Root cause

`canonical.db` already carries the anchored home key, and the DETECT path ignores it and
re-derives one statistically. That is the class the corpus's own rulings retired elsewhere:
`InferPitch` was dropped as unreliable, and `decorate_key` takes the home key as a GIVEN because
"a named piece takes its home key from the CATALOGUE ... a detected key is a judgement". DETECT
never got that memo.

## Fix

Read the anchored key where the corpus states one and fall back to `guess_key` only where it
does not -- the precedence `gesture_regions._canonical_tonics` already implements (catalogue
first, Tier-2 detected second). Keep the guess for the legacy `.txt` route, which has no DB.

**This moves EVERY device label on every movement**, so it must land with a measured
before/after over a slice, and because the mined grammars are downstream it is scheduled
alongside [#0204](0204-device-schedule-grammars-stale-metre.md)'s regeneration rather than
before it.

## Reject fixture (E007)

A movement whose catalogue key is minor must produce degree tokens spelled against that minor
tonic, not its relative or parallel major -- checkable on one movement without composing. And a
legacy piece with no DB key must still fall through to the guess.

## Provenance

Found 2026-08-01 building #0231's detector, by measuring its output against `tKeyArea` and
asking why the largest bucket ("the parallel minor of a major home", 23% of output) was so big.
