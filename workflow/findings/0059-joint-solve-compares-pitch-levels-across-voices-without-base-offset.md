---
id: 59
slug: joint-solve-compares-pitch-levels-across-voices-without-base-offset
severity: medium
scope: episode/episode_solver, episode/episode_renderer
rules: [L004, D013]
blocked_by: []
disposition: implemented
---

# The joint pair solve's register costs compare pitch levels across voices in the wrong frame (no base-position offset)

`solve_episode_pair`'s pairwise REGISTER costs -- `spacing_cost`
(`episode_solver.py:476`) and `voice_crossing_cost`
(`episode_solver.py:529`) -- compare the leader pitch level `l_c` directly
against the follower pitch level `f_c`. But a pitch level is an offset from
the voice's OWN `base_pos`, and the two voices have DIFFERENT anchors. The
renderer realises MIDI as `base_pos + pl` (`episode_renderer.py` ~L1194,
`_degrees_to_notes`) with separate `leader_base_pos` / `follower_base_pos`
(`episode_renderer.py:1378-1382`). So equal pls do NOT mean equal register,
and a raw `l_c` vs `f_c` comparison measures the wrong quantity by exactly
`reg_off = follower.base_pos - leader.base_pos`.

The pairwise dissonance/parallel checks are unaffected -- they compare
diatonic DEGREES (`_pl_to_degree`), which are pitch-class-correct -- but
spacing and crossing are register-distance facts and need the true frame.

## Repro

`python tools/compose_cli.py briefs/full.yaml --seed 42 --out output/x`,
episode repetition 2. Instrumenting the solve at that rep:

```
reg_off=2  l_base=30  f_base=32  is_above_L=True  seed_state=(2,2,2,2)
```

The seed (opening) vertical is leader pl 2, follower pl 2. Realised:
leader pos = 30 + 2 = 32, follower pos = 32 + 2 = 34 -- a third apart with
the follower (the lower-ROLE voice) sounding ABOVE the leader. Yet the solve
reads `spacing_cost(abs(2-2)) = 0` (it thinks the voices are in unison) and
`voice_crossing_cost(f_c=2, l_c=2) = 0` (it sees no crossing) even though
`is_above` says the leader should be on top. The realised surface
(`full_C_42.note`) and the piece checker both see the third / the crossing;
the solve does not. Where the two voices happen to open in the same octave
and degree, `reg_off = 0` and the comparison is accidentally correct -- which
is why the bug is latent rather than constant.

## Cause

`solve_episode_pair` receives each voice's `opening_degree` and pl ranges
but NOT its octave / `base_pos` (`PairVoiceInput`, `episode_solver.py:1552`).
With no anchor, the pairwise register costs can only operate in an
inconsistent per-voice pl frame.

## Direction

Thread each voice's `base_pos` (`opening_octave * 7 + opening_degree - 1`,
the same anchor `_degrees_to_notes` realises with) into `PairVoiceInput`,
and measure spacing and crossing in the realised diatonic-position frame:
`leader.base_pos + l_c` vs `follower.base_pos + f_c` (equivalently, fold the
difference into one `reg_off` added to the follower's pl). Prevention stays
in the one solve (A002), on the true realised surface (D013). This is a
prerequisite for any correct crossing handling -- soft cost or the hard
veto [[0060-crossed-rep-opening-seam-blocks-hard-crossing-constraint]] needs.

Falsifiable fixture: a pair with non-zero `reg_off` whose true register
order and spacing differ from the raw-pl reading, asserting the corrected
cost reflects the realised (base_pos + pl) frame -- plus a `reg_off = 0`
companion proving the same-octave case is left byte-identical.

## Resolution

`PairVoiceInput` gained a required `base_pos` field (the same diatonic
anchor `_degrees_to_notes` realises with, `opening_octave * 7 +
opening_degree - 1`). `solve_episode_pair` now computes
`reg_off = follower.base_pos - leader.base_pos` and folds it into the
follower's pl wherever register distance is read: the hard HC2 spacing
ceiling (`abs(l_c - (f_c + reg_off)) > max_spacing`), `spacing_cost`, and
`voice_crossing_cost`. The pitch-class checks (parallels, dissonance) were
left untouched -- they go through `_pl_to_degree`, which is anchor-
independent. Both renderer call sites (main rep at `episode_renderer.py`
~L1652; free tail ~L2004) now thread each voice's realised anchor; the
free tail computes `ft_leader_base_pos` / `ft_follower_base_pos`
unconditionally.

`spacing_cost` / `voice_crossing_cost` keep their pure (two register
values in, cost out) signatures -- the bug was the *caller* passing
per-voice pls, so the fix lives at the call site (the finding's "fold the
difference into one `reg_off`" option).

Tests (`tests/episode_solver_test.py`,
`CheckSolveEpisodePair`): `check_register_costs_use_realised_frame` pins an
all-knot pair and asserts the total-cost delta between `reg_off = 5` and
`reg_off = 0` equals the realised-frame spacing+crossing delta computed
directly from the pure functions (−78.0); dropping the offset collapses it
to zero. `check_equal_anchors_are_register_invariant` is the same-octave
companion: shifting both anchors together (0→10) leaves the solve byte-
identical. Full suite 551 passing. Seed-42 surface unchanged in
error/warning count (0/5), slightly smoother (mean interval 3.52 → 3.32) as
the now-visible crossings/spacing are correctly priced. The persistent
seed crossing itself is not yet removed -- that is the hard-veto +
planner-opening work in
[[0060-crossed-rep-opening-seam-blocks-hard-crossing-constraint]], now
unblocked.
