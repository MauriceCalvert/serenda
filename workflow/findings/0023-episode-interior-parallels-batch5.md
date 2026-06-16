---
id: 23
slug: episode-interior-parallels-batch5
severity: high
disposition: open
scope: episode
rules: [D013, D010, R014]
blocked_by: []
---

# Episode-interior parallel perfects (incl. voice unisons) on the v1_5 batch

## Repro

```
python tools/compose_cli.py briefs/v1_2_klage_am.yaml --seed 2026 --out output/v1_5
# invention_Am_2026: 3 errors, all parallel_perfect INSIDE episodes
```

The 6 criterion-2 errors of this batch (frozen at
`workflow/baselines/v1_5`; originally cut to the gitignored `output/v1_5`)
— the post-S1-verdict batch,
gesture_pool_bias 0.5) are a class the zero-error N6 batch did not
exhibit — D013 parallels at sixteenth offsets INSIDE episode bodies,
not at seams:

- Am_2026 6.2 (episode 5-7): 53/53 -> 55/55 — parallel UNISONS, the
  voices on the same pitch.
- Am_2026 13.2 (episode 12-15): 71/59 -> 69/57 (octaves).
- Am_2026 17.2 (episode 16-22): 72/72 -> 70/70 (unisons again).
- C_42 6.4: 50/69 -> 48/67 (fifths, voices crossed).
- C_7 29.1: 67/60 -> 48/55 (fifths, 27.75 -> 28.0).
- (retired by the #0024 re-cut: C_13 24.2, 67/60 -> 71/64 — the
  denser episode tail re-solved that span cleanly; 5 errors remain
  at the SAME onsets as the first cut.)

The N6 seam contract HELD: zero seam-class errors batch-wide; the
seam vetoes fired and traced. The new subjects (the S1 verdict
changes pool composition for every seed) simply exercise episode
solves the old material never reached.

## Suspected mechanism (to verify before fixing)

The episode solver's hard pairwise constraints normally exclude
parallel perfects between follower and resampled leader; when the
hard solve fails, the renderer's SOFT leader-aware fallback
(hard_constraints=False, #0008 class 4) re-solves with parallels
merely priced — under sufficiently constrained knots the cheapest
line can still buy one. The unison pairs (53/53, 72/72) additionally
suggest the soft path lets the follower sit ON the leader (interval
class 0 at distance zero), which the knot-level rules exclude for
KNOTS but not for free positions. Diagnose which path produced each
error (the fallbacks are currently not traced — add D003 trace lines
while diagnosing), then fix at source (D010): the soft fallback
should keep parallel-perfect PAIRS hard even when other pairwise
blocks soften, or the cost must be set so one parallel can never win.

## Context

Found while cutting output/v1_5 (N8). Acceptance for the v1.5 close
("zero criterion-2 errors batch-wide") is not met until this class is
fixed; the sixth listening proceeds with the dashboard visible and
the fix is the follow-up milestone.

## Cross-evidence: the class fires with gestures OFF (#0026, 2026-06-16)

The #0026 investigation composed the five-seed batch at `gesture_pool_bias
0` (gesture path provably inert — `generate` guards `GESTURE_POOL_BIAS !=
0`). Freude **C_42 still reports one error at bias 0**:
`29.2 parallel_perfect -- parallel octave/unison 69/69 -> 72/72` — an
episode-interior parallel UNISON, exactly this finding's class (cf. the
53/53->55/55 / 72/72->70/70 signatures above). This is decisive for the
fix direction: the bug is NOT gesture-coupling (that is #0028) and NOT
calibration per se — it is the episode solver's soft leader-aware fallback
admitting a parallel unison/perfect at a free position, independent of how
the subject pair was generated. A post-n6_check ratified calibration
commit merely shifted C_42's episode solve into this pre-existing bug. The
at-source fix (keep parallel-perfect PAIRS hard in the soft fallback, or
price them so one can never win, AND forbid the follower sitting ON the
leader at free positions, not just at knots) must be episode-solver-side.
