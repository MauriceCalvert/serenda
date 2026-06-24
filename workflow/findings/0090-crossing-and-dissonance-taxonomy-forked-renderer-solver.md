---
id: 90
slug: crossing-and-dissonance-taxonomy-forked-renderer-solver
severity: low
scope: episode/episode_renderer, episode/episode_solver
rules: [A007]
blocked_by: []
disposition: implemented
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

## Resolution

Behaviour-preserving (the byte-identity guard stayed 6 passed / 1 skipped).
Both forks were confirmed to encode the SAME boundaries before unifying, so the
dedup is exactly equivalent to the open-coded logic it replaces -- no latent
drift was found.

New leaf module `src/episode/voice_leading.py` (imports only `enum` + its own
data -- verified a leaf, never importing any `solver_*`/`render_*` module, so
the import graph stays a DAG):

- `is_crossed(pos, other_pos, pos_is_above) -> bool` -- the single
  voice-crossing / side-of predicate. Returns `pos < other_pos` when
  `pos_is_above`, else `pos > other_pos`. Equality is NOT a crossing (strict
  `<`/`>`), matching every replaced site.
- `dissonance_class(upper_degree, lower_degree, mode) -> DissonanceClass`
  (`CONSONANCE` / `SECOND_SEVENTH` / `FOURTH` / `TRITONE`). Tritone takes
  precedence (an inverted aug-4/dim-5 keeps its tritone identity); the rest read
  the diatonic interval class `(upper - lower) % 7`. Captures CLASSIFICATION
  only -- each caller keeps its own strong/weak-beat and cost policy.
- `TRITONE_PAIRS_MAJOR`/`TRITONE_PAIRS_MINOR` moved here as their canonical home
  and re-exported by `solver_types.py` (hence the `episode_solver` facade), so
  every importer (`render_knots`, `solver_*`, `joint_tractability`, tests)
  resolves the identical frozenset objects unchanged (identity confirmed through
  both re-export hops).

Crossing sites now calling `is_crossed`:
- `render_knots._uncrossed_opening_knots` -- both the `uncrossed` seed test and
  the `cand_ok` candidate-shift test (`not is_crossed(...)`).
- `render_repetition._render_repetition` -- the `was_crossed` log gate.
- `solver_costs.voice_crossing_cost` -- `is_crossed(follower_pl, leader_pl,
  not is_above)` (its `is_above` is the leader's side); the depth/weight stays.

Dissonance-classification sites now calling `dissonance_class`:
- `render_knots._decouple_locked_knots` (`knot_safe`) -- the strong-beat
  second/seventh rejection (`cls == SECOND_SEVENTH`) and the tritone rejection
  (`cls == TRITONE`); the octave (`ic == 0`) and parallel-fifth (`ic == 4`)
  policy stays local.
- `solver_costs.dissonance_at_departure` -- `CONSONANCE` returns 0; the tritone
  surcharge rides only on `cls == TRITONE`; the strong/weak-beat branch is
  untouched.

Equivalence confirmation: the renderer's `interval_class` and the solver's
`(follower_degree - leader_degree) % 7` are the same diatonic class; the
solver's `CONSONANT_INTERVAL_CLASSES = {0,2,4,5}` is the exact complement of
`{1,6}` (second/seventh) ∪ `{3}` (fourth); the tritone pairs `{4,7}` (major) /
`{2,6}` (minor) carry class 3/4 and so never collide with the `{1,6}` bucket,
making the two checks disjoint and the new precedence order behaviour-neutral.
The two forks therefore agreed byte-for-byte before unification.

Falsifiable fixture: `tests/voice_leading_test.py` sweeps `is_crossed` against
verbatim copies of all three replaced crossing tests across the position space
(and pins equality-is-not-a-crossing), and `dissonance_class` against an
independent reference taxonomy across the degree space; each guard ships a
`check_*_rejects_*` mutant (an off-by-one `<=` flip of `is_crossed`; a
fourth-as-consonant fold of `dissonance_class`) that the guard must reject,
proving the comparison is live.
