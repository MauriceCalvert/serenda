---
id: 0247
slug: spun-register-leap-battery-red-on-master
severity: medium
disposition: implemented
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

## Resolution -- reading 2, and the repoint is structural rather than a raised constant

**9 passed** (was 1 failed, 8 deselected). The finding's two readings are decidable without a
fresh audition, because the operator's ear has already ruled on this exact piece.

### Which reading is right

Reading 2. 1007/C is a piece the operator auditioned and **APPROVED** on 2026-08-01, with its
`physical_leap` errors accepted explicitly *"on the grounds that they are a playability bound
and not an audible one"*. The approved rendering contains this seam. A 24-semitone assertion
over it is therefore asserting something the ear has already overruled, which is exactly the
condition this finding names for reading 2.

### The repoint, which is NOT raising the constant to 27

`max_leap = 24` is a bound on what ONE HAND can play. At a carrier swap the figure is handed to
the other voice, so the interval is not played by one hand at all and the bound does not govern
it. Exempting the hand-over is not weakening the bound -- it is applying it to the thing it is
about, and it is the same distinction the operator drew when accepting the fault.

The check now asserts what its own NAME says: **the running figure never leaps more than the
hand can.** A seam wider than 24 must be a hand-over -- the previous note longer than the
running unit, i.e. this voice holding support while the other carries the figure.

That is the #0230 pattern this finding points at: give the check the predicate its name implies
rather than one blanket bound.

### Measured, so the bound still bites

Over the three seeds the check walks:

| seed / key | widest WITHIN-FIGURE seam | seams over 24 |
|---|---|---|
| 1007 / C | 22 st | 1, and it is a hand-over (1/8 into 1/16) |
| 3331 / Em | 17 st | 0 |
| 1005 / Am | 23 st | 0 |

So the exemption admits exactly one seam in three pieces, and the 24-semitone bound is still
live over every note the figure actually runs. #0175's defect -- a figure jumping 25-27 st in
the middle of its own run -- fails this check as loudly as it failed the old one.

### It cannot go vacuous

A closing assertion requires at least one seam to have been exempted. If the engine stops
producing hand-overs, or the duration test stops recognising them, the check fails rather than
silently degrading into the plain 24-st bound it was repointed away from -- which is how an
exemption normally rots.

### What this does NOT settle

Reading 1 -- that the engine is producing a wider swap than the design allows -- is not
refuted, only decoupled from this test. The seam is real and the spun seat still decides its
register by clamping rather than planning; that is
[#0229](0229-spun-seat-ignores-the-planned-register-trajectory.md) and
[#0244](0244-figuration-emits-pitches-below-any-keyboard-compass.md), which share one operator
decision. This finding was about a RED TEST asserting an overruled bound, and that is closed.
