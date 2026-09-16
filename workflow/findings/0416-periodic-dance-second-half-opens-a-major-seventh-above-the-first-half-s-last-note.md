---
id: 416
slug: periodic-dance-second-half-opens-a-major-seventh-above-the-first-half-s-last-note
severity: medium
disposition: open
scope: gait (the periodic form's second-half entry seat; module not yet traced)
rules: [R014]
blocked_by: []
---

# A periodic dance's second half opens a major seventh above the first half's last note

Filed 2026-09-16 from the #0402 Bob -> Chaz checkpoint. Bob, reading blind, named it in all three
pieces he was given, unprompted, and ranked it the worst moment of one of them.

## Problem

The upper voice leaps UP A MAJOR SEVENTH, onto a leading tone, across the join into the second half:

| piece | the join | leap |
|---|---|---|
| sarabande Am/1000 | E4 (bar 15) -> D#5 (bar 16) | +11 semitones |
| sarabande Am/1003 | E4 (bar 11) -> D#5 (bar 12) | +11 semitones |
| sarabande Am/1022 | E4 (bar 13) -> D#5 (bar 14) | +11 semitones |
| bourrée Am/1003 | E4 (bar 8) -> D#5 (bar 9) | +11 semitones |
| bourrée Am/1008 | E4 (bar 8) -> D#5 (bar 9) | +11 semitones |

Measured on master `9c932ab1` plus the #0402 build (which touches only the final bar's soprano). Bob
first heard it on the `a3c63223` composes of 1003 / 1022 / bourrée 1003, where the same join sat at
bars 9-10, 11-12 and 8-9; #0346 has since re-sized the pieces and the join moved with them, unchanged.

Same pitches, same interval, in two metres and five seeds. The first half ends its line on E4; the
second half, opening towards the dominant, seats its first note on D#5 without pricing where the
previous half left the voice. R014 ranks a leap of a seventh among the ugly melodic intervals, and the
landing note is a leading tone approached from a seventh below.

**Not caused by #0402.** Composed on `a3c63223` and on the #0402 build, these bars were byte-identical.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre sarabande --home-key Am --seed 1000 --seed 1003 --seed 1022 --no-pdf --out <dir>
.venv\Scripts\python.exe tools\compose.py --genre bourree --home-key Am --seed 1003 --seed 1008 --no-pdf --out <dir>
```

Read the upper voice (track 0) of each `.note` across the bars in the table.

## Suspected root

A register seat chosen per section, blind to the seam. Since the physical leap ceiling was excised
entire (`c87fa7b3`), nothing bounds a leap across a section seam; that commit's own record named
unbounded seam leaps as the consequence to be ear-checked, and this is a measured instance of it. That
all five seeds land on the SAME pair of pitches suggests a deterministic seat (a register target for
the second half's opening degree), not a draw.

## Fix sketch

1. **Measure first:** over Bach's binary dances in the canonical corpus, the upper voice's interval
   from the last note of the first half to the first note of the second — its distribution and how
   often it exceeds an octave, a seventh, a sixth. The engine's +11 must be read against that, not
   against a hand-picked ceiling.
2. Trace where the periodic form seats the second half's opening note, and whether that seat can see
   the first half's last pitch.
3. Price the seam leap at that seat (the seat choice, not a post-hoc octave shift), respecting the
   `max_leap` excision: no physical per-instrument ceiling comes back.

## Why its own session

It needs its own corpus measurement, it lands in the gait/periodic form rather than the cadence, and it
touches every periodic dance's second half — far outside #0402's final bar.
