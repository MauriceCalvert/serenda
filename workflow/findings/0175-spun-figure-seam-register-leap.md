---
id: 0175
slug: spun-figure-seam-register-leap
severity: low
disposition: open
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
