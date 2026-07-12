---
id: 0157
slug: gesture-stream-deploy-washes-out-character
severity: medium
disposition: wontfix
scope: gesture_stream/deploy
rules: [A005, V001]
blocked_by: []
---

# gesture_stream deployment direction-bias erases composer character

Finding #118's whole claim is **order-borne composer character**. The composer knob
(this commit) lets `gesture_stream` A/B Bach vs Telemann grammars, but the two produce
**nearly identical** pieces — so the layer does not (yet) deliver composer identity.

## Repro

`compose --genre gesture_stream --home-key C --seed 3331` vs
`--genre gesture_stream_telemann ...` (same key/seed): **19 of 30 melody bars byte-
identical**; the first 12 melody notes match exactly.

Deploying either grammar over the same arc, counting the deployed melody TONAL verbs:

```
BACH:     leap x10, scale/skip x20, repeat x0
TELEMANN: leap x10, scale/skip x20, repeat x0
```

Yet the GRAMMARS differ a lot (TVD 0.20-0.29 per plane): Bach `repeat` **0.36** vs
Telemann 0.11; Bach `sustain` 0.33 vs Telemann 0.06; Telemann `run` 0.69 vs Bach 0.45.

## Root cause

`gesture_stream.deploy._pick` applies DIRECTION as a HARD filter: it DROPS the
opposite-direction verbs and ranks the *matching scalar* verbs (`scale_up`/`skip_up`,
tiny in both grammars ~0.04) FIRST regardless of count, then cycles only the top-3.
So both composers open on a 0.04-weight `scale_up` and stay on shared scalars/leaps;
the composer-distinguishing verbs (Bach's dominant `repeat`, the `run`/`sustain`
proportions) are exactly what the bias overrides. The proven generator (prove_v2/v3)
avoided this with SOFT weighting (x3 / x0.3, never dropping) + sampling from the full
distribution; the deterministic port over-constrained (the S9-#1 "freeze-not-sample
loses the variety/character sampling supplied" risk, realized).

## Fix direction (not built)

Make deployment reflect the grammar's PROPORTIONS: soft direction weighting (multiply
counts, never drop/hard-rank) + deterministic **proportional** selection over the
weighted counts (a low-discrepancy/largest-remainder schedule keyed on bar index --
A005-safe, no RNG). This restores the character in the grammar while keeping a
directional tilt. It WILL change the (ear-approved) P3 surface -> re-audition required.

## Also: the Bach corpus is not clean J.S. (separate, operator-owned)

`gestures/corpus/bach.db` is 1883 pieces under one "Bach" id — mostly J.S. (Inventions,
Preludes, Sinfonias) but contaminated with galant Bach-family works (C.P.E. Wq.63
Probestucke/Solfeggietto, W.F. Polonaises); the 2-voice filter over-weights the galant
2-voice pieces, nudging "Bach" toward the galant (Telemann-ish). And the gesture grammar
was mined by `gesture_mine.py` (a naive count over ALL 2-voice pieces) -- NOT the
banalyser harness (no work-set dedup / genre coherence). Operator is running banalyser
on **WTC** to produce a clean J.S. grammar. A clean grammar is NECESSARY but NOT
SUFFICIENT: the deployment fix above is required for any character to survive.

## Wontfix (2026-07-12, operator ruling)

This is a defect *inside* the `gesture_stream` note-MAKING layer, which was
ear-REJECTED as a whole (parent #0118, also wontfix). The prelude was routed
through the existing arpeggio family instead (see [[wtc-prelude-hybrid-c-state]]),
so the `gesture_stream.deploy` path is no longer a live composition surface and the
deployment-proportion fix will not be built. The diagnosis is retained here as the
record of *why* the deterministic port washed out character — if the gesture-stream
generator is ever revived (on a clean single-composer grammar), the soft-weighting +
proportional-selection fix direction above is the starting point, as a fresh finding.
