---
id: 358
slug: invention-soprano-falls-below-the-bass-mid-piece
severity: medium
disposition: open
scope: planner.register, episode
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
