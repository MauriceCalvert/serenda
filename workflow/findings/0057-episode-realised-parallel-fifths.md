---
id: 57
slug: episode-realised-parallel-fifths
severity: high
scope: episode/episode_planner, episode/episode_renderer
rules: [D012, D013]
blocked_by: []
disposition: implemented
---

# Episode realisation can emit parallel fifths the generation guards miss

The pair gate and `_cs_realised_clean` check parallels only on the
canonical STATEMENT walk; the episode planner/renderer place fragment
material at their own realised octaves, which can form parallel perfect
fifths that no statement-frame check sees.

## Repro

Full (`briefs/full.yaml`, default tunables), seed 13 (surfaced after
#0056's R014 fix shifted this seed's subject selection):

```
8.2  parallel_perfect (0,1): parallel fifths 57/8->29/4: 59/52 -> 62/55   # Episode bars 7-10
22.2 parallel_perfect (0,1): parallel fifths 169/8->85/4: 55/48 -> 59/52  # Episode bars 21-24
```

Both are hard ERRORS, both inside episodes (`Episode bars 7-10`,
`Episode bars 21-24` in `full_C_13.trace`), not at an entry or the
statement. The exposition entries on this seed are clean (#0056).

## Root cause (code-verified 2026-06-19)

The two voices are solved **sequentially and blind**:

- The leader is solved at `episode_renderer.py:1867` with
  `existing_voice=None` — it has no partner to be checked against, so its
  diminutions are free to parallel the follower-to-be.
- The follower is solved against a **resampled, attack-sampled** leader
  (`_prepare_follower`), and the `ExistingVoiceGrid.pre_pitch_levels` field —
  the #0023 mechanism designed to expose the leader's sub-grid diminution
  offsets — is **not populated** on that path (renderer L1934). So the
  follower's `HC3` (`episode_solver.py:1107-1120`) never sees the leader
  note that lands during the follower's sustain.

The bar-8 repro: leader v0 plays a diminution B3 at onset 7.125 while the
follower v1 sustains E3 (a fifth); both then land on a fifth at 7.25 — a
realised parallel at consecutive common offsets that neither solve saw.

The existing response is a **downstream repair pass** —
`_rep_parallels` + `_plain_skeleton_solve` + the cross-rep boundary
look-back — which detects the parallel on the already-realised surface and
suppresses diminutions, then punts the residue with "left to the checker
(#0023, D015)". That is an illegal downstream fix (D008/D010; "any function
that fixes things is illegal"). D015 licenses *not aborting* on a fault; it
does not license manufacturing one.

## Direction — joint pair solve (operator ruling 2026-06-19)

Replace the two sequential per-voice solves on the main repetition path with
a single **joint pair solve** that co-optimises both voices on a **merged
grid** (the sorted union of both voices' attack onsets). On the merged grid
every position is a common offset, so the realised vertical is always
`(leader_pl, follower_pl)`; the parallel-perfect / dissonance / spacing /
crossing checks evaluate the **true realised surface** (D013), making a
realised parallel infeasible by construction (D010 prevention, D008 at
source, A005 deterministic). Then **delete** `_rep_parallels`,
`_plain_skeleton_solve`, `_two_result_parallels`, the cross-rep look-back,
and every "left to the checker (#0023, D015)" parallel punt.

DP shape: state `(l_pp, l_pv, f_pp, f_pv)` = each voice's two most recent
**attack** pitch levels (`pv` = currently sounding). At a merged position a
voice that attacks chooses from its legal pls (knot → singleton, else
range); a sustaining voice is forced to its `pv`. Per-voice melodic costs
(step, leap-recovery, zigzag, pitch-return, contour/figure) fire only at
that voice's attacks; pairwise costs and the HC3 parallel veto fire on the
realised vertical at every merged position. Beam-pruned as today.

Coupling to #0054: a parallel between two **pinned knots** (both voices knot
at both offsets) is infeasible for ANY realised solve — the joint DP returns
None. That residue is a planner-side defect (re-pitch a knot, #0054's
mechanism), not a solver one. Verify whether the seed-13 repro hits this; if
it does, the knot re-pitch must land in `episode_planner`/skeleton
construction, not the solve.

Needs a falsifiable fixture: a merged-grid pair placement that yields a
parallel fifth which the joint solve must reject (and a companion clean pair
it must leave intact).

## Resolution (2026-06-19)

Implemented the joint pair solve (`episode_solver.solve_episode_pair`) and
wired it into both the main repetition path and the free tail of
`episode_renderer.render_episode`, replacing the two sequential blind solves.
Parallel perfects are a hard constraint on the merged-grid realised vertical
(D013); the repair machinery (`_rep_parallels`, `_plain_skeleton_solve`, the
cross-rep look-back, the free-tail `find_pair_parallels` fallback) is deleted.
Pinned-knot conflicts are corrected by soft follower knots (#0054); cross-rep
and section-seam parallels are prevented by a `PairBoundary` termination veto.

The seed-13 repro is clean (both episode parallel-fifth ERRORS gone, harmonic
quality 0.600 -> 0.609); seed-13 of the original report no longer reproduces.
Full/{13,42,3331} 0 errors; swept seeds show no new errors and no surviving
repair line. Falsifiable fixtures in `tests/episode_solver_test.py`
(`CheckSolveEpisodePair`).

Residual (split out, not a regression): a parallel between a voice's
consecutive notes across a REST is still missed because the merged grid models
the gap as a sustain -- [[0058-joint-solve-misses-parallel-across-a-rest]].
