---
id: 0324
slug: consort-mix-test-stale-after-recorder-duo-level-db
severity: low
disposition: open
scope: tests/consort_mix_test.py, data/consorts/baroque_recorder_duo.yaml
rules: []
blocked_by: []
---

# consort_mix_test asserts recorder-duo unity levels, but the consort now seats the bass at -7 dB

`check_load_splits_into_two_surfaces` loads `baroque_recorder_duo` and asserts
`mix.levels == (0.0, 0.0)` with the comment "no level_db in the descriptor -> both
voices seated at unity". Commit `6a5bfea1` (2026-08-21, "baroque_recorder_duo --
bass level_db -7.0, tighter duck fill") added `level_db: -7.0` to voice 1 of that
consort **intentionally**, but did not update the test — so the test's premise is
now false and it fails: `assert (0.0, -7.0) == (0.0, 0.0)`.

Found at the commit gate for the organ-reverb room (unrelated change); recorded so
it is not lost.

## Repro
```
.venv/Scripts/python.exe -m pytest -q tests/consort_mix_test.py::check_load_splits_into_two_surfaces
# FAILED: assert (0.0, -7.0) == (0.0, 0.0)
```

## Direction (not a spec)
The test's intent is the **default-to-unity** rule (a voice with no `level_db`
seats at 0 dB). Since `baroque_recorder_duo` now carries an explicit `level_db`,
point that assertion at a consort that genuinely omits `level_db` (or a fixture),
so it keeps testing the default rather than being edited to expect `-7.0` — which
would no longer exercise the default at all. The -7.0 seat itself is intended and
should stand.
