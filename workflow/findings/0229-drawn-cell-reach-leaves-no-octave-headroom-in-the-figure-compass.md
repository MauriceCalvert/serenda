---
id: 0229
slug: drawn-cell-reach-leaves-no-octave-headroom-in-the-figure-compass
severity: medium
disposition: open
scope: src/figuration/figuration_spun_gesture.py, src/grammar (cell scoring), src/figuration/melody_core
rules: [L021, D005]
blocked_by: []
---

# The drawn cell occupies 17-22 st of a 36-st figure compass, so no seam can ever be repaired by octave

Supersedes [#0175](0175-spun-figure-seam-register-leap.md) and
[#0187](0187-spun-applied-dominant-register-leap.md). Both filed a SEAM defect and proposed a
seam fix; measurement (2026-08-01) refuted both fixes and traced them to one cause neither
named, which is not at the seam at all.

## The measurement

Instrumenting `_thread_bar_octave` over every spun bar of all 11 leap-bearing combinations in a
60-point sweep (10 seeds x 6 keys, `prelude_fortspinnung`, `total_bars=30`):

> **At all EIGHT voice-0 `physical_leap` seams the opening bar's `k_range` is `[0,0]`.**

`k_range` is the set of legal whole-octave shifts: down underflows the compass, up overflows it.
The drawn bar spans **17-22 semitones** inside a **36-semitone** figure compass (`[53, 89]`), and
the seat centres it -- so there is exactly one born-in octave and NO shift is available.

That single fact kills both filed fixes:

* **#0175's cross-span carry is a provable no-op** at every one of those eight seams, because a
  carry can only ever ask for a shift and no shift is legal. Worse, where it CAN act there is no
  fault, and on `1007/C` it would drop the bar-19-21 span's close from 54 to ~42 and **widen the
  faulting seam from 27 st to ~39**.
* **#0187's draw-time headroom gate is infeasible**: enumerating every kopfmotiv candidate over
  all 60 points, requiring headroom on every spun bar leaves **14 of 60 with no seatable cell**
  (`generate_subject_cell` asserts and the genre stops composing -- an error becomes a crash), and
  its weakest form still leaves 4 of 60. Where it passes it accepts a candidate ranked 5th-14th,
  rewriting the subject of nearly every piece.

A gate cannot select for a property the candidate pool does not contain. That is the L021 shape:
the infeasibility is at the DRAW, and it must be fixed at source rather than screened for
downstream.

## The two contributing mechanisms, both measured

1. **The within-span thread manufactures four of the eight leaps.** On `1007/C` and `9/Am` the
   deep span close is produced BY `_thread_bar_octave` -- the fix that landed FOR #0175 on
   2026-07-20. It octave-shifts a span's LAST bar down (k=-1) to close a 10-st intra-span seam,
   dropping that span's close by 12 st and creating the 26-27 st leap at the next boundary. It
   trades a small interior seam for a large exterior one.
2. **`_DEVELOP_SEAT_LIFT` (+12) compounds the rest.** On `1005/Em|Fm` and `1007/Em|Fm` the
   descend rosalia marches 16 st within its final bar against the next span's authored seat,
   and the lift deliberately opens a descend span an octave high.

## Fix direction (operator's, because it is a SCORING change)

The generator's own assert message already names it: widen the figure compass, or score cells on
their REACH so a 17-22 st cell is not drawn into a 36-st compass in the first place. Either
changes which cell is drawn, so the ear judges -- but unlike #0187's gate it changes the
candidate POOL rather than filtering a pool that cannot satisfy the filter.

Worth measuring first, cheaply: what compass would leave every drawn cell one octave of headroom,
and how many of today's cells would a reach score reject?

## Reject fixture (E007)

A cell whose bar span exceeds `compass - 12` must be rejected at DRAW with a message naming the
reach and the compass -- and the corpus of shipped genres must still compose, which is precisely
what #0187's version of this gate failed (14 of 60 crashed). The fixture is therefore two-sided:
the reach rule fires on a too-wide cell, AND every shipped genre still yields a seatable cell.

## Provenance

Found 2026-08-01 building the coupled #0175 + #0177 + #0187 change. #0177's veto was real and is
built (see that finding); these two were not, and the measurement that refuted them is recorded
in each.
