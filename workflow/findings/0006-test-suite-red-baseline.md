---
id: 6
slug: test-suite-red-baseline
severity: high
disposition: implemented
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

## Resolution

Reconciliation executed 2026-06-10. Suite now 252 passed, 3 skipped,
1 xfailed; zero failures/errors. Production code changes were limited
to: constants.py -> sg_constants.py rename (M006, import updates only,
no behaviour change) and the #0007 one-token fix in brief_resolver.py.
Everything else was test-side:

- `pythonpath = src` in pytest.ini; all tests now import bare module
  paths (`subject_generator.*`), eliminating the dual-module identity
  that broke isinstance checks (src.common.domain vs common.domain).
- Fixture builders updated to as-built signatures (IntervalVocabulary
  +min_characteristic_leap_semitones; ResolvedBrief +answer_interval,
  +exordium; KopfmotivCandidate +pitch_levels/stretto_offset/
  melodic_score; SolverContext suspension_types; solve_pitch_sequence
  returns (degrees, pitch_levels)).
- Stale behavioural expectations rewritten to as-built contracts:
  kopfmotiv span/direction/closing migrated to soft scoring;
  search_kopfmotiv pool is per-rhythm-best and seed-shuffled (order is
  not a contract; rank_candidates sorts by weighted score); solver
  contour is an endpoint constraint outside kadenz; episode HC1 blocks
  ANY immediate repeat; episode knots outside range widen it (skeleton
  authoritative); cell extraction needs 2-bar sources (CELL_MIN_DURATION
  3/4) and a leap-bearing source for pitch_reversal; cs1_transform
  label "cp_sat"; CS2 is best-effort (3-voice fugue is post-v1.1, the
  contract test skips when infeasible).
- check_susp_2bar_isolated xfail pinned to parked finding #0003 (dead
  suspension weights) — flips to pass when wired.
- subject09 fixtures (deleted with data/subjects in 8b31acd) inlined
  from git history into the tests; subject_library tests build their
  own tmp_path library.
- Hidden test_*.py files (never collected under python_files=*_test.py)
  triaged: test_key_journey_resolver.py deleted (stale duplicate of
  key_journey_resolver_test.py), test_brief_resolver.py and
  test_answer_generator.py converted to collected *_test.py/check_*
  form with stale fugue_3/scope/logger expectations fixed.
