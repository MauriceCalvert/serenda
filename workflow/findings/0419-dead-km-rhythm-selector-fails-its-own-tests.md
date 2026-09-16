---
id: 419
slug: dead-km-rhythm-selector-fails-its-own-tests
severity: low
disposition: open
scope: theory.rhythm_km_templates, theory.rhythm_km_ratio, data/rhetoric/km_rhythm_templates.yaml
rules: []
blocked_by: []
---

# The km rhythm selector has no caller and fails its own tests on master

Filed 2026-09-16 during SG Session 4, which retired the joint subject path
(`docs/Tier3_Design/sg_engaging_subjects_solution.md` §5). Found at its test gate; not caused by it.

**What is wrong.** `tests/km_metre_relative_test.py` fails 3 of its 10 checks on master `0a62339d`, identically
with and without Session 4:

- `check_running_4_4_L2_reproduces_authored`: 11 patterns come back where the six authored templates are expected,
  and the first is `[1/8, 1/8, 1/8]`, which the authored list does not open with.
- `check_running_6_8_L2_serves_six_metre_native_heads`: 11 heads against the 6 expected.
- `check_unrepresentable_cell_throws`: the 12/8 one-bar running cell no longer raises.

**Why nothing noticed.** `theory.rhythm_km_templates.enumerate_km_rhythm_patterns`, with `km_zone_admits` and
`theory.rhythm_km_ratio`, has had no production caller since the old kopfmotiv engine was deleted (`128812bf`,
2026-08-19). Session 4 deleted `km_template_catalogue`, the module's last live accessor (read only by the joint
path's `head_rhythms`). The whole km catalogue is now unread by any composer or sweep: both modules,
`data/rhetoric/km_rhythm_templates.yaml` and this test.

**Suspected root, not measured.** The selector returns more, finer patterns than the tests were written for
(`docs/Tier4_Specs/gigue_0136_closure.md` Change 1). The 1/16-bearing heads suggest that the duration vocabulary it
admits widened after the tests were written; `ef95fa76` (2026-08-03, "the demisemiquaver is composable again") is the
candidate. With no caller, the drift went unseen.

**What a fix touches.** Retiring the catalogue removes `src/theory/rhythm_km_templates.py`,
`src/theory/rhythm_km_ratio.py`, `data/rhetoric/km_rhythm_templates.yaml`, `tests/km_metre_relative_test.py`, the
`sg_constants` KM constants and `km_max_notes_offset` tunable that nothing else reads (`KM_MIN_NOTES` is still read
by `src/corpus/tools/subject_extract.py`), and the docs that describe the catalogue as consumed
(`data/rhetoric/_readme.md`, `data/rhetoric/affects/_readme.md`, `src/theory/_readme.md`, the gigue spec). Repairing
the selector to its tests instead would serve no consumer.

## Repro

```
.venv\Scripts\python.exe -m pytest -q tests\km_metre_relative_test.py
```

3 failed, 7 passed on master `0a62339d` (and on `s/sg-retire-joint-path`).
