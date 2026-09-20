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

## Re-confirmed 2026-09-20 (findings drain), still red, fourth case named

Run on master `f744e336`: `4 failed, 61 passed in 378s`. The finding's "(and one more in the same
file)" is **`check_a_leap_lands_where_the_family_lands[1007-C]`**. The full set:

```
FAILED tests/solo_line_line_test.py::check_a_leap_lands_where_the_family_lands[1007-C]
FAILED tests/solo_line_line_test.py::check_a_cell_opens_where_the_family_opens[1007-C]
FAILED tests/solo_line_line_test.py::check_a_cell_opens_where_the_family_opens[1009-F]
FAILED tests/solo_line_line_test.py::check_a_seed_no_line_joins_is_rare_and_says_so[1009-F]
```

The `no_line_joins` case is **not** a band drift like the other three -- it is 102 of 200 seeds
refused against an asserted ceiling of 10:

> `1009: 102 of 200 seeds carry no line -- no line leaves window 251 (bar 84) for the one after
> it: every cell the family offers there ends where nothing the family plays can follow, or
> leaves the bar without one of its two anchors`

That is the structural hole the cello-prelude design already carries (one line forced to touch two
anchor pitches with nothing guaranteeing it can, which blocked S14.7.2, S16.4 and S17.6 in one
day). The operator's 2026-09-19 redirection -- model the surface as two woven voices rather than
one line over rolling chords -- would DISSOLVE it rather than patch it, so widening the band now
would launder the very thing that redirection is meant to remove.

**Disposition unchanged: open, and still the cello prelude's.** Left red deliberately; this note
exists so the next drain does not re-diagnose it. The drain took no other action on it.
