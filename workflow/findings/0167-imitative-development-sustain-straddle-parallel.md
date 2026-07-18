---
id: 167
slug: imitative-development-sustain-straddle-parallel
severity: medium
disposition: open
scope: composition_model/imitative, episode
rules: [L017]
blocked_by: []
---

# Imitative development emits a seed-dependent sustain-straddle parallel (Change 2 of #0136)

The imitative DEVELOPMENT (episodes + entries + seams) is the last generator family
that does not route its realised verticals through the shared realised-pitch parallel
authority `find_pair_parallels` (`checker/piece_checker_parallels.py:74`). It relies on
a degree-collapsed (%7) attack-sampled kernel (`episode/solver_path.py:397-416`,
`solver_pair.py:467-476`) plus `is_parallel_perfect_pair` single-vertical POINT-checks
at seams/knots. That kernel misses parallels formed at a common offset where one voice
attacks while the other sustains, and parallels whose two moves land at different attack
positions (the #0023/#0028 leak class the checker docstring itself names). On some
seeds the development therefore ships a `parallel_perfect` fault to the checker.

This was blocker 2 of finding
[#0136](0136-canon-invariant-gigue-metre.md). Blocker 1 (metre-relative running heads
in 6/8) is now fixed and the imitative gigue ships (7/8 clean); this remaining episode
parallel is the last obstacle to a fully clean gigue.

## Repro

```
python tools/compose.py --genre gigue --home-key G --seed 47
```

```
piece fault parallel_perfect at 59/8 voices=(0, 1): parallel octave/unisons 53/8->59/8: 62/62 -> 66/66
```

The fault sits in `Episode bars 5-11 G->G` (from the `.trace` section map). The `.trace`
carries **no** organum-fallback marker, so it is NOT the D015 backstop shipping residue
— the episode solve produced it directly. Because the pair solve's degree kernel already
vetoes a parallel unison (class 0) at coincident attacks, the surviving parallel is a
genuine sustain-straddle (or a `solver_path` single-voice-path parallel), i.e. a
NON-LOCAL property the per-attack-vertical DP check cannot catch locally.

## Fix

Change 2 of `docs/Tier4_Specs/gigue_0136_closure.md` §2.2: route each realised-vertical
surface of the imitative development through `find_pair_parallels` with source-prevention
(widen-or-throw locally), matching the proven `realizer/realize_parallel_filter.py`
pattern. Note the diagnosis above sharpens the scope beyond the spec's `solver_pair` core:

- The `solver_pair` HC3 migration (degree {0,4} → realised-MIDI {0,7}) fixes the P5/d5
  conflation and reduces organum falls, but its `both_move` gate still cannot see a
  sustain-straddle — so it may NOT clear this exact fault.
- The likely fix site is `solver_path` (the single-voice path, which P2's analysis flags
  as needing a signature redesign to thread realised pitch) or a seam surface. **Pin the
  exact surface** (per-seed `.trace` + which solver rendered the episode) before
  implementing, rather than applying the broad `solver_pair` rewrite speculatively.

## Cost / gating

The migration re-auditions the whole imitative corpus (fugue, invention, sinfonia,
ricercar all hit the episode path). It is an ear-gated change (E008; operator judges by
audition). The gigue is auditionable at 7/8 without it. Scoped as a deliberate
follow-up, not bundled into the metre-relative-heads landing.

## Skipped 2026-07-18 (overnight run) -- signature redesign, not an overnight change

Skipped: needs an operator decision (and ear-audit) on a signature redesign of the joint
solve's parallel kernel that the finding itself flags -- too large and too coupled to write
unattended without a tweak-and-recompose loop the way_of_working method forbids.

Root pinned in code (independent of re-pinning the seed): the joint solve's parallel veto is
in TWO places -- `solver_pair.py:467-476` (the pair DP, `both_move` gate) and
`solver_path.py:397-428` (the single-voice-vs-frozen-leader DP, `f_dir != 0 and l_dir != 0`
gate). Both compute the interval DEGREE-collapsed (`(a - b) % 7`, `PERFECT_INTERVAL_CLASSES`)
and both fire ONLY when the follower and leader each MOVE at the sampled attack. A
sustain-straddle -- one voice attacks while the other sustains across the shared common
offset -- has no simultaneous move at any attack sample, so neither kernel can see it. The
checker's `find_pair_parallels` (realised-MIDI, all common offsets) does; the joint-solve
kernels do not. This is the #0023/#0028 leak class the checker docstring names.

Why not fixed tonight: closing it requires the joint DP to evaluate the REALISED surface at
all common offsets (thread realised-MIDI verticals through the inner loop, or route each
candidate through `find_pair_parallels`) -- the "signature redesign" §Fix already names. That
is a hot-loop rewrite of a tightly-coupled counterpoint DP, re-auditions the whole imitative
corpus (E008), and carries a high risk of a feasibility follow-on fault: a stricter joint
veto makes MORE episodes fall to the leader-aware organum fallback, which is precisely the
residual-parallel path of #0172. I could not predict the clean musical result on paper, so
per the one rule I did not write it. Distinct site from #0172 (this is the JOINT solve; that
is the organum FALLBACK) -- they do NOT share one small root fix, contrary to the batch
assessment's grouping. Left open for a focused, operator-audited solver session; the gigue
remains auditionable at 7/8 without it.
