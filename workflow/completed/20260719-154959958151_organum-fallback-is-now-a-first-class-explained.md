## 2026-07-19 (15:49) — Organum fallback is now a first-class explained ERROR (finding 0172)

Operator ruling 2026-07-19: the episode organum fallback must not be silenced
or cleaned -- it must surface as an error with a message explaining why the
failure occurred, so the infeasibility is fixed at source ("fallback is a sin").

Finding 0172 (fughetta C/42): the leader-aware organum fallback
(episode/render_repetition_solve.py::_organum_win) previously logged a silent
WARNING and shipped a piece whose only visible symptom was whichever bar
happened to leave a checker-visible residual parallel. On fughetta C/42 bars
12, 15, 23, 30 all fall to organum, yet only bar 23 left a parallel, so three
of four degrades were invisible.

Change (diagnostic only -- zero notes altered, .note byte-identical, A005 held):
- _organum_win now logs at ERROR (was WARNING), firing once per degraded episode.
- The message explains the root cause (no rhythmic transform, even with the
  follower's structural tones free a full diatonic octave, could seat the
  follower against the pinned leader without a parallel-perfect / unprepared
  strong-beat dissonance; the subject fragment is not two-voice-developable at
  this register) and names the fix site (subject generation / register seat,
  not the episode renderer).
- The residual parallel STAYS reported by the checker (D010 keeps the checker
  the sole fault authority; the counted-error total is unchanged: still 1).
- The piece still renders for audition (D015).
- tests/episode_infeasible_fallback_test.py now asserts the fallback is a
  first-class logging.ERROR (reverting to WARNING fails the test).

Verified (BLAS threads capped -- see below): fughetta C/42 composes to 32 bars
/ 359 notes / 1 error (the bar-23 residual 62/50->64/52) + 3 warns, with four
ERROR lines (bars 12/15/23/30). Targeted test passes (2 passed). validate.py OK.

Finding 0167 (gigue G/47): RE-SCOPED, repro is STALE. On current master
(d0310e9) gigue G/47 fails earlier -- "note at onset 1/32 (voice 0): duration
1/32 off the 1/16 grid" -- never reaching the episode; no organum, no 59/8
parallel. A post-diagnosis commit (subject-scorer refactor f00bfe9 / kopfmotiv
d0310e9) changed the gigue subject. Also, reading solver_pair, its both_move
HC3 on the merged grid is EQUIVALENT to the checker's consecutive-vertical test
for a plain both-move parallel, so the claimed straddle cannot be reconstructed
from code alone. 0167 is blocked on a fresh repro (or fixing the gigue 1/32
subject defect first); left open with the diagnosis recorded.

ENVIRONMENT (compose reliability): the repros only reproduce with the BLAS
thread pool capped (OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1).
Without it, tools/compose.py blows up OpenBLAS memory ("Memory allocation still
failed after 10 retries" -> "bad allocation"), the worker pool is killed
mid-compose, and crashed workers emit garbage pieces (voice-0 register overflow
to pitch 100+, fault floods, hard FAILED). Every result under memory pressure
is unreliable.
