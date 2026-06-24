---
id: 0095
slug: contour-lock-yields-homorhythmic-parallel-motion-in-episodes
severity: medium
disposition: open
scope: src/episode/episode_renderer.py
rules: [D012, D013]
blocked_by: []
---

# Contour-lock (#0017) yields homorhythmic parallel motion in episodes

## Example

`D:\projects\Barok\barok\source\serenda\output\lab\run-0011\invention_C_3331.note`
(also `.trace`, `.i0.35.Harpsichord_Zell.wav` in the same dir)

Brief: `invention / Full / C / seed 3331 / arch / 30 bars / 130bpm`
(`output/lab/run-0011/args.json`). The defect is the second episode,
**bars 11-14** (trace `L2 Episode bars 11-14 G -> G`), most acute in
bars 11-12.

## Repro / symptom

Motion between every shared attack, bars 11-15:

| bar | contrary | similar+parallel | note |
|-----|----------|------------------|------|
| 11  | 1 | 4 (2 parallel 4ths) | every attack shared -- homorhythm |
| 12  | **0** | 5 (2 parallel 4ths) | every attack shared -- homorhythm; worst |
| 13  | 2 | 1 | upper rocket vs descending lower -- the one balanced bar |
| 14  | 1 | 3 (incl. parallel 5ths) | dovetail; ends on a unison |
| 15  | 1 | 0 | recovers |

Bars 11 and 12 share **every** attack between the two voices (perfect
homorhythm) and move predominantly in the same direction in bare
fourths. Bar 12 has **zero** contrary motion across the whole bar. To
the ear the two voices fuse into one thickened line moving in parallel
organum, exactly where the arch tension-curve should be lifting toward
the bar-16 PAC. Operator reported it by ear unprompted ("too much
parallel motion in bars 11-15"; "the last 4 notes of bar 12 are weird"
= the lower voice leaps an 11th, E3 -> G4, into the upper register and
the two voices run bare parallel fourths: 71/67 -> 69/64 -> 71/66 ->
69/64).

The guard already emits one hard fault in this passage (trace `Faults:
1 error(s)`):

```
14.4: [error] parallel_perfect -- voices (0, 1): parallel fifths
      55/4->221/16: 62/69 -> 60/67
```

That is the **falsifiable fixture**: a fix that removes the homorhythmic
parallelism in bars 11-12 must also drive `hard_fault_count` for this
brief to 0 (or the regressed passage must still reject under the
parallel-perfect guard). A validator that never sees this passage fail
proves nothing.

## Root cause

`src/episode/episode_renderer.py` #0017 ("contour-lock"): a follower
whose knots copy the leader's contour at one constant offset pins the
solver into planing, so the renderer **decouples** by re-deriving the
follower's knots from slot chord tones (`episode_renderer.py:856-1036`).
But the decouple operates at the **knot** level and targets only
*constant-offset planing*. It does not constrain:

- **direction** of the realized figuration between knots (similar
  motion is untouched), nor
- **rhythmic independence** -- both voices are assigned the same figure
  (`bar 11/12 v0 & v1 figures ['upper_neighbor_down']`,
  `follower knots contour-locked to leader`), producing identical
  attack grids.

The #0060 / R014 "uncross" shift (which fired at bars 13-14, not 12 --
see `serenda-crlf` note: bar 12 got **no** uncross line in the trace)
only corrects **register**, never direction or rhythm, so it cannot
break planing either. Parallel fourths and homorhythm are not D012
faults in two voices, so no guard objects -- the passage is *legal but
inert*. This is the same lockstep behaviour as finding the last-4-notes
weirdness; it is one defect, not two.

## What the goal requires that nothing currently addresses

A texture-independence constraint at the *figuration* layer (or the
follower figure-assignment step): the follower must not share both the
leader's attack grid and its contour direction across a full bar. Knot
decoupling alone is insufficient because the realized notes between
knots reintroduce the parallelism. Note this is a taste/independence
guard (perceptual), distinct from the D012 parallel-perfect checker,
which catches only fifths/octaves and only reports-and-continues.

## Relation

Same machinery as the contour-lock planing already documented at #0017.
See also #0087 (parallel-perfect detection forked across
implementations) -- the bar-14.4 error here exercises that detector.
