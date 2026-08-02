---
id: 0224
slug: axes-3a-gait-figures-do-not-reproduce
severity: medium
disposition: superseded
scope: docs/Tier1_Normative/axes.md
rules: [E007, D014]
blocked_by: []
---

# S3a's published gait figures do not reproduce on `canonical.db`

**SUPERSEDED 2026-07-31, same day it was raised: the operator excised the gait axis
entirely.** There is no longer a S3a measurement to reconcile. The record is kept
because it is the evidence the excision rests on, and because one thing it surfaced
outlives the axis -- see the tail.

## What was measured

A probe written to S3a's stated recipe (one part, top note of each chord,
`durationDoubt = 0`, normalised per movement, aggregated), run over `canonical.db`
selecting 3/4 movements by the corpus's own `tMovementClass.occasion`:

| population | n | beat 1 | beat 2 | beat 3 | beat-2 peak |
|---|---|---|---|---|---|
| sarabande, S3a published | 11 | 0.360 | **0.391** | 0.249 | -- |
| sarabande, measured 2026-07-31 | 29 | **0.351** | 0.342 | 0.307 | 10/29 |
| menuet, S3a published | 15 | 0.406 | 0.290 | 0.304 | -- |
| menuet, measured 2026-07-31 | 21 | **0.394** | 0.306 | 0.300 | 2/21 |

Three readings were measured before concluding, so the result is not an artefact of one
bucketing choice:

| reading | sarabande | menuet | separation |
|---|---|---|---|
| every actuator, bucketed by beat span | 0.364/0.322/0.314 | 0.386/0.310/0.305 | 0.012 |
| every actuator, on-beat attacks only | 0.391/0.312/0.297 | 0.391/0.305/0.303 | 0.007 |
| upper actuator only (S3a's "one part") | 0.351/**0.342**/0.307 | 0.394/0.306/0.300 | **0.036** |

The direction survives every reading. The magnitude does not, and under all three the
sarabande aggregate peaks on beat 1.

## Why the two measurements could never be reconciled

Neither side can be re-run against the other's data: the code behind the published
figures was discarded with phase 3, and the corpus it ran on no longer exists (those
were `tVoice`-era encodings, before the entity-model re-key moved the unit to MOVEMENT).
The likely cause is population -- S3a measured 11 sarabande encodings; the occasion label
reaches 34 movements, and the extra repertoire is exactly what #0209 S2 named as having
no beat-2 weight to find (solo-string sarabandes, ornamented *Doubles*; `Les agrements de
la meme Sarabande` profiles 0.056/0.056/**0.889**). A broader honest population dilutes;
a narrower one begs the question.

That is the shape of the problem the operator ruled on: an axis whose value depends on
which movements you agree to count is not a measurement.

## What outlives this finding

**The beat anchor, now #0225.** `quantise_rebar` documents `bar` as "1-based and
FILE-ABSOLUTE" while `canonical_quantise._origin` anchors bar 1 beat 1 at the MOVEMENT's
first onset. Measured here: 5 of 34 sarabandes and 1 of 25 menuets have a first onset off
the bar line (id 373 by 2 beats, 1774 by 5/2, 1519 by 7/4). That defect has nothing to do
with gait -- every beat-keyed Tier-2 statistic reads `tNote.beat` -- and it is carried
forward rather than closed here.

## Provenance

Raised 2026-07-31 building #0209 acceptance 1; superseded the same day by the operator's
ruling to excise gait (axes.md S3a).
