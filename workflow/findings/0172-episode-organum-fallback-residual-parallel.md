---
id: 0172
slug: episode-organum-fallback-residual-parallel
severity: medium
disposition: open
scope: episode
rules: [D013, R014, D015]
blocked_by: []
---

# An episode that falls back to leader-aware organum leaves a residual parallel octave the checker reports

When the episode repetition solver cannot find a transform pair that jointly solves
against the pinned leader even at a full-octave follower window, it degrades to
`leader-aware organum` (solo follower, hard blocks off) and leaves the residual
verticals to the checker (D015: log and continue, do not abort). On a stretto-genre
piece whose subject is chosen by full-subject stretto richness (the enumerate-and-rank
selection, `subject_generator.generate_stretto_rank`), that residual can include a
`parallel_perfect` error the piece never clears.

This is orthogonal to subject selection: the strettoable subject SURFACES it, but the
root is the episode solver's inability to place the follower cleanly against that
subject's fragment material, so it organum-fills and eats a parallel.

## Repro

`python tools/compose.py --genre fughetta --home-key C --seed 42`

- Ships the strettoable subject `[1,5,3,4,5,2,7,1,6,3,2]` (enumerate-and-rank).
- The bar-23 episode logs: `Episode bar 23: no transform pair admits a clean joint
  solve against the pinned leader even at a full-octave follower window; fell back to
  leader-aware organum (solo follower, hard blocks off). Residual verticals are left to
  the checker (#0069/#0054, D015).`
- `checker.piece_checker: piece fault parallel_perfect at 23 voices=(0, 1): parallel
  octave/unisons 183/8->23: 62/50 -> 64/52` (1 error).

The parallel is present whether the interior-entry seam reseat (#0173's sibling fix) is
on or off, and is absent for the non-strettoable first-passer subject (0 errors) -- so it
is caused by the strettoable subject's episode material meeting the organum fallback, not
by the seam reseat.

## Fix direction (not built)

The organum fallback is the last line of D015 defence and correctly does not abort; the
gap is that its residual is not parallel-vetoed. Route the organum follower through the
same parallel-avoidance authority the joint solve uses (`find_pair_parallels`, the #device
parallel-veto root) so a solo-follower fill still shifts off a parallel perfect where an
octave window allows, and only leaves a residual when genuinely boxed in. Failing that,
widen the joint-solve transform-pair search for stretto-fragment episodes so the organum
fallback fires less often. Either is episode-solver work, a separate coupled space from the
subject generator.
