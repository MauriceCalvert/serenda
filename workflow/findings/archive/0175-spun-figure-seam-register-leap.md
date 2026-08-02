---
id: 0175
slug: spun-figure-seam-register-leap
severity: low
disposition: superseded
scope: src/figuration/figuration_spun_gesture.py, src/figuration/figuration_spun_cell.py
rules: [D006]
blocked_by: []
---

# The spun figure leaps > 2 octaves at a section seam on wide-reach cells (class 3, split from #0163)

Split out of finding #0163 (class 3), which is otherwise `implemented`. On some seeds the
`prelude_fortspinnung` figure voice (v0) leaps more than two octaves at a span/section seam:

```
prelude_fortspinnung 1005/Am at onset 27/16: 59 -> 84 = 25st
prelude_fortspinnung 1007/Am at onset 27/16: 59 -> 84 = 25st
prelude_fortspinnung 3331/Em at onset 143/16: 57 -> 84 = 27st
```

Amplified 2026-07-19: now that `--bars` makes long (~30-bar) pieces routine (device_schedule length
is a request), a 30-bar piece has MORE section seams, so the leaps are more audible -- e.g.
`prelude_fortspinnung` seed 1007/C `--bars 30` jumps 20st (~b12) and 19st (~b24, the G modulation
seam). Same root, more occurrences per piece.

Root cause (from #0163's 2026-07-15 analysis): the figure is seated PER-BAR near a register target
with mode-dependent lifts (`_DEVELOP_SEAT_LIFT` +12 for a descend, the bass-led lift) with **no
continuous voice-leading thread across span/block seams**, so a seam between spans of different lift
jumps the register. These are the wide-reach cells (down ~10) that seat in these keys but ride low,
then re-enter high at the next phase -- the #0163 seat gate did NOT re-draw them (those keys compose,
so their cell seats), so the seam leap survives.

## Repro

```
for seed, key in [(1005,'Am'), (1007,'Am'), (3331,'Em')]:
    r = compose({'genre':'prelude_fortspinnung','seed':seed,'home_key':key})
    v0 = sorted((n for n in r.notes if n.voice==0), key=lambda n: n.onset)
    # a consecutive v0 pair leaps > 24 semitones at a section seam
```

## Fix (deferred, ear-gated)

Thread the figure seat from the previous span's ending register (or clamp the seam leap <= an octave)
at source -- a companion to the #0163 seat rework. Operator-deferred (2026-07-15): changing the seam
register changes the figure's shape at the seam, so the operator's ear judges whether the threaded
seam is musical (E008).

## Progress (2026-07-20, ear-gated -- disposition still open)

A WITHIN-span figure-register thread landed (`figuration_spun_gesture._thread_bar_octave`, gated on
`spec.elaborate` so wtc_prelude / prelude_arch are byte-unchanged): each bar's figure is octave-clamped
toward the previous bar's last note (a rigid, shape-preserving whole-octave shift, bounded by compass),
so a bar that sweeps low is no longer followed by one re-opening high WITHIN a span. Combined with the
elaboration texture changes, this brings EVERY tested seed's worst consecutive figure leap to **<= 2
octaves** (the >2-octave leaps this finding reports -- 25-27 st -- are gone): 1007/C 24 st, 3331/Em 22,
1005/Am 16, 1007/Am 23 (--bars 30). The two largest remaining seams are **carrier swaps** (the figure
intentionally relocates soprano<->bass) -- not defects.

The CROSS-span thread (seeding each span from the previous span's ending register) was built and then
REVERTED: it introduced `exposed_second` faults on develop-heavy seeds (1005/Am, 1007/Am) for marginal
benefit, and same-carrier cross-span seams are already <= 2 octaves without it. Full cross-span
smoothing is deferred; if wanted it needs the seam-veto of [[0177]] to avoid the exposed seconds.
Disposition stays **open** pending the operator's ear on whether the residual same-carrier seams (<= 2
octaves, e.g. 1007/C's ~17 st b21->22) warrant it.

## Re-measured 2026-07-31 -- the progress note above is STALE, and this has REGRESSED

The three ORIGINAL repros are indeed gone at default length. The fault CLASS is not, and
it is now **error severity**, not a wide interval:

| repro | this finding said | today, default bars | today, `--bars 30` |
|---|---|---|---|
| 1005/Am | 25 st | 22 | 23 |
| 1007/Am | 25 st | 22 | **26** |
| 3331/Em | 27 st | 17 | 23 |
| 1007/C | -- | -- | **27** |

The 2026-07-20 note claims "1007/C 24 st ... 1007/Am 23 (--bars 30)". **Both have regressed
past two octaves since it was written.**

A 60-point sweep (10 seeds x 6 keys at `total_bars=30`) puts **8 combinations over 24 st**:
(1007,C) 27, (1007,Am) 26, (9,Am) 26, (9,G) 26, (1005,Em) 25, (1007,Em) 25, (1005,Fm) 25,
(1007,Fm) 25. Each is an ERROR-severity piece fault, e.g.
`[error] physical_leap @21 'leap 54->81 = 27 semitones exceeds the instrument's physical
ceiling 24 on voice 0'`.

### Root cause located exactly

**11 of 13 `physical_leap`s land on a figuration-span OPENING bar.** At
`src/figuration/figuration_spun_gesture.py:233-234` both threads are reset per span:

```python
prev_sup_pos: int | None = None
prev_fig_last: int | None = None    # the previous bar's last figure MIDI (0175 thread)
```

and `_thread_bar_octave` early-returns on that `None` (`figuration_spun_gesture.py:181`). So
the within-span thread that landed in the progress note above is **a no-op on the first bar
of every span**, and the support's voice-leading target resets identically -- which is why
voice 1 leaps 27 st too, not just the figure.

### This is ONE change with #0177 and #0187, in that order

The cross-span carry was built and reverted before because it introduced `exposed_second`
faults. That revert is the direct consequence of shipping the carry WITHOUT #0177's widened
parallel veto. They must land together:

1. **#0175** -- a `SpunCarry` threading each span's closing figure/support state into the
   next, replacing the two resets above (mirror `src/realizer/realize_seam.py`, which
   already has this shape on the VM route -- L017, one seam authority);
2. **#0177** -- the widened veto, WITHOUT which (1) reintroduces the exposed seconds;
3. **#0187** -- the draw-time headroom gate, which only reaches the residue (1) cannot.

Ear-gated: it changes the figure's shape at seams, and the operator's standing rule is that
ear-gated texture changes are auditioned before merging. Not landed here.

## MEASURED 2026-08-01 -- the cross-span carry is FALSIFIED: a no-op where it is needed, a regression where it acts

The build was attempted, and instrumenting `_thread_bar_octave` over every spun bar of all 11
leap-bearing combinations settled it before the code was written:

* **At all EIGHT voice-0 `physical_leap` seams the opening bar's `k_range` is `[0,0]`.** The
  drawn bar spans 17-22 st inside a 36-st figure compass and the seat centres it, so no
  whole-octave shift is legal. The carry is a provable NO-OP exactly where the fault is.
* **Where the carry CAN act there is no fault**, and on `1007/C` -- the flagship audition seed
  -- it would shift the bar-19-21 descend span down an octave (gap 19, ideal -2 clamped to -1),
  dropping that span's close from 54 to ~42 and **WIDENING the faulting bar-22 seam from 27 st
  to ~39**.

So the cross-span OCTAVE thread was not built. What was built is the seam-veto carry (tails
only) that [[0177]] needs. The remaining five `physical_leap`s are carrier swaps where voice 1
moves from a deep bass-led figure (~33) to a soprano-led support seat (~60); a role-keyed carry
cannot reach them, and `_ranked_support_positions` ranks the register band ABOVE voice-leading,
so a carried target would be outranked anyway.

### The root cause this finding never named

On `1007/C` and `9/Am` the deep span close is **produced by the within-span thread that landed
for this finding on 2026-07-20**: it octave-shifts the span's LAST bar down (k=-1) to close a
10-st intra-span seam, and thereby drops the span's close by 12 st, manufacturing the 26-27 st
leap at the next span boundary. The 2026-07-20 fix is the proximate cause of four of the eight
seams it was meant to help.

On `1005/Em|Fm` and `1007/Em|Fm` the cause is different again: the descend rosalia's within-bar
march (16 st in the final bar) against the next span's authored seat, compounded by
`_DEVELOP_SEAT_LIFT` (+12), which deliberately opens a descend span an octave high.

Both point at the same place, and it is not the seam: the figure compass is 36 st (`[53,89]`)
and the drawn cells routinely occupy 17-22 st of it, which is what leaves `k_range = [0,0]`
everywhere. The generator's own assert message already names widening that compass as the fix.
That is a SCORING change and squarely the operator's.

**Disposition stays open, and the fix direction in this finding should not be attempted as
written.**

## SUPERSEDED 2026-08-01 by [#0229](0229-drawn-cell-reach-leaves-no-octave-headroom-in-the-figure-compass.md)

This finding's fix -- thread the figure seat across span seams -- is REFUTED by the
measurement recorded above: a carry can only ask for an octave shift, and at all eight
faulting seams `k_range = [0,0]`, so no shift exists to ask for. Where it can act there is no
fault, and on the flagship seed it would widen the faulting seam from 27 st to ~39.

The fault is real and unfixed. What is closed is this finding's DIAGNOSIS: the defect is not at
the seam. It is that the drawn cell occupies 17-22 st of a 36-st figure compass, leaving no
octave to move into anywhere -- and, on four of the eight seams, that this finding's own
2026-07-20 within-span thread manufactures the leap by trading a small interior seam for a large
exterior one. Both are #0229.

Kept for its measurements; the work continues there.
