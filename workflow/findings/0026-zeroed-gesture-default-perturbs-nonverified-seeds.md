---
id: 26
slug: zeroed-gesture-default-perturbs-nonverified-seeds
severity: medium
disposition: open
scope: subject_generator, tools/lab
rules: [D013, A005]
blocked_by: []
---

# The "byte-identical at bias 0" guarantee was only verified on seeds 42/2026; seeds 7/13 regressed by one hard error

## Repro

```
python tools/compose_cli.py briefs/v1_freude_c.yaml --seed 42 --seed 7 --seed 13 --out output/examples_freude
# seed 42: 1 error (was 0 in output/n6_check)
# seed  7: 1 error (was 0 in output/n6_check)
# seed 13: 1 error  -- parallel_perfect at 93/4: parallel fifths 185/8->93/4: 67/60 -> 71/64
```

The verified zero-error batch is frozen at `workflow/baselines/n6_check`
(originally cut to the gitignored `output/n6_check` at the N6
seam-contract commit, since moved under version control): all five seeds -- C 42/7/13, Am 99/2026 -- report
`Faults: 0 error(s)` in their traces. A fresh compose on current `main`
gives a DIFFERENT `.note` for C_13 (and C_7, C_42) and one hard error
where there was none.

## Cause (suspected)

Two commits landed after the n6_check batch:

1. **N7 (head gestures wired-but-zeroed).** The completed.md entry
   claims ".note/.mid byte-identity verified on seeds 42/2026" -- seeds
   7 and 13 were never checked. Ruling 3's wire-but-zeroed protocol
   promises byte-identical v8 output until a weight moves; if the
   gesture path perturbs the RNG draw or candidate-pool order even at
   bias 0 for some seeds, that promise is broken.

2. **The lab `gesture_pool_bias` default `0` -> `0.0`.** The
   completed.md entry claims "seed 42 .note hash-equal to output/n6_check
   after the 0.0 change" -- again only seed 42.

Either change could be the culprit; neither was verified on the seeds
that regressed. A012/A005 (RNG in planner, determinism in executor)
makes any pool-order or draw-order perturbation seed-dependent, so a
42/2026 spot-check cannot stand in for the batch.

## What this finding asks

1. Establish whether bias 0 is genuinely a no-op for ALL seeds (hash
   every seed of both calibration briefs against n6_check), not a
   spot-check. If not, the gesture instantiation/ranking must be inert
   at bias 0 by construction, not by luck.
2. Re-derive the zero-error guarantee for the full five-seed batch on
   `main`, or document the residual fault as a known regression with an
   owner.

This was found while preparing the public release (the n6_check pieces
were chosen as the README's verified examples precisely because a fresh
compose no longer reproduces zero faults).
