---
id: 90
slug: crossing-and-dissonance-taxonomy-forked-renderer-solver
severity: low
scope: episode/episode_renderer, episode/episode_solver
rules: [A007]
blocked_by: []
disposition: open
---

# Voice-crossing predicate and dissonance interval-class taxonomy are forked across renderer and solver

## Repro

Two related judgements are implemented independently in
`episode/episode_renderer.py` and `episode/episode_solver.py`, so a change to
one does not propagate to the other (the same hand-sync tax #0087 documents
for parallel-perfect detection).

1. **Voice-crossing / side-of predicate.** The renderer decides "is this
   voice on the wrong side of its pair" in several places by open-coded
   comparisons of realised positions and an `is_above` flag, e.g.
   `_uncrossed_opening_knots` (the `open_pos >= leader_open_pos if
   follower_is_above else open_pos <= leader_open_pos` test) and the inline
   `was_crossed` computation in `_render_repetition`. The solver makes the
   same above/below judgement from its own `is_above` inputs. There is no
   single `is_crossed(a, b, a_is_above)` primitive both call.

2. **Dissonance interval-class taxonomy.** The renderer classifies a vertical
   by diatonic interval class in `_decouple_locked_knots` (the local
   `interval_class` closure plus the hardcoded "classes 1/6 are a
   second/seventh, 4 is a fourth, the `TRITONE_PAIRS_*` set is the tritone"
   knowledge at the `knot_safe` choice point). `episode_solver.py` encodes the
   same taxonomy independently in `dissonance_at_departure` (strong-beat vs
   weak-beat dissonance, the same tritone set, the same second/seventh
   classes). The two must agree for the renderer's prevention (D010) to line
   up with the solver's cost (D010 detect), but they agree only by hand.

Both `TRITONE_PAIRS_MAJOR/MINOR` already live in `episode_solver.py` and are
imported by the renderer, so the *data* is shared; the *predicates over that
data* are not.

## Why deferred

Surfaced during the Wave-2 `episode/` hygiene split (render_episode
decomposition). Extracting these to a shared primitive requires editing
`episode_solver.py`, which was out of the render-only agent's file ownership
that wave. Filed rather than fixed so the dedup is not lost. Low severity:
unlike #0087 the two forks are not currently observed to have drifted — this
is latent hand-sync risk, not a live defect.

## Suggested fix

Promote both to single sources of truth callable from renderer and solver:
an `is_crossed(upper_pos, lower_pos)` (or `side_of`) predicate, and a
diatonic interval-class classifier returning the dissonance category
(consonance / second-seventh / fourth / tritone) keyed on the shared
`TRITONE_PAIRS_*`. Both modules then consume the one classifier, with a
falsifiable fixture per the validator rule.
