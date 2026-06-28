---
id: 116
slug: sg-generate-max-attempts-test-monkeypatch-stale
severity: low
scope: tests/sg_generate_test.py (check_generate_honours_max_attempts), src/subject_generator/generate.py
rules: []
blocked_by: []
disposition: implemented
---

# `check_generate_honours_max_attempts` is inert — its `_attempt_pair` stand-in predates the `clamp_span` parameter

## Repro / evidence

On `master` (commit `492e47f`), unrelated to any 3-voice change:

```
python -m pytest tests/sg_generate_test.py::check_generate_honours_max_attempts -q
...
src/subject_generator/generate.py:1100: TypeError
TypeError: check_generate_honours_max_attempts.<locals>.<lambda>()
           got an unexpected keyword argument 'clamp_span'
```

The test substitutes a one-argument `lambda a: _attempt_pair(brief=..., attempt=a,
clamp_span=...)` for the per-attempt callable, but `generate.py:1100` now invokes
that callable with a `clamp_span` keyword (added with the #0074 per-voice compass
clamp). The stand-in's signature was never updated, so the test raises a
`TypeError` before it can assert anything: it is **inert**, not merely failing —
it has been proving nothing since the clamp landed.

Discovered while running the byte-identity guards during the 3-voice excision
(`s/excise-3voice`); `generate.py` has zero diff vs `master` there, confirming the
failure is pre-existing and independent of the excision.

## Fix direction

Update the test's stand-in to accept (and ignore, or assert) the `clamp_span`
keyword so it matches the live `_attempt_pair` call site — then confirm the test
actually exercises the max-attempts cap (it must fail if the cap is removed).
Out of scope for the 3-voice excision; filed so the inert test is not left silent.

## Resolution

Implemented 2026-06-28 (branch `s/fix-clamp-span`). The monkeypatched stand-in in
`check_generate_honours_max_attempts` now mirrors the live `_attempt_pair` call
site — `lambda brief, attempt, clamp_span: None` — so the per-attempt callable
accepts the `clamp_span` keyword `generate.py` passes. It still returns `None`
(every attempt force-fails), so the test genuinely exercises the cap: `generate(
max_attempts=3)` gives up after 3 and raises the "within 3 attempts" assertion.
Falsifiable as before (remove the cap and the `pytest.raises` fails). The full
suite is now green (was 1 failed / 1017 passed).
