---
id: 30
slug: full-brief-seed-13-infeasible-and-expensive
severity: low
scope: data/genres, subject_generator/generate
rules: []
disposition: open
blocked_by: []
---

# briefs/full.yaml seed 13 is infeasible at bias 0.5 and burns the full 30-attempt retry budget (~4 min) before raising

## Repro

```
python tools/gesture_sweep.py --probe briefs/full.yaml --seed 13
# (live default gesture_pool_bias 0.5)
# -> AssertionError: No subjects survived across 1 seeds. All
#    (Kopfmotiv, rhythm) combinations were INFEASIBLE or failed the pair
#    quality gate. Try a different archetype, affect, or relax stretto.
```

Observed in the #0028 full-vocabulary sweep (`workflow/gesture_sweep_full.md`):
`b=0.5 seed=13 FAILED: ... No subjects survived`. At `gesture_pool_bias`
1.0 the SAME seed instead returns a plain (non-gesture) subject
(`selected=- errors=None`) -- so the failure is bias-dependent. Before it
raises at 0.5 the probe consumes ~258s CPU: `generate()` grinds through all
`MAX_PAIR_ATTEMPTS = 30` derived-seed attempts, each a full kopfmotiv
search + continuation solve, before it can conclude the seed is dead.
Other seeds complete in ~30s.

## Cause (to isolate)

Two open questions:

1. **Config vs generator.** `briefs/full.yaml` uses the `full` test genre
   (`data/genres/full.genre.yaml`): `stretto: expected`, `archetype_bias`
   spanning all five archetypes (incl. chromatic/sequence), `mixed` contour
   and `mixed` rhythmic_archetype via the `Full` affect. That is a looser,
   less-calibrated combination than the real briefs. The seed-13 +
   bias-0.5 path may simply over-constrain (a stretto-viable, pair-clean
   subject does not exist for that derived-seed family) -- a config
   property of the test bed, not a generator defect. The first step is to
   confirm whether tightening the `full` genre (e.g. `stretto: optional`,
   or a narrower archetype_bias) makes seed 13 feasible; if so, fix the
   brief and close.

2. **Expensive infeasibility.** Independent of (1): when a seed is
   genuinely infeasible, the retry funnel cannot tell "needs attempt 12"
   from "will never succeed," so it pays the full 30-attempt cost. Reducing
   the GLOBAL retry count is the wrong fix -- it is the D015 substitution
   budget and is load-bearing for legitimately hard seeds (cutting it turns
   slow-success into fast-failure across the batch). The right lever is a
   fail-FAST on SEED-INVARIANT structural dead-ends: if an attempt exhausts
   with, e.g., an empty kopfmotiv pool (a condition the per-attempt seed
   variation -- pool shuffle, archetype, journey, bars -- cannot change),
   short-circuit instead of re-running 29 doomed full searches. This must
   apply ONLY to seed-invariant failures; per-pair faults (D013, line span)
   that the retry exists to route around must keep retrying.

## What this finding asks

1. Isolate seed 13: config (tighten the `full` genre / brief) vs generator
   dead-end. If config, fix the brief and close.
2. If the expensive-infeasibility path is real beyond the test bed, add a
   seed-invariant structural fast-fail to `generate()` so a dead seed does
   not pay the full retry budget. Do NOT reduce `MAX_PAIR_ATTEMPTS`.

## Severity

Low: it is the throwaway `full` audition brief, not a real calibration
brief, and only one of five seeds. But it wastes minutes per dead seed and
muddies the sweep, so it is worth isolating before `full` is used as a
standing audition bed. See #0029 for the tool-side retry cap that mitigates
the slowness for the diagnostic without touching the pipeline.
