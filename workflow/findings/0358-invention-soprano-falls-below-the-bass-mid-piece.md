---
id: 358
slug: invention-soprano-falls-below-the-bass-mid-piece
severity: medium
disposition: implemented
scope: planner.entry_planner
rules: [L021]
blocked_by: []
---

## Problem

In `invention C/1000` the soprano falls **three octaves in seven beats** and then plays *underneath*
the bass for most of a bar. Operator's ear, 2026-09-05: *"bar 33 soprano drops very low"*.

```
bar 32 beat 1.50  v0 C6 (84)     <- the soprano's peak
bar 33 beat 3.25  v0 C3 (48)     <- 36 semitones lower, seven beats later
```

Through bar 33 the two parts **swap roles**: the bass sits above the soprano at four simultaneous
attacks, by up to **15 semitones**.

| offset | soprano | bass | bass is ABOVE by |
|---|---|---|---|
| 32.3125 | 53 | 60 | 7 |
| 32.4375 | 50 | 65 | **15** |
| 32.5625 | 48 | 62 | 14 |
| 32.625  | 50 | 53 | 3 |

The same happens at **bar 27** (4 more crossed attacks). 8 of the piece's 188 simultaneous attacks
are crossed, all inside those two bars.

This is not the close and not a seam: it is mid-body, bars 27 and 33 of 37.

## Why nothing catches it

- **The checker sees it and shrugs, correctly.** `voice_crossing` is a Bach-legal WARNING
  (`checker_bach_calibration.md`), not an error, so `error_count` stays 0 and E010 never gates. The
  piece reports 2 `voice_crossing` + 2 `voice_unison` + 2 `parallel_perfect` warnings and passes.
  Bach does cross parts — briefly, by a step or two. He does not put the bass a **major tenth** above
  the soprano for half a bar. The gate's calibration is right; what is missing is a magnitude.
- **The register authority plans a home for the soprano and then does not defend it.** The piece's
  own frame (`.trace` R1) reads `home v0=71.6+/-2 ... gather {0: 70, 1: 47}`. The soprano at MIDI 48
  is **23 semitones below its own home** and 22 below the band's floor. The frame is drawn, traced,
  and silently contradicted -- L021.

## Repro

```
compose --genre invention --home-key C --seed 1000
```

37 bars, **0 errors**, 6 warnings. Read track 0 from bar 32.

## Pre-existing — NOT from the 2026-09-05 cadence work

Byte-identical across all four states composed this session: before #0352, after #0352, after the
#0347 re-mine, and after #0357's handover fix. The soprano floor is MIDI **48 at bar 33** in every
one. The close work changes bars 34-37 only; this sits at 27 and 33.

## Relation

- **#0144** (`invention-episode-figures-cross-tight-seconds`, implemented) is the same *mechanism* --
  the two hands crossing mid-figure -- at a different *magnitude*. It fixed the tight-second case; a
  15-semitone role swap is not a tight second and survives whatever that put in place. Worth reading
  first: its uncross pass (`render_knots_build`, `render_grids_register`) is the natural home for a
  fix, if it still exists in that shape.
- The register-review drain (R0.2, `b7b0d81b`) left "joint-path scalar reps" as a known residual
  class at bar 8 beat 3, bar 17, bar 28->29. Bars 27 and 33 here may be that same class or its
  sibling; that should be settled before designing a fix.
- Distinct from **#0356** (declared canon crossing reported as unplanned), which is a checker
  reporting question on a crossing the canon *intends*. Nothing intends this one.

## What a fix has to answer

The register frame already knows the soprano's band. The open question is which layer should hold the
line -- the episode/figure layer that generates the descent, or a register gate that refuses a bar
whose voices have swapped -- and whether crossing should stay a warning with a MAGNITUDE threshold
(depth x duration) promoting it to an error. Ear-gated either way: the descent may be carrying a real
sequence, and simply clamping it would flatten the line.

## Root cause (2026-09-05) — the entry grid may drop the lead an octave, and for a DEVICE nothing prices it

Not the episode layer, and not the register plan. Both crossing bars are **stretto ENTRIES in voice 0**
(`L2d Entry bar 27 / bar 33: treatment=stretto`), and the register plan is innocent: at bar 33
`_registers_for_entry` gives voice 0 `(64, 73)` against voice 1 `(41, 50)` -- cleanly separated, S10
passes with 14 semitones to spare.

The defect is in the entry SELECTION grid (`entry_planner_build._best_entry`):

```python
for delay in delay_candidates:
    for lead_drop in (0, 12, 5, 17):        # may seat the lead a whole OCTAVE down
```

and every term that could price an octave-dropped lead is switched off for a device:

1. `voice_crossing` is stripped from the fault tally for **every** entry -- development entries are
   crossing-exempt at the final gate (#0318), which is correct.
2. `crossing` and `muddy`, the two register tiebreakers, are **zeroed for `GRAIL_DEVICE_TREATMENTS`**
   (stretto, mirror stretto) so as not to second-guess the certified offset.
3. `voice_compass()` returns a keyboard's two hands' **UNION** (S001: a hand in the other's register
   is performance practice), so an octave-dropped soprano is never out of range either.

The device exemption is right about the **offset** -- that is the canon's own relationship -- and
wrong about the **octave**: `lead_drop` is a free register choice, not the device. With every term
zeroed, a `lead_drop=12` candidate wins whenever it shaves a single warning. The correlation is exact
and exclusive across seeds: every entry whose two voices get the SAME octave produces exactly 4
crossed attacks, every crossing in the piece is at such an entry, and all are strettos (seeds 1002 and
1003 have neither).

| piece | entry bar | treatment | octaves | crossed |
|---|---|---|---|---|
| invention C/1000 | 27 | stretto | `{0: 5, 1: 5}` | 4 |
| invention C/1000 | 33 | stretto | `{0: 4, 1: 4}` | 4 |
| invention C/1001 | 27 | stretto | `{0: 4, 1: 4}` | 4 |
| invention C/1001 | 33 | stretto | `{0: 4, 1: 4}` | 4 |

## The corpus sets the threshold

Bach's fifteen two-part inventions (BWV 772-786, 5795 shared attacks, from `canonical.db`): the parts
cross at **6 attacks -- 0.1%** -- nine of the fifteen **never** cross, and the deepest crossing in any
of them is **4 semitones** (median 3). The generated piece crossed at 4.3% of attacks, up to **15**.
So Bach crosses ~40x less often and never beyond a major third: a crossing deeper than 4 semitones is
not a device, an idiom or a tail-dip, it is the parts swapping roles.

## Resolution (2026-09-05)

`entry_planner_crossing.deep_inversion_count` counts verticals where the upper-role voice sounds more
than `DEEP_INVERSION_SEMITONES = 4` below the lower-role one, and it joins the entry-selection key as
`(errors, inverted, warning_count, crossing, muddy)`.

Two deliberate choices:

- **NOT exempt for a device.** A canon may cross; it may not turn upside down. The exemption that
  protects the certified offset must not also unprice the free octave.
- **Ranked ABOVE `warning_count`.** The warnings it trades against are calibrated Bach-LEGAL
  (`checker_bach_calibration.md`), whereas Bach's own inventions score **0** on this term by
  construction -- so it cannot penalise idiomatic writing, and the trade is the right way round.

Measured, `invention C/1000`, same seed, predicted then composed once:

| | before | after |
|---|---|---|
| entry octaves, bars 27 / 33 | `{0:5, 1:5}` / `{0:4, 1:4}` | `{0:5, 1:4}` / `{0:5, 1:4}` |
| crossed attacks | 8 / 188 (4.3%) | 4 / 190 (2.1%) |
| **deeper than 4 st** | **6** | **0** |
| max crossing depth | **15 st** | **3 st** |
| soprano floor | 48 | **60** |
| bar 33 soprano | 48-65 | 60-77 |

37 bars, **0 errors** both times; warnings 2 -> 4, which is precisely the designed trade. The residual
4 crossings are all <= 3 semitones -- inside Bach's own range.

**No collateral:** `duetto G/1000` and `sinfonia Am/1000` recompose **BYTE-IDENTICAL** -- the guard
changes a selection only where a candidate was actually inverted.

## Residual, recorded not chased

`duetto G/1000` still carries 3 inversions of 6-7 semitones, all at bar 33 -- a **mirror_stretto**.
Because that file is byte-identical, the guard already picked the minimum: every candidate for that
entry is inverted, which is what a mirror stretto does by construction (the two lines are mirror
images at close quarters). Milder than the invention's 15 semitones and not removable by ranking
alone; it would need the offset or the register plan to change, which is the thing the device
exemption exists to protect.

Separately: at 2.1% crossed attacks the invention still crosses ~20x more often than Bach's 0.1%,
though now only shallowly. That is a frequency question, not the role-swap this finding is about.
