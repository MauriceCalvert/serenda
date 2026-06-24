---
id: 87
slug: parallel-perfect-detection-forked-across-implementations
severity: medium
scope: checker/piece_checker, figuration, episode/episode_solver, subject_generator/solver
rules: [A007, D013]
blocked_by: []
disposition: open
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
