---
id: 60
slug: crossed-rep-opening-seam-blocks-hard-crossing-constraint
severity: medium
scope: episode/episode_planner, episode/episode_renderer
rules: [L004, R014, D010, D008]
blocked_by: [59]
disposition: open
---

# A repetition opens with the upper voice below the lower (crossed seam), a persistent crossing the joint solve cannot fix -- this blocks making voice crossing a hard constraint

R014 ranks voice crossing priority 2 -- "never relaxed" (except intentional
invertible counterpoint, L004) -- strictly ABOVE parallel perfects
(priority 3), which ARE a hard veto in `solve_episode_pair`. Voice crossing
is only a soft cost there, inverting R014. The natural fix -- make a realised
crossing a hard veto on the merged-grid vertical, exactly like the parallel
veto, so the #0054 soft-knot mechanism re-pitches around it -- is BLOCKED:
some repetitions open already crossed, at the hard seed knot the solve cannot
move, so the veto yields infeasibility instead of a fix.

## Repro

`python tools/compose_cli.py briefs/full.yaml --seed 42 --out output/x`.
`output/x/full_C_42.trace` carries a persistent-crossing WARNING:

```
8.4: [warning] voice_crossing -- voices (0, 1): voice 0 sounds below
     voice 1 from 31/4 to 145/16 (persistent crossing, L004; #0015)
```

`full_C_42.note`, offsets 7.75-9.06 (episode repetition 2): voice 0 (the
upper-ROLE voice) sits in the 3rd/4th octave (A4, F4, E4, G4, B3, C4) while
voice 1 (the lower-ROLE voice) sits in the 5th octave (C5, D5, F5, E5) -- a
sustained register inversion for over a bar.

The inversion is present at the repetition's OPENING (its seed vertical, the
continuity pin from the previous rep): leader (voice 0) base_pos 30, follower
(voice 1) base_pos 32, both opening pl 2, so leader realises at diatonic
pos 32 and follower at pos 34 -- the upper voice opens a third BELOW the
lower. The seed is the first knot, always the hard continuity anchor
(`episode_solver._voice_legal`); the follower then sustains it, so the
crossing persists and neither the follower's soft interior/last knots
(#0054) nor the leader can clear it.

Demonstration that this blocks the hard constraint: adding a per-position
hard crossing veto to `solve_episode_pair` (mirroring the HC3 parallel veto,
in the corrected base-frame of [[0059-joint-solve-compares-pitch-levels-across-voices-without-base-offset]])
makes this seed abort with
`AssertionError: Joint pair solve failed at rep 2 even at a full-octave
follower window -- a pinned leader/seed conflict (#0054)`
(`episode_renderer.py:1689`). Parallels never hit this because the planner
already avoids pinned-knot parallels; it does NOT avoid pinned-knot
crossings.

## Cause

The per-repetition opening register (`spec.opening_octave` per voice +
the transposed-skeleton opening degree) is assigned with no constraint that
the upper-role voice's realised opening sits above the lower-role voice's.
A transposed skeleton can therefore seed a crossed opening at a
repetition / seam boundary (#0015/#0008 register-continuity territory). This
is a planner-side decision; pricing or vetoing it later in the solve is a
downstream fix (D008) and, at a hard pin, is simply infeasible.

## Asymmetry with parallels (why crossing cannot just "join" the hard vetoes)

A parallel perfect is always illegal; a crossing is illegal only when it
PERSISTS (>= half a bar, per the piece checker / L004). A momentary crossing
during a diminution is legal. So the parallel veto's per-position "always
forbid" shape does not transfer unchanged: a blanket per-position crossing
veto also over-fires on legal momentary crossings. The persistent class that
DOES warrant a hard guard is precisely the skeleton/seed-level crossing this
finding names -- which must be prevented where it is decided (the opening
register), not vetoed where it is realised.

## Direction

1. Constrain the rep opening-register assignment so the upper-role voice's
   realised opening pitch is not below the lower-role voice's -- prevent at
   source (D008/D010), deterministically (A005). The seed vertical then
   never opens crossed.
2. With [[0059-joint-solve-compares-pitch-levels-across-voices-without-base-offset]]
   landed (register costs in the true frame), add the crossing as a hard
   realised-vertical veto in `solve_episode_pair` for the resolvable
   (free / soft-knot) positions, so the #0054 mechanism re-pitches the
   minimal step around it -- realising R014's "never relaxed" for everything
   the solve controls, while step 1 removes the unresolvable seed case.

Falsifiable fixtures: (a) a planner fixture feeding a transposed skeleton
whose raw opening crosses, asserting the assigned opening does not cross
(and a clean opening left untouched); (b) the solver veto fixture -- a
crossed free/soft-knot pair the veto re-pitches to a non-crossing surface,
plus a clean pair left byte-identical.
