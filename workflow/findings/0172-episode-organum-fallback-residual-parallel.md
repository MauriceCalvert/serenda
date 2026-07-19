---
id: 0172
slug: episode-organum-fallback-residual-parallel
severity: medium
disposition: implemented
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

## Skipped 2026-07-18 (overnight run) -- needs a focused, operator-audited solver session

Skipped: needs an operator ear-decision on a corpus-wide organum-follower rerank that I
cannot make unattended, because the only infeasibility-free fix is a generation weight-knob
(a way_of_working hard stop).

Surface re-pinned on current master (`fughetta C/42`, mechanical): checker error
`parallel_perfect at 23 voices=(0, 1): parallel octave/unisons 183/8->23: 62/50 -> 64/52`
-- the follower (voice 1) goes D4->E4 in parallel octaves with the leader's D5->E5 into the
bar-24 Am tonic downbeat. The bar-23 episode fell to leader-aware organum.

Root pinned in code: the organum solo solve is `episode.render_follower._organum_follower`
-> `solver_path.solve_voice(hard_constraints=False)`. `solver_path` gates its ENTIRE
hard-constraint block -- including the HC3 parallel veto (lines 397-428) -- behind a single
`if hard_constraints:` (line 335). So the fallback has NO parallel avoidance whatsoever,
neither hard veto nor soft cost. In this exact case a clean alternative existed: the
follower could have gone D4->C4 (48), a consonant tenth below the leader's E5 and a chord
tone of Am, reachable by step -- CONTRARY motion, no parallel. The solo picked E4 only
because nothing penalised the parallel.

Why not fixed tonight: the finding's own fix (route the solo through `find_pair_parallels`)
is DP-solver surgery. The infeasibility-free form is a SOFT parallel COST inside the
`hard_constraints=False` path -- but (a) a soft cost is exactly the weight-knob the
way_of_working method names as a hard stop; (b) the pinned bar-24 downbeat carries a
follower FIGURE target (`arpeggiated_fourth_up`) whose downbeat pitch competes with the
parallel-avoidance preference, so making the cost reliably win requires weight-tuning I
cannot predict on paper; (c) the change reranks EVERY organum-fallback follower across the
whole imitative corpus (fugue/invention/sinfonia/ricercar/gigue/fughetta) -- an ear-gated
surface change (E008) that needs the operator's ear, not Bob's floor, to accept. Distinct
root and site from #0167 (that is the JOINT solve; this is the organum FALLBACK) -- the two
do NOT share one small fix. Left open for a focused solver session the operator can audit.

## Resolution (operator ruling 2026-07-19)

The organum fallback is **not** made parallel-clean. Cleaning it would hide a real
infeasibility -- the subject fragment at that bar genuinely cannot be developed as a
clean two-voice texture against its own pinned leader. Per the operator ("fallback must
remain as an error, with a message explaining why the failure occurred"; cf. the
standing "fallback is a sin" steer), the fix surfaces the degrade honestly instead of
papering over it:

- `episode/render_repetition_solve.py::_organum_win` now logs the fallback at **ERROR**
  level (was a silent `WARNING`), so **every** organum degrade is loud -- not only the
  bar that happens to leave a checker-visible parallel. On `fughetta C/42` bars 12, 15,
  23, 30 all fall to organum; only bar 23 left a residual parallel, so the other three
  degraded invisibly before this change.
- The ERROR message explains the **root cause** and where to fix it: no rhythmic
  transform, even with the follower's structural tones free across a full diatonic
  octave, could seat the follower against the pinned leader without a parallel-perfect or
  an unprepared strong-beat dissonance; the subject fragment is not two-voice-developable
  at this register; **fix at source** (subject generation / register seat), not in the
  episode renderer.
- The residual parallel **stays reported** by the checker (the counted error is
  unchanged; D010 keeps the checker the sole fault authority). The piece still renders so
  it remains auditionable (D015).

Verified: `fughetta C/42` (BLAS threads capped, see below) still composes -- 1 checker
error (the bar-23 residual `parallel_perfect at 23: 62/50 -> 64/52`) plus four ERROR
lines (bars 12/15/23/30) explaining each degrade. Falsifiable coverage:
`tests/episode_infeasible_fallback_test.py` now asserts the fallback is a first-class
`logging.ERROR` (reverting to `WARNING` fails the test).

### Environment note (compose reliability)

The repros only reproduce with the BLAS thread pool capped
(`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1`). Without it, on this
machine `tools/compose.py` blows up OpenBLAS memory (`Memory allocation still failed
after 10 retries` -> `bad allocation`), the worker pool is killed mid-compose, and the
crashed workers emit garbage pieces (voice-0 register overflow to pitch 100+, fault
floods, hard "FAILED" reasons). Every result under memory pressure is unreliable.
