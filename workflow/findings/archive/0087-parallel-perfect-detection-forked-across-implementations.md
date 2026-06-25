---
id: 87
slug: parallel-perfect-detection-forked-across-implementations
severity: medium
scope: checker/piece_checker, figuration, episode/episode_solver, subject_generator/solver
rules: [A007, D013]
blocked_by: []
disposition: implemented
---

# Parallel-perfect detection is implemented three to four times, one fork drifted

## Repro

The "do these two voices move into a forbidden perfect (unison/octave/fifth)"
predicate exists in at least four independent implementations:

1. `checker/piece_checker.py` `is_parallel_perfect_pair` — the documented
   authority. Semitone classes `{0, 7}` (`PIECE_PERFECT_SEMITONE_CLASSES`),
   MIDI inputs, `% 12`, correctly distinguishing octave (12) from unison (0).
2. `figuration/figuration_renderer.py` `_walk_parallel` — re-implements the
   same MIDI predicate with the perfect set hardcoded inline as `(0, 7)`.
   Called by `gait_renderer.py` and `ground_renderer.py`. Agrees with (1)
   **by coincidence**, not by construction.
3. `subject_generator/solver.py` `_build_parallel_forbidden_pairs` — a third
   implementation on **degree classes** (`% 7`, perfect set `(0, 4)`),
   knowingly weaker (the comment near `solver.py` documents that the
   realised-pitch D013 check was deliberately moved to selection-time
   because the degree-class form misses sustain-masked common offsets).
4. `episode/episode_solver.py` HC3 — yet another inline degree-class check
   using a local `PERFECT_INTERVAL_CLASSES = {0, 4}`.

The defect is latent drift: change the perfect-class definition at the
authority and forks (2) and (4) silently do not follow.

## Fix (canonical)

`_walk_parallel` is the same MIDI-domain predicate as the authority and
takes the already-split `(prev_a, prev_b, this_a, this_b)` signature — make
it **delegate** to `is_parallel_perfect_pair`, deleting the inline `(0, 7)`.
The degree-class forks (3), (4) are a *different* (deliberately weaker)
predicate operating pre-realisation; they stay, but their perfect-class
literal must come from one named constant, not be re-typed inline. The fork
between "realised-pitch authority" and "degree-class approximation" is
intentional and documented — do not flatten it; only remove the *accidental*
re-implementations and inline literals.

## Falsifiable guard

A test asserting `_walk_parallel(a,b,c,d) == is_parallel_perfect_pair(a,b,c,d)`
across the interval space; it must reject a reintroduced inline `(0, 7)` that
diverges from the authority.

## Resolution

Behaviour-preserving (engraved-score byte-identical; the byte-identity guard
stayed 6 passed / 1 skipped throughout).

- `figuration/figuration_renderer.py` `_walk_parallel` now DELEGATES to
  `checker.piece_checker.is_parallel_perfect_pair` (mapping its already-split
  `(prev_bass, prev_fig, this_bass, this_fig)` arguments to the authority's
  `(a1=fig, b1=bass, a2=fig, b2=bass)` upper/lower verticals), deleting the
  inline `(0, 7)` re-implementation. The gait and ground renderers call
  `_walk_parallel` with the same `(bass, upper, bass, upper)` argument order,
  so its public signature is unchanged and those callers are untouched. The
  delegation is byte-identical in the real call domain (the figure always
  sounds at or above the bass, so the authority's `abs(a-b)` and the former
  signed `(fig-bass)` agree).
- The degree-class forks stay as the deliberately weaker pre-realisation
  predicate (NOT flattened). Their only defect was the re-typed inline literal
  in `subject_generator/solver.py` `_build_parallel_forbidden_pairs`, now the
  module-private named constant `_PERFECT_DEGREE_CLASSES = frozenset({0, 4})`.
  `episode/episode_solver.py` already sourced its degree-class set from the
  named module constant `PERFECT_INTERVAL_CLASSES` (re-used by
  `joint_tractability.py` within the episode package), so it carried no inline
  literal and stays module-private.

Falsifiable guard shipped at `tests/figuration_walk_parallel_delegation_test.py`:
it sweeps the full 4-tuple interval space asserting `_walk_parallel` equals the
authority and would reject any reintroduced divergent inline predicate, plus a
positive control (an open rising fifth is detected) so the equality is not
vacuous.
