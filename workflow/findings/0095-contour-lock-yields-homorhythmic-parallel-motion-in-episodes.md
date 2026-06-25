---
id: 0095
slug: contour-lock-yields-homorhythmic-parallel-motion-in-episodes
severity: medium
disposition: implemented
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

## Resolution

A three-layer texture-independence prevention (D010), all firing only on a
co-aligned planing gap so the non-planing corpus is byte-identical:

1. **Figure-layer guard** (`figure_select.figure_targets_for_voice` /
   `_fill_gap`). The leader's per-gap contour signs are threaded to the
   follower's figure selection. A candidate figure whose own contour signs
   equal the leader's is demoted behind every direction-independent figure
   (`Figure.contour_signs`, a new property). For several intervals the table
   holds exactly ONE figure of a given span (e.g. `upper_neighbor_down` is
   the only length-3 delta -1 figure), so when the lone fitting figure still
   planes its interior is MIRRORED about the gap's straight line
   (`_inverted_interior`), snapped to the slot's chord tones, and written to
   a new **anti-planing channel** instead of being copied.

2. **Anti-planing solver pull** (`solver_config.anti_planing_pull = 100`,
   threaded through `PairVoiceInput.anti_planing_targets`, the pair solve's
   `_voice_melodic_cost`, and the solo `_find_path`). The substituted mirror
   target is pulled far harder than the ordinary `figure_target_cost` (5),
   because it must overcome the leader's contour and the cheapest-consonant
   smoothness that together MANUFACTURE the organum. This is what clears the
   hard fault.

3. **Knot-direction guard** (`render_knots._decouple_locked_knots`). The
   #0017 re-derivation chose the chord tone NEAREST the leader, which tracks
   the leader's contour DIRECTION (planing at the structural pins). The
   re-derivation now (a) widens its target tier from root/third to the full
   chord / any degree when every nearer candidate would plane, and (b) ranks
   a candidate that moves CONTRARY or OBLIQUE to the leader ahead of a
   planing one (a held/oblique knot is now permitted where it breaks the
   lock). The knots carry the hard 100-pull the weak figure pull could not.

Why knot-decouple alone was insufficient (the finding's core claim): the
decouple operated at the knot level and broke only constant-OFFSET planing;
the realised notes BETWEEN the re-derived knots (the figuration and the
solver free-fill) reintroduced same-DIRECTION motion, which no vertical-
interval variation touches. The fix had to reach the figuration layer (the
figure the follower copies) AND the solver pull that realises it, not just
the knot offsets.

Acceptance fixture (invention / Full / C / seed 3331 / arch / 30 bars /
130 bpm): `hard_fault_count` **1 -> 0** -- the `parallel_perfect` (parallel
fifths) error at 13.8125 (bar 14) is cleared. Bar-12 motion (shared-attack
contrary/similar/oblique): the gross bare-fourths organum the operator heard
is broken (the lower voice's 11th leap into the leader's register and the
`71/67->69/64->71/66` parallel-fourths run are gone; bar 12 v0 changes
`64,60,71,67,69 -> 64,60,71,69,71`, a tight neighbour high above the leader).
Across every other episode bar (7-10, 14, 20-21, 27-28) similar motion is
now balanced by contrary/oblique; bar 14 gains a second contrary motion.
Residual: bar 12's four shared attacks still read all-similar by the strict
motion census (a single free interior between two consonant knots whose only
chord-tone options plane), so the falsifiable detector still flags that one
bar -- the hard fault and the audible bare organum are resolved, the strict
0-contrary census on this single over-constrained bar is not.

Goldens changed (Bob gate, same-or-better, regenerated in this commit):
`invention_C_42` (1 note, bar 16 `D4->G4`: a planing pair became contrary,
fault profile unchanged 0e/3w) and `sinfonia_C_42` (1 note, warnings
15 -> 14, errors unchanged). `minuet_C_42`, `chaconne_Am_42`, `prelude_C_42`
byte-identical.

Detector / falsifiable test: `tests/episode_texture_independence_test.py`
(`bar_planes`) flags a bar where the follower shares both the leader's
attack grid and contour direction; it ships the REAL pre-fix bar-12 verticals
as a fixture it must flag, plus contrary/oblique/too-few-attacks bars it must
not. `tests/episode_renderer_test.py` decouple tests updated for the widened
target tier and the oblique-knot allowance, with a new falsifiable assertion
that the direction guard fires on an ascending leader.
