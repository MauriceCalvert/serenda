---
id: 359
slug: solo-device-is-always-the-soprano
severity: medium
disposition: open
scope: composition_model.device_schedule
rules: [L029, D018]
blocked_by: []
---

## Problem

A `D.solo` block is **always the soprano**. `render_model_body` seam 3b
(`src/composition_model/device_schedule_model.py:394`) drops the bass with a hardcoded voice index:

```python
if fg.start_bar in solo:                   # a solo device: drop the bass voice
    span_notes = [n for n in span_notes if n.voice == 0]
```

There is no draw, no genre key and no mined artefact behind `voice == 0`. The engine cannot state a
bass solo at all, in any genre, at any seed. Operator's ear raised it directly (2026-09-05, on the
#0344 A/B): *"in both, bars 23-24 are solo soprano, why?"*

L029: a musical decision taken by a literal rather than drawn from the corpus. D018: the choice of
WHICH voice carries an unaccompanied passage is a musical decision, not a mechanical one.

## The corpus says the literal is right 4 times in 5, and wrong the fifth

Measured 2026-09-05 over the preludes slice (`data/mined/preludes/provenance.json`), reusing the
S10.1 instrument verbatim (A007: `analysis.io.canonical_reader.load_movement` +
`analysis.piece.piece_recurrence.bar_streams`). Two-voice movements only -- "which of the two
survives" needs two -- with the streams ranked by median pitch and a solo bar being one where exactly
one stream sounds:

| | |
|---|---|
| two-voice prelude movements | 51 |
| ...with at least one single-line bar | **26** |
| single-line bars, **upper** survives | **121 (81.2%)** |
| single-line bars, **LOWER** survives | **28 (18.8%)** |

The lower-voice solo is not a rounding error: one WTC I prelude does it **9 times**, and it is
concentrated rather than scattered -- a movement tends to commit to one or the other, which is what a
per-piece draw reproduces and a per-bar one would not.

## Repro

```
compose --genre prelude --home-key Bb --seed 22
```

Bars 23-24 are the `D.solo` block; track 1 is empty. Every other seed that draws `D.solo` behaves the
same way, because the voice is not a variable.

## Fix sketch

Draw the surviving voice per piece (or per solo block) at the measured ~81/19 split, in the PLANNER
(A005 -- the executor draws no RNG), and carry it on the spec so seam 3b reads it instead of
hardcoding 0. The draw wants its own salted stream so it does not perturb the cell, phrase or relief
draws. Two open questions for whoever takes it:

* **Per piece or per block?** The measurement says a movement tends to commit, which argues for one
  draw per piece; the population is small enough that this should be checked rather than assumed.
* **Does the register frame follow?** A bass solo leaves the surviving line in the bass compass where
  the frame's gather target and the S13.7 walk stamp both assume the upper voice carries the figure.
  That interaction is the real cost of this finding and should be measured before the draw is wired.

## Relation

- **#0344** (solo device texture collapse) is the same block, a different axis: it fixed the solo's
  figure RATE (the liquidation augment stacking on the bass drop). This is WHICH voice is dropped.
  #0344's fix is independent of and unaffected by this one.
- Ear-gated: a bass solo before the close is a genuinely different sound, and the operator's taste
  decides whether the corpus's 19% is worth stating at all.
