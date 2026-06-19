---
id: 66
slug: episode-uncross-shift-breaches-compass-ceiling
severity: high
scope: episode/episode_renderer.py (_uncrossed_opening_knots)
rules: [L003, R014]
blocked_by: []
disposition: open
---

# The episode follower-uncross octave shift (#0060) is not clamped to the tessitura/compass ceiling, so uncrossing a seed vertical can push the upper voice off the top of the instrument — a hard range error #0018's consumers do not cover

## Origin (operator review of output/lab/run-0037, 2026-06-19)

Operator: *"in run-0037 I see treble rising to A6 — idiomatic? acceptable?"*
No. `invention_G_3331.note` line for offset 9.875 is voice 0 **A6 = MIDI
93**, a lone quaver on beat 4.5 of bar 10. The checker flags it as the
piece's **single hard error** (`hard_fault_count: 1.0`):

```
10.4: [error] range -- voices (0,): pitch 93 outside [29, 89]
```

A6 is a major third **above the top key** of the F1–F6 harpsichord compass
`[29, 89]` — unplayable on the Zell this run renders to — and a ninth above
the C6 (84) Bach tessitura ceiling installed by [[0018-register-apex-breaches-tessitura]].
It is approached by a rising 5th (D6→A6) and quit by a ~minor-tenth plunge
(A6→E5), in a *passing* D-major episode (bars 9–13), not at any structural
climax. Wrong note, wrong place, wrong gesture.

## Repro

`output/lab/run-0037/invention_G_3331.note`, offset 9.875: voice 0 pitch 93
(A6), bar 10 beat 4.5. Trace (`invention_G_3331.trace`) names the mechanism
at bar 10:

```
Episode bar 10: follower opening shifted +14 to uncross the rep seed vertical
(upper-role voice not below lower, R014/#0060)
```

The `broken_chord_sixth_up` figure on voice 0 in bar 10 peaks at A6 **after**
that +14 shift. The whole bar-10 upper line rides high (C#6=85, D6=86) for the
same reason; A6 is the tip.

## Root cause

`episode_renderer._uncrossed_opening_knots` (src/episode/episode_renderer.py:438)
resolves a crossed SEED vertical (#0060/R014/L004 — upper-role voice must not
sit below the lower-role voice) by shifting **all** of the follower's knots up
by whole diatonic octaves: `direction = 7`, candidate shifts `k * 7` for
`k in 1..3` (so +7, **+14**, +21 diatonic steps). It takes the first shift
that uncrosses and stops.

The shift is **only ever upward** for an above-role follower, and — per the
function's own docstring — *"NOT clamped to the follower's nominal pl range:
the joint solve widens its pl bounds to include every knot pl … so the
realised base_pos + pl opening is honoured."* It is bounded to three octaves
only to avoid looping, **not** to respect any ceiling. Consequently the
tessitura/compass ceiling that [[0018-register-apex-breaches-tessitura]]
installed (`Instrument.planning_high()` ≈ C6/84; hard sounding range F6/89)
is **never consulted on this path**. #0018 clamped four consumers — arc
apexes, episode registers, the exordium octave picker, entry octaves — but the
#0060 uncross shift is a *later* code path it does not cover. Two correct
mechanisms collide: crossing-avoidance (#0060) pushes the upper voice up;
the ceiling-clamp (#0018) is not on that path. The result is a note above the
instrument that the checker can only flag after the fact (D010 detect), with
nothing preventing it (D008/D010 prevent-at-source).

## Direction

Make the uncross shift ceiling-aware, preferring resolutions that stay inside
the compass over ones that breach it — the same "overflow the OTHER way, not
over the top keys" pattern #0018 used for `entry_planner.pl_anchored_octaves`:

1. When uncrossing an **above**-role follower, before accepting an upward
   shift, check whether the shifted knots' realised positions
   (`follower_base_pos + pl + shift`) stay within `planning_high()` (and never
   the hard sounding range). If an upward shift would breach it, prefer
   instead to shift the **leader down** by the same octave count (the seed
   vertical is uncrossed equally by lowering the lower-role voice's register),
   or — when neither voice can move without breaching its floor/ceiling —
   degrade to the existing **soft crossing cost** (#0059) and accept the
   crossing rather than emit an unplayable note. A crossed inner vertical
   ([[0044]]/[[0060]] class, a warning) is strictly less bad than a hard range
   error and an off-instrument squeak.
2. The choice stays deterministic and upstream of the solve (A005, D008) —
   it only changes *which* register-continuity move is taken, not the
   solve itself.

## What the goal requires that the current bound does not address

The function is bounded to three octaves "so a pathological inversion degrades
to the soft cost rather than looping" — but the binding constraint is the
**ceiling**, not a loop count. A +14 (two-octave) up-shift can uncross while
landing above F6; the three-octave bound happily permits it. The requirement
is *uncross the seed without leaving the instrument*, and the present code
optimises only the first half. Any fix that keeps shifting the same
(above-role) voice **upward** without consulting `planning_high()` cannot
satisfy it — the degree of freedom that makes the problem solvable is moving
the *leader down* (or accepting the soft crossing), not pushing the follower
further up. A solution that omits that alternative has only relocated the
breach, not removed it.

## Tests (falsifiable — must reject)

- Fixture: a follower whose only uncrossing up-shift lands a knot above
  `planning_high()` → assert the renderer does **not** emit the up-shift
  (rejects the current behaviour); it either shifts the leader down or returns
  the unshifted knots with the soft crossing cost recorded.
- Fixture: a follower that can uncross with a +7 shift staying under the
  ceiling → assert the +7 shift is still taken (no regression to the #0060
  fix it must preserve).
- Re-render seed 3331: assert voice-0 max pitch in bar 10 ≤ `planning_high()`
  and the `10.4 range` error is gone, with the seed vertical still uncrossed
  (or downgraded to a logged crossing warning, never a hard range error).

## Notes

Distinct from [[0018-register-apex-breaches-tessitura]] (`implemented`): this
is a ceiling leak through a code path 0018's four consumers do not include,
not a reopening. Interacts with [[0060-crossed-rep-opening-seam-blocks-hard-crossing-constraint]]
(the uncross feature itself) and [[0059-joint-solve-compares-pitch-levels-across-voices-without-base-offset]]
(the soft crossing cost the fix can fall back to). Same scoping lesson as
[[0054]] — fix at the layer that can satisfy the requirement (the register
move), not by widening the range check.
