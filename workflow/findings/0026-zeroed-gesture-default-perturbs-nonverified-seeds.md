---
id: 26
slug: zeroed-gesture-default-perturbs-nonverified-seeds
severity: medium
disposition: implemented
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

## Resolution (2026-06-16)

Both asks settled by composing the full five-seed batch at bias 0 (via a
`gesture_pool_bias: 0` override, live file untouched) and at the committed
bias 0.5, then hashing/erroring against `workflow/baselines/n6_check`.

### Ask 1 — is bias 0 a no-op for ALL seeds? The gesture promise HOLDS.

The gesture path is inert at bias 0 **by construction, not by luck**:

- `generate._generate_single_seed`: `if GESTURE_POOL_BIAS != 0:` guards
  the entire `gesture_seeds(...)` call, so at bias 0 (and 0.0 — `0 == 0.0`)
  it is never invoked: no rng draw, no candidate.
- `kopfmotiv.search_kopfmotiv` receives `gesture_seeds=None`; both gesture
  branches (`if gesture_seeds:` at the admission merge, and
  `if gesture_seeds and gesture_bias > 0:` at the pool promotion) are
  dead, leaving only the base v8 `rng.shuffle`. No draw is added or
  reordered.

So the wire-but-zeroed gesture promise is intact. The finding's worry that
"the gesture path perturbs the RNG draw at bias 0 for some seeds" is
unfounded — the guards are airtight.

**Why the n6_check hashes nonetheless DIFFER for all five seeds:** the
finding conflated two distinct claims — (a) gesture inertness at bias 0
(holds), and (b) byte-identity to the n6_check snapshot. n6_check is a
**stale pre-#0027 v8 baseline**. Ratified calibration that post-dates it —
#0027 Move 4's line-span SOFT cost (explicitly "output-changing for ALL
pairs") and the OD-2 stepwise/leap reweighting — intentionally change
every seed's solve. That drift is NOT a determinism bug and NOT the
gesture path; it is sanctioned calibration. n6_check should no longer be
treated as the current zero-error reference.

### Ask 2 — residual faults, documented with owners.

Batch error census (this run):

| seed     | bias 0 | bias 0.5 | owner (corrected — see note) |
|----------|--------|----------|-------|
| C_42     | 1      | 1        | stretto-entry parallel (NOT #0023) |
| C_7      | 0      | 0        | clean |
| C_13     | 0      | 0        | clean |
| Am_99    | 0      | 2        | #0023 (episode figuration) |
| Am_2026  | 0      | 1        | #0023 (episode figuration) |

- **C_42** carries 1 error at BOTH biases — `29.2 parallel octave/unison
  69/69 -> 72/72`. It is **gesture-independent** (present at bias 0).
  *Correction (verified later under #0023):* this is NOT an episode-
  interior parallel — bar 29 lies in **Entry bar 27 C stretto voice=1**, a
  stretto overlap. It is a stretto-entry coupling parallel, a class of its
  own (a post-n6_check ratified calibration commit nudged C_42's stretto
  into it). Diagnosed in #0023's "Verified diagnosis" section; wants its
  own finding unless folded into the shared realized-pitch fix.
- **Am_99 (2) and Am_2026 (1)** appear only at bias 0.5 and ARE episode-
  interior (Am_99 8.4/10.1 in Episode 7-10; Am_2026 19.1 in Episode
  16-22) — genuine #0023 instances, but introduced by the Phase-F
  figuration layer post-solve (not the soft fallback). Owner #0023.

Zero-error batch-wide is therefore NOT achievable until the realized-pitch
parallel gap is closed (the stretto-entry, episode-figuration, and #0028
gesture-vs-CS classes share it; see #0023's verified diagnosis). The
residual faults are now owned, not silent. For release examples, **C_7 and
C_13 are the reproducibly fault-free seeds at the committed config** and
should be the README's verified pieces in place of C_42.

No code change here: the determinism question is answered (inertness holds
by construction) and the faults are attributed to the existing #0023 /
#0028 findings.
