---
id: 30
slug: full-brief-seed-13-infeasible-and-expensive
severity: low
scope: data/genres, subject_generator/generate
rules: []
disposition: wontfix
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

## Resolution (wontfix — isolated; no generator/config change warranted)

Isolated 2026-06-16 with #0029's `--max-attempts` cap. Two ground-truth
runs (`gesture_sweep.py --probe briefs/full.yaml --seed 13
--max-attempts {1,2}`) both fail with **`AssertionError: No piece-clean
pair within N attempts from seed 13`** — the OUTER `generate()` gate
(generate.py), at ~67s/attempt. The Repro above quotes "No subjects
survived across 1 seeds"; that message is from `_generate_raw` and does
NOT fire here. Correction: subjects DO survive — `_generate_single_seed`
returns pairs; every pair is then rejected by `_attempt_pair`'s per-pair
gate (the D013/R015 statement walk and/or the line-span safety ceiling).

This settles both asks:

1. **Config vs generator.** Neither. The failure is per-pair, not a
   structural dead-end: at bias 0.5 the full-vocabulary pool leads with
   gesture heads whose CS coupling hits D013 in the statement walk (the
   #0028 mechanism), so no pair survives within budget; at bias 1.0 the
   finding already observed a plain subject renders. seed 13 is therefore
   FEASIBLE in principle (bias 1.0) — its bias-0.5 death is the #0028
   gesture-vs-CS coupling collapse, surfaced maximally by `full` (the
   loosest possible affect, admitting all 23 heads). A config tweak
   (stretto/archetype) would only shift WHICH seeds happen to dodge the
   coupling; it would mask, not fix. The real fix is #0028 ask 1.

2. **Expensive infeasibility / seed-invariant fast-fail.** The premise is
   false for the current generator. Seed-INVARIANT dead-ends (empty
   `km_patterns`, empty kopfmotiv pool) make `_generate_single_seed`
   return None, which makes `_generate_raw` `assert False, "No subjects
   survived"` — crashing on attempt 0, NOT paying the retry budget. Only
   PER-PAIR faults (seed-variant: D013, span) cost multiple attempts, and
   routing around those is exactly what the D015 budget exists for. There
   is no expensive seed-invariant path to short-circuit, so the proposed
   `generate()` fast-fail would be speculative machinery for a condition
   that already fails fast. Declined.

Actions taken (proportionate to a LOW throwaway-brief finding):
- `briefs/full.yaml` now documents seed 13's bias-0.5 infeasibility, names
  the cause (#0028), and points to `--max-attempts` (#0029) for bounding
  it — so the test bed is not a silent trap.
- No change to `generate()` (ask 2 declined) and no `full` genre rewrite
  (ask 1: masking declined).

The real cause is tracked by **#0028**; the diagnostic slowness is
mitigated by **#0029** (landed). Nothing further is owed here.
