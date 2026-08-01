---
id: 0247
slug: spun-register-leap-battery-red-on-master
severity: medium
disposition: open
scope: tests/spun_applied_dominant_test.py, src/figuration/figuration_spun_seat.py
rules: [E003, E009]
blocked_by: []
---

# `check_figure_has_no_gross_register_leap` is red on `master`: one seed of three, by 3 semitones

## Repro

From the MAIN checkout at `72b02898`, clean tree, no local changes:

```
.venv\Scripts\python.exe -m pytest tests/spun_applied_dominant_test.py -q \
    -k check_figure_has_no_gross_register_leap
```

```
1 failed, 8 deselected
  assert worst <= 24, f"seed {seed}/{key}: figure leaps {worst} st (> 2 octaves)"
  AssertionError: seed 1007/C: figure leaps 27 st (> 2 octaves)
```

Measured across all three seeds the test walks (it stops at the first failure, so the other
two are not otherwise visible):

| seed / key | worst leap | at onset | pitches | leaps over 24 st |
|---|---|---|---|---|
| 1007 / C | **27 st** | 167/8 | 54 -> 81 | 1 |
| 3331 / Em | 23 st | 135/8 | 55 -> 78 | 0 |
| 1005 / Am | 23 st | 347/16 | 60 -> 83 | 0 |

One seed, one leap, three semitones over a 24-semitone bound. The other two sit one
semitone under it.

## Not a regression from the divergence-study branch

Verified before filing, because the failure surfaced during that branch's test gate: the
test composes `prelude_fortspinnung`, which none of that branch's changes touch, and it
fails identically on the main checkout at `master` with a clean tree. The branch's own gate
was otherwise 302 passed.

## The question this poses, which is not "raise the bound"

The test's own docstring says a carrier swap is the only legitimate wide seam and "it stays
within two octaves". 1007/C exceeds that by three semitones at exactly one seam.

Two readings, and they lead opposite ways:

1. **The engine regressed** and the seat is producing a wider swap than the design allows,
   in which case the 27-semitone leap is the defect and the bound is right.
2. **The test is stale.** 1007/C is one of the pieces the operator auditioned and
   **APPROVED** on 2026-08-01, with its two `physical_leap` errors accepted explicitly on
   the grounds that they are a playability bound and not an audible one. If the approved
   rendering contains this seam, then a 24-semitone assertion is asserting something the ear
   has already overruled, and repointing it is the fix (the #0230 pattern).

These cannot both be true and the difference matters: one is an engine fix, the other a test
fix. Deciding it needs the operator's ear on that seam specifically, not a bound adjusted
until the suite goes green -- which is the failure mode E009 and the way-of-working document
both exist to prevent.

Do not raise the constant to 27 to clear the red.
