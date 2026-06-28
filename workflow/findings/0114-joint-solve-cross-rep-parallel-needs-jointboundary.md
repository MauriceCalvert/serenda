---
id: 114
slug: joint-solve-cross-rep-parallel-needs-jointboundary
severity: medium
scope: src/episode (solve_episode_joint, render_repetition)
rules: [D010, D013, D008]
blocked_by: []
disposition: superseded
---

# The joint solve has no cross-rep boundary veto — a foundation final can parallel into the next rep

## Repro

sinfonia consort, the per-rep joint-3 solve (`solve_episode_joint`,
`src/episode/solver_pair.py:930`). A `walking` / `filler` foundation voice's
realised FINAL vertical can form a parallel perfect into the NEXT repetition's
pinned (transposed-skeleton) opening. The in-rep joint veto (parallel-perfect
HC3, `solver_pair.py:1198`) fires only on verticals INSIDE the rep's merged grid;
rep N+1's opening is fixed and outside rep N's grid, so the seam parallel is
invisible to it. Flagged in the F4b build note
(`docs/Tier3_Design/contrapuntal_function_model.md`) as a checker-owned residue.

`parallel_perfect` is a `PIECE_ERROR_KIND` (`common/constants.py:57`), so this is
a hard fault on the consort — a faultless sinfonia (the `#0113` acceptance)
requires it be zero.

## Cause

`solve_episode_pair` already prevents this at source for K=2 via `PairBoundary`
(`solver_pair.py:162`, termination veto `:705-719`): it rejects a final vertical
that parallels into the next rep's pinned opening, and the follower's soft last
knot guarantees a non-paralleling final vertical exists. `solve_episode_joint`
takes NO boundary argument — the prevention was never generalised from the pair
to K voices when approach A landed.

## Fix (at source, D010 prevent — not a downstream repair)

Generalise `PairBoundary` to a `JointBoundary` over K voices (each voice's
next-rep opening MIDI + base_pos, with the shared root_pc / scale frame) and
thread it into `solve_episode_joint`'s termination (`_pick`, `solver_pair.py:1396`)
so the chosen final vertical may not parallel into the next rep's opening for ANY
voice pair, measured on the realised (`base_pos + pl`) frame. Build the boundary
from the next rep's transposed-skeleton opening (known at plan time), exactly as
the pair path does. No post-hoc suppression (D008).

## Relation

Component of the seven-path build
[[0113-development-noodles-needs-direction-and-conversation]] (phaseb2.md §4 M5 /
§7 G8). Builds on the clean register layer
[[0111-instrument-capability-must-be-upstream-input]] (the realised frame the
boundary check measures in).

## Superseded

`solve_episode_joint` was excised on 2026-06-28 (branch `s/excise-3voice`): the
operator ruled three-voice texture a failure and the composer is 2-voice again.
There is no joint solve left to add a cross-rep boundary check to.
