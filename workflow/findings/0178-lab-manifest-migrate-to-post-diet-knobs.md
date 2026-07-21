---
id: 178
slug: lab-manifest-migrate-to-post-diet-knobs
severity: low
disposition: open
scope: tools/lab
rules: [A007]
blocked_by: []
---

# Lab manifest + lab_core_test still name pre-diet subject-generator knobs

## Repro

```
$ python -m pytest tests/lab_core_test.py -q
...
AssertionError: Curated knob 'kopfmotiv_quality_threshold' in data/rules/sg_tunables.yaml ...
9 failed
```

`build_manifest` throws (and ~9 lab_core_test cases fail) because
`tools/lab/manifest.yaml` and `tests/lab_core_test.py` still reference
subject-generator tunables the knob diet removed or renamed on 2026-07-21
(`s/sg-knob-diet`, `docs/Tier3_Design/subject_generator_knob_diet.md`):

- removed curated keys: `kopfmotiv_quality_threshold`, `kopfmotiv_top_k`,
  `complementarity_min`
- renamed: `subject_step_weight` + `stepwise_bonus` → the single `stepwise_weight`
- moved out of `sg_tunables.yaml`: `fugue_weights` / `invention_weights`
  (now diagnostic-only literals in `subject_scorer.py`), which
  `check_manifest_subject_groups` still expects to surface via `scan_rest`.

The lab reads `sg_tunables.yaml`, so ANY change to that file breaks the lab
until it is migrated — there is no lab state consistent with both the old and
new key set. The operator has scheduled a full lab rewrite (directive
2026-07-21: "ignore lab, it will be rewritten"), so the diet deliberately left
`tools/lab/` and `tests/lab_core_test.py` pristine rather than half-migrating
them. This finding records the migration the rewrite must fold in.

## Fix

As part of the lab rewrite, update `tools/lab/manifest.yaml`,
`tools/lab/MANUAL.md` (knob anchors), and `tests/lab_core_test.py` to the
post-diet knob taxonomy:

- drop the three removed curated knobs;
- replace the two step knobs with one `stepwise_weight` (add its MANUAL.md
  anchor; retire the `subject_step_weight` / `stepwise_bonus` anchors);
- drop the weight-vector `scan_rest` expectation — the vectors are no longer
  in `sg_tunables.yaml`.

The authoritative survivor list is
`docs/Tier3_Design/subject_generator_knob_diet.md` §4 (23 keys).
