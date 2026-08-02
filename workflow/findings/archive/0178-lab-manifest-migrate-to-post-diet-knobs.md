---
id: 178
slug: lab-manifest-migrate-to-post-diet-knobs
severity: low
disposition: implemented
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

## Resolution (2026-08-01)

Migrated the manifest, the manual and the test to the post-diet taxonomy, and
re-pointed `tools/leap_sweep.py` at the surviving lever.

### What was measured (the finding's own numbers were partly wrong)

- The repro says "9 failed". Re-measured on `s/drain`:
  `pytest tests/lab_core_test.py -q` gave **11 failed / 17 passed**.
- The repro's error line names `kopfmotiv_quality_threshold`. The FIRST key
  `build_manifest` actually died on is `stepwise_bonus`
  (`lab_core.get_at`, manifest.yaml:183, the countersubject group) — the
  manifest is walked in file order and the countersubject group precedes the
  kopfmotiv group.
- The finding lists three removed curated keys. There are **five** dead curated
  entries, not three: `stepwise_bonus`, `kopfmotiv_quality_threshold`,
  `kopfmotiv_top_k`, `subject_step_weight`, `complementarity_min`.
- The finding says only "add the `stepwise_weight` anchor; retire the two step
  anchors". `parse_manual` in fact carried **19 orphan anchors** (118 anchors
  total): the 5 above plus `fugue_weights.0-5`, `invention_weights.0-5`,
  `gesture_mode_congruence_weight` and `reject_crossed_minor_second` (the last
  two were deleted / hardened by the diet, §2.5 and §2.6). MANUAL.md now
  carries 100 anchors and 0 orphans.
- `tools/leap_sweep.py` was not mentioned by the finding at all, and was
  **silently broken**: `_write_override` set `subject_step_weight` and
  `stepwise_bonus`, neither of which `sg_constants.py` reads any more, leaving
  `stepwise_weight` at its default 40 in every generated override. The sweep's
  whole S axis had become inert — all twelve rows would have measured the same
  calibration.

### What changed

- `tools/lab/manifest.yaml`: deleted the four dead curated entries; renamed
  `subject_step_weight` -> `stepwise_weight`, label "stepwise weight
  (subject + CS)", min 0 / max 80 / step 5, curated in the `subject_line`
  widget ONLY. Rewrote the `countersubject` and `subject_pair` notes, which
  still described the merged CS step knob and the six-element pair-scoring
  weight vectors as things the lab can turn.
- `tools/lab/MANUAL.md`: deleted the 17 orphan paragraphs; added one
  `stepwise_weight` anchor merging the `subject_step_weight` and
  `stepwise_bonus` prose and saying plainly that it is one lever driving both
  voices (subject scaled by the affect's `step_bias`, CS flat). Rewrote the
  pair-scoring panel intro and dropped the three "on-screen note also wrong"
  qualifiers, which pointed at the `reject_crossed_minor_second` paragraph
  being deleted.
- `tests/lab_core_test.py`: `fugue_weights.0` -> `line_span_soft_target` in the
  `scan_rest` assertion, now also asserting `curated is False` so the check
  cannot pass on a curated entry; the leap-knob check iterates
  `("stepwise_weight", "leap_bonus")` and additionally rejects the retired
  names; new `check_manifest_dedup_by_knob_id_across_all_groups`; both
  `try/except pytest.skip("...unrelated MANUAL.md gap")` guards deleted (this
  migration closes the gap they excused) and the four non-ASCII comment
  characters replaced — clearing the file's L001 and L019 blockers.
- `tools/leap_sweep.py`: writes `stepwise_weight` (one key, both voices) and
  asserts the live tunables file actually carries it before writing an
  override; the dashboard preamble updated to match.

### Reject fixtures, and how each was PROVEN

Proven by replaying the pre-fix state in memory (monkeypatching
`lab_core.load_yaml` / `lab_core.parse_manual`), not by assertion:

- **Pre-fix taxonomy** (sg_tunables carrying `subject_step_weight` +
  `stepwise_bonus`, manifest curating both, manual anchoring both) is rejected
  by `check_leap_diet_knobs_curated_with_audition_ranges`:
  "stepwise_weight missing from the subject/CS widgets".
- **Partial revert** (survivor kept, `stepwise_bonus` re-added to YAML and
  manifest) is rejected by the same check:
  "stepwise_bonus was merged into stepwise_weight by the knob diet".
- **Double-emit** (`stepwise_weight` curated in BOTH the subject_line and
  countersubject widgets) is rejected by the new
  `check_manifest_dedup_by_knob_id_across_all_groups`. Note the finding's
  premise here was wrong: the pre-existing
  `check_manifest_dedup_across_groups_same_file` does **not** catch it, because
  it only inspects groups whose group-level `file` is `solver_config.yaml`. The
  fixture was run against that check first and passed; hence the new checker.
- **Curated scan leaf** (`line_span_soft_target` curated in the pair widget) is
  rejected by `check_manifest_subject_groups`: "must reach the pair widget
  through scan_rest, not as a curated entry".
- **`leap_sweep._write_override`**: pointed at a fixture `sg_tunables.yaml`
  holding the pre-diet keys only, it asserts rather than writing a dead
  override.

### Verification

- `pytest tests/lab_core_test.py -q`: **35 passed** (was 11 failed / 17 passed).
- lawcheck on all four touched files: **exit 0, no violations** (was 7:
  two L001, five L019, all in `tests/lab_core_test.py`).
- Independent sweep: over all 8 affects x {fugue, invention} (1,600 emitted
  knobs) there are 0 orphan anchors, 0 unanchored knobs, and each of the 23
  `sg_tunables.yaml` keys is emitted exactly once.

### Left undone (outside this finding's file set)

`tests/lab_manual_help_test.py` still fails, for two causes unrelated to the
knob taxonomy plus one this change introduces:

1. `_AFFECTS` lists `"full"`, but `data/rhetoric/affects/full.yaml` was deleted
   by @f97b8050 ("purge the Full affect"). `build_manifest` aborts on the
   missing file, failing four checks. Pre-existing, independent of #0178.
2. `_MISLABELLED_IDS` lists `data/rules/sg_tunables.yaml::reject_crossed_minor_second`,
   whose anchor this change deletes (the diet hardened the flag into an
   always-on rule). `check_four_mislabels_not_weight_vector` therefore flips
   from pass to fail until that id is dropped from the tuple — a one-line edit
   in a file this session was not permitted to touch.
3. `src/corpus/reference/subject_gestures.md:213` still cites the
   "kopfmotiv_top_k funnel". Stale doc reference, also outside the file set.
