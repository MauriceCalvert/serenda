---
id: 54
slug: skeleton-knot-pinning-forecloses-soft-cost-correction
severity: high
scope: episode/episode_planner, episode/episode_solver
rules: [D008, D010]
blocked_by: []
disposition: implemented
---

# Skeleton knot pinning forecloses any soft-cost correction at the pinned degree (strong-beat dissonance & crossing)

# The real lever behind #0044 / #0050 / #0051 / #0052

The strong-beat-dissonance and crossing findings (#0050, #0051, #0052,
#0044) were scoped as **soft cost terms** in the episode solve. Probing
the real pieces shows the terms are **structurally inert**: at the
offending positions the solver has no freedom, so no weight (probed to
-300) moves the note. This finding records why, and where the fix
actually belongs. The soft-term findings above are downstream symptoms
of this one.

## Repro

Strong-beat dissonance: `full / Full / C`, seed 3331,
`subject_max_span_diatonic: 10` (the #0044/#0050 repro). Crossing:
same. Drive an instrumented solve (or read the existing repros) and
confirm the offending onset is a **knot** position.

## Root cause

`episode_solver.py:996`:

```python
if gp.is_knot:
    legal_pls = [gp.knot_pl]      # exactly ONE legal pitch level
```

A knot position has a single legal pitch level — the skeleton is
authoritative (`episode_solver.py:1449`). Soft costs only ever choose
*among* `legal_pls`; with a singleton set there is nothing to choose, so
the soft cost is mathematically inert at every knot, at any weight. The
offending strong-beat / crossing degrees land on knots, so pricing them
in the solve can never change the realised note.

The knots' degrees come from the subject material carried into the
episode skeleton (`episode_planner.py:328-368`,
`subject_pitch_levels` -> upper/lower pitch levels -> `EpisodeKnot`).
That is where a dissonant strong-beat degree or a crossing degree is
*decided*. Pricing it later is a downstream fix (D008 violation); the
skeleton generator must not pin a degree that strong-beat / crossing
rules forbid in the first place (D010: generators must prevent).

## Direction

Move the strong-beat-dissonance and crossing constraints **upstream**,
into skeleton / knot construction in `episode_planner`: when choosing or
transposing the knot pitch level for a strong-beat onset (or a
simultaneous-attack onset), reject a level that produces a forbidden
strong-beat dissonance or a persistent crossing, and pick the nearest
legal level instead. The solver soft costs remain as the guard for the
*free* positions they can actually reach; they are not the fix for
pinned positions.

Do not "unpin" knots wholesale — the skeleton's authority is load-
bearing. Constrain *what gets pinned*, deterministically (L025/A005:
the choice is planner-side; the solve stays deterministic).

## Re-disposition of the dependent findings

#0044, #0050, #0051, #0052 must be marked `blocked_by: [54]` and must
**not** be closed `implemented` by wiring an inert soft term (their own
repros would still reproduce — a false close, and #0050 itself states
"weight tuning is futile; the fix is structural"). The soft-cost
*infrastructure* may still land (zeroed + fixtured) for the free
positions it governs; describe it honestly as inert on the pinned repro.

## Falsifiable fixture

A skeleton-construction test that feeds a subject whose carried-over
strong-beat degree would be a forbidden dissonance (or a crossing) at a
knot onset, and asserts the constructed knot is re-pitched to a legal
level — with a companion fixture proving a legal subject is left
untouched (the constraint must not over-fire and distort clean
skeletons).

## Note (2026-08-22) -- the episode-reject message misattributed to this finding

`render_repetition_solve._reject_infeasible_rep` long told the reader an episode reject was a
register-blind planner seat, citing this finding (`_compute_octaves seats blind, #0054`). That was
a MISATTRIBUTION. Measured across the seed sweep (reject rate ~3/16, seed 1004 in all keys), the
common cause was octave-INVARIANT: an extended-grid leader whose fabricated tail knot REPEATED the
last skeleton pitch (`_build_knots` padded the mandatory last knot with `pitch_levels[-1]`), a
forbidden cantus repeat that failed the LEADER SOLO solve for every transform -- before the pair
solve or any register question. Fixed at source by deleting that fallback (it now asserts) and
resolving the extended-grid tail onto a real chord tone (`render_knots_context.chord_resolving_tail`,
both voices; a genuine sequence keeps its directional tail). The reject message is reworded to name
the leader-solo cause and drop the register misattribution. This finding's own subject (a hard-pinned
knot forecloses soft-cost correction) stays resolved as below; it was never the reject's cause.

## Resolution (2026-06-19)

Resolved as part of the episode joint pair solve (#0057). The finding's
lever -- a pinned knot has one legal pitch level, so no soft cost can move it
-- is broken by making the FOLLOWER's interior (and free-tail last) knots
**soft**: a tight window (`EPISODE_SOFT_KNOT_WINDOW`) around the skeleton
pitch with a steep pull (`EPISODE_SOFT_KNOT_PULL`). The knot stays exact
wherever counterpoint permits and yields the minimal diatonic step only where
a hard rule (parallel perfect, or a pre-cadential strong-beat dissonance)
would otherwise pin a defect -- the planner-side "constrain what gets pinned,
pick the nearest legal level" realised through the one solve (A002), at source
(D008/D010), deterministically (A005). The renderer escalates the window
(2->4->7) so the solve is always feasible. The leader (subject) stays hard.

Scope: this resolves the PARALLEL and (D012-scoped) cadence strong-beat
dissonance cases at pinned degrees. The CROSSING aspect named in the title is
a soft cost, not made hard here; the residual free-tail crossing is tracked by
[[0044-episode-upper-voice-undercrosses-bass-bar12-seam]] (now unblocked). The
strong-beat dissonance at episode bar 11 of the seed-3331 audition
([[0052-episode-strongbeat-dissonance-not-prevented]]) no longer reproduces.
Falsifiable fixtures: `tests/episode_solver_test.py::CheckSolveEpisodePair`
(`check_rejects_pinned_parallel_fifths`,
`check_rejects_pinned_unprepared_strong_dissonance`,
`check_free_follower_routes_around_parallel`).
