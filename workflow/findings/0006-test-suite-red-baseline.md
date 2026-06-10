---
id: 6
slug: test-suite-red-baseline
severity: high
disposition: open
scope: tests
rules: [D008]
blocked_by: []
---

# Test suite red at baseline: 70 failed, 12 errors

## Repro

At commit 9dba632 (and unchanged by the docs-only step-0 commit):

```
PYTHONPATH=src python -m pytest -q
# -> 70 failed, 144 passed, 12 errors
```

(Without `PYTHONPATH=src` the run dies at collection: src modules
import `subject_generator.*` rooted at src/, tests import
`src.subject_generator.*` rooted at the repo root. There is no
conftest.py or pytest.ini pythonpath setting that records the intended
invocation.)

## Breakdown (grouped)

- ~50 errors/failures: `IntervalVocabulary.__init__() missing
  'min_characteristic_leap_semitones'` — test fixture builders predate
  the field.
- `KopfmotivCandidate.__init__() missing 'pitch_levels',
  'stretto_offset', ...` — fixtures predate the per-candidate stretto
  offset (subject_plan tail).
- `SolverContext.__init__() got unexpected keyword 'allow_suspensions'`
  — solver API moved on.
- `score_pair_sequenceability() missing 'metre'`.
- `FileNotFoundError: data/subjects/subject09.yaml` — fixture data file
  no longer in repo.
- M006 duplicate-filename check fails legitimately:
  `src/common/constants.py` vs `src/subject_generator/constants.py`
  (subject_plan named it sg_constants.py; as-built kept constants.py).
- Behavioural assertions that may be stale expectations OR real
  defects, each needing individual disposition: kopfmotiv first-note
  ordering (now template-based), empty cell catalogue, missing
  pitch_reversal cell, episode_solver (2), key_journey_resolver (1),
  `ModuleNotFoundError: src.domain` (path drift in one test).

## Why it matters

CLAUDE.md mandates a full green suite before every commit. With a red
baseline the gate is unsatisfiable and silently stops protecting
anything (D008: the fix belongs at the source, not as per-commit
triage).

## Resolution path

One reconciliation pass: update stale fixtures to as-built signatures
(no behaviour changes to the frozen-at-v8 subject generator), restore
or regenerate missing fixture data, add a conftest.py/pytest.ini
pythonpath so the suite runs without environment folklore, and for
each behavioural failure decide stale-test vs real-defect (real
defects become their own findings).
