# Frozen evidence baselines

These batches are **version-controlled evidence** for open findings. They
were originally cut to the gitignored `output/` tree; they are kept here so
the findings that cite them do not depend on regenerable scratch.

Do not regenerate or overwrite these in place — they are the trusted
reference points the findings compare *against*. If a finding closes, its
baseline may be removed in the same commit that flips the disposition.

| baseline | cited by | what it is |
|----------|----------|------------|
| `n6_check` | [0026](../findings/archive/0026-zeroed-gesture-default-perturbs-nonverified-seeds.md) (implemented) | verified zero-error batch from the N6 seam-contract commit — five seeds (C 42/7/13, Am 99/2026), all `Faults: 0` |
| `v1_5`     | [0023](../findings/archive/0023-episode-interior-parallels-batch5.md) (implemented) | post-S1-verdict batch (gesture_pool_bias 0.5) exhibiting the interior-parallels error class |
