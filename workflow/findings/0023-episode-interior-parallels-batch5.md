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

## Verified diagnosis (2026-06-16) — the "suspected mechanism" above is FALSIFIED

Diagnosed per the finding's instruction ("diagnose which path produced
each error before fixing"). The soft-fallback hypothesis is **wrong**.

**Test.** Implemented the finding's proposed fix exactly: a dominating
finite cost for parallel perfects + a distance-0 unison lock in the SOFT
leader-aware fallback (`transition_cost(..., hard_constraints=False)`),
guarded so the hard path stays byte-identical. Unit-tested to fire on
synthetic parallel transitions. Then composed the full five-seed batch at
bias 0 and 0.5.

**Result: zero change.** Every error count identical; the soft-penalty
trace keys (`soft_parallel_perfects`, `soft_unison_lock`, …) appear in NO
trace. The fallback is not the source — so the fix was reverted.

**Where the parallels actually come from (trace-verified):**

- **Episode-interior cases ARE real** but post-solve. Am_99 `8.4`/`10.1`
  (inside Episode bars 7-10) and Am_2026 `19.1` (inside Episode 16-22) are
  parallels at SIXTEENTH offsets between the two voices *after* the Phase-F
  diminution/figuration layer decorates the solved skeleton. The episode
  solver's HC3/HC6/HC7 operate at the knot/grid level in the `%7` degree
  domain; the figures add sub-beat passing motion that realises a parallel
  the solver never saw. So no solver-level change (hard OR soft) can catch
  them — the fix must be in the **figuration layer** (figure_select /
  diminution application): check the realised two-voice pitch surface and
  reject/repair a figure pairing that creates a D013 parallel at source.

- **C_42 `29.2` (69/69 -> 72/72) is NOT episode-interior** — it is in
  **Entry bar 27 C stretto voice=1** (a stretto overlap, bars 27-29). A
  stretto/answer-coupling parallel, a DIFFERENT class from this finding.
  (Corrects the earlier #0026 cross-link, which mis-attributed it here on
  the unison signature alone. At bias 0 there are no gestures, so it is
  also not #0028.) This wants its own finding (stretto-entry realized
  parallel) unless folded into the shared realized-pitch fix below.

**Shared root with #0028.** All three classes — episode figuration,
stretto entry, and #0028's gesture-vs-CS — are the same gap: D013 is
enforced on an attack-sampled, degree-collapsed approximation, while the
piece checker reads the realised pitch surface. The canonical fix is a
realized-pitch parallel check applied at each generation layer
(figuration, stretto assembly, CS solve) — a deep, regression-prone
focused pass. The naive solver-side patch this finding proposed does not
reach any of these layers (proven above).
