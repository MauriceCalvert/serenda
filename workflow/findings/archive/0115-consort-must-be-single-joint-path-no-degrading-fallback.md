---
id: 115
slug: consort-must-be-single-joint-path-no-degrading-fallback
severity: medium
scope: src/episode (render_repetition, render_free_tail, render_middle)
rules: [D008, D015]
blocked_by: []
disposition: superseded
---

# The consort render still has degrading fallbacks — joint-3 must be the single path

## Thesis (operator, 2026-06-28; the fallback-is-a-sin ruling)

Fallbacks and post-generation fixes of any sort are forbidden. The func-gated
joint-3 solve must be the SINGLE 3-voice consort path (verify `path=joint3`). If a
solution cannot be found, bail gracefully — a loud diagnostic, never a degraded
render.

## Repro / current state

For a consort repetition, `_render_repetition`
(`src/episode/render_repetition.py`) runs a degrading cascade:
joint-3 (`render_middle._solve_three_voice_joint`, `render_middle.py:398`)
→ on infeasible, pair + REACTIVE LAYER (`render_middle._layer_middle_voice`,
`:249` — the approach-B afterthought OD-1 retired) → on infeasible, ORGANUM
(`_organum_follower`, `hard_constraints=False`, which suppresses the hard
counterpoint vetoes). The free tail carries the same organum fallback
(`render_free_tail.py`). Each is a degrading ALTERNATE generation path — the
texture the operator hears is then not the one the model meant.

## Fix (at source, D008 / D015 — single path, graceful bail)

On the consort branch (`is_consort`, `driver.py:833`) DELETE the reactive-layer
and organum fallbacks. The only path is `_solve_three_voice_joint`. Feasibility is
made a property of the skeleton + compass — planner-owned, made authoritative by
[[0111-instrument-capability-must-be-upstream-input]]: every direction / motivic /
tessitura lever is a SOFT cost that cannot cause UNSAT, and the only hard set is
the counterpoint vetoes + the compass bound + pinned structural knots. On a true
`None` from the joint solve, surface a loud diagnostic (the section, phrase,
function row, conflicting pins) and bail cleanly — D015 permits aborting an
unrecoverable rep (no legal vertical) when the alternative is a forbidden
degrading fallback. No degraded notes. The 2-voice keyboard pair path
(`solve_episode_pair`) is untouched and byte-identical.

The soft-knot window escalation
(`render_solve._solve_with_window_escalation`) is NOT a degrading fallback and
STAYS: every window yields a hard-constraint-clean result — it is search within
the one solve, widening a SOFT knot (`#0054`), not a second generation path.

## Relation

Component of the seven-path build
[[0113-development-noodles-needs-direction-and-conversation]] (phaseb2.md §4 M1).
Enforces the operator fallback-is-a-sin ruling and couples
[[0114-joint-solve-cross-rep-parallel-needs-jointboundary]] (the seam parallel the
single path must close at source rather than via the deleted fallbacks).

## Superseded

The three-voice consort path (`solve_episode_joint` plus the reactive
`render_middle` interior layer) was excised on 2026-06-28 (branch
`s/excise-3voice`): the operator ruled three-voice texture a failure, so there is
no consort joint path to make single. The composer is 2-voice; `render_middle`
is renamed `render_follower` and keeps only the 2-voice follower prep.
