---
id: 492
slug: solo-line-opening-share-tests-red-at-integration
severity: medium
scope: tests/solo_line_line_test.py (the cello prelude's opening-cell and line-join share bands)
disposition: open
rules: []
blocked_by: []
---

# Four `solo_line_line_test` cases are red on master, integrated that way

## Problem

`master` at `9d76aa95` -- the cello-prelude S17/S18 integration of 2026-09-19 -- carries four
failing tests. Found by the #0490 session, which rebased onto that tip and ran the suites; confirmed
NOT to be that session's by checking out `9d76aa95` itself with its two commits removed and running
the file there:

```
FAILED tests/solo_line_line_test.py::check_a_cell_opens_where_the_family_opens[1007-C]
FAILED tests/solo_line_line_test.py::check_a_cell_opens_where_the_family_opens[1009-F]
FAILED tests/solo_line_line_test.py::check_a_seed_no_line_joins_is_rare_and_says_so[1009-F]
(and one more in the same file)
4 failed, 61 passed
```

Every failure is the same shape -- a measured share falling just outside its asserted band, by one
to three parts in a hundred:

```
assert low <= share <= high
assert 0.786101045886349 <= 0.7813116370808678      # short by 0.0048
assert 0.23616636920839998 <= 0.22614588906723737   # short by 0.0100
assert 0.23616636920839998 <= 0.2097918096545413    # short by 0.0264
```

## Why this is a finding and not a fix

The cello-prelude work is live and these are its own bands: S17 generalised the pedal clock off one
piece's habit and S18.6/S18.9 changed how the line decomposes, so the shares the tests pin moved
with the design. Whether the right answer is to re-measure the bands against the new decomposition
or to treat the drift as a regression in the line is a judgement only that session's context can
make -- silently widening a band would launder a real change into a passing test, and narrowing the
line to hit the old share would be worse.

It is recorded here rather than repaired because the repair belongs to the cello prelude, and
because a red suite on `master` must not be discovered a third time by a session that has nothing
to do with it.

## Repro

From a checkout at or after `9d76aa95`:

```
.venv\Scripts\python.exe -m pytest tests\solo_line_line_test.py -q
```

## Not caused by #0490

`4a85b118` (the carried interior cadence) touches `cadence_*`, `brief_*`, `domain_brief`,
`domain_development`, `base.py` and `data/genres/invention.yaml`. It sets
`carry_interior_cadence` on the invention alone, and with the flag false every other genre's
cadence draw is byte-identical. The invention composes byte-identically across the rebase, and the
four failures reproduce at `9d76aa95` with `4a85b118` and `f23595de` absent.
