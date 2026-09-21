---
id: 416
slug: periodic-dance-second-half-opens-a-major-seventh-above-the-first-half-s-last-note
severity: medium
disposition: open
scope: planner.cadence_planner_octaves (the MEDIAL cadence's soprano octave seat; traced 2026-09-21 -- NOT gait, and not the second-half entry)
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

## TRACED, and the position in the title is wrong (2026-09-21)

Three things are now known that were not: WHICH seam this is, that it is universal, and --
by measurement -- that the gait side is NOT the cause.

### 1. The seam is span -> MEDIAL CADENCE, not first half -> second half

The finding's table reads "E4 (bar 15) -> D#5 (bar 16)" and calls bar 16 the second half.
It is not: bar 16 IS the medial cadence stamp. On current master, sarabande Am/1000 traces
`L1 KeyJourney: Am@1 Em@15 Am@17`, `L2 Cadence bar 16 Em PAC [double-bar]`, and gait spans
`1-14 in Am`, `15-15 in Em`, `17-30 in Am`. The D#5 is the stamp's own first note -- the
leading tone of the dominant key in a PAC -- and the E4 is the last note of the ONE-BAR
dominant span that precedes it.

**The join the title names -- the post-double-bar entry -- is clean and always has been on
this tree: `-7` semitones in 80 of 80 composed pieces**, the cadence's local tonic down a
fifth to the home tonic that opens the next span. Whatever is wrong is one bar earlier.

### 2. It is live, and it is universal -- 77 of 80

Sweep: sarabande/minuet/bourree/hornpipe in Am and sarabande/minuet/bourree in C,
20 + 60 seeds, 80 pieces, all composing. Upper-voice interval from the last body note into
the medial cadence's first note:

| leap | pieces |
|---|---|
| +11 | **77** |
| +8 | 1 |
| +7 | 2 |

E4 -> D#5 in A minor, G4 -> F#5 in C major. Same interval, same scale degrees, five genres,
two keys, twenty seeds. This is a **V001** fault before it is anything else: seed varies
nothing here.

### 3. Bach, at the same position

`output/f0398_measure/measure_seam_leap.py`, over the same 113 two-actuator barred dance
movements as #0398's measurement (24 counted out by name). Upper-voice adjacent interval:

| population | n | \|iv\| <= 2 | \|iv\| >= 10 | exactly +11 |
|---|---|---|---|---|
| all adjacent intervals | 44219 | 60.2% | 4.5% | 70 (**0.16%**) |
| across ANY barline | 6327 | 57.8% | 7.8% | 20 (**0.32%**) |
| across a FOUR-BAR phrase barline | 1544 | 54.3% | **9.1%** | 5 (**0.32%**) |

Two readings, and the second is the one that matters:

- **A wide leap at a phrase seam is NOT un-Bachian.** He doubles his own wide-leap rate
  there, 4.5% -> 9.1%. A rule that forbids leaping into a cadence would be stricter than
  Bach, and must not be written.
- **This leap is.** A rising major seventh is 5 of 1544 (0.32%) of his four-bar barline
  crossings, against the engine's 77 of 80 pieces. His commonest crossings are +1 (226),
  0 (166), -1 (162), +2 (144), -2 (140) -- he STEPS or REPEATS across a phrase seam 55% of
  the time. The defect is the specific interval, always, everywhere -- not the leaping.

### 4. The gait side is REFUTED as the cause -- do not spend a session there

The obvious hypothesis was mine and the corpus killed it. `_arch_offset` returns 0 at a
span's last bar (`i = n - 1`), so every gait span closes on its REGISTER BASE -- the chord
root nearest `GAIT_MELODY_TARGET_MIDI` (67, G4) -- and the bar before the medial cadence is
a ONE-bar span, where `_arch_offset` returns 0 for `n <= 1` as well, so it sits on that base
for its whole bar. It looked like the span was diving to the floor of its band.

It is not. `output/f0398_measure/measure_phrase_close_register.py`, each bar's pitch minus
its own movement's median:

| | n | median | mean | p10 | p90 | at or below -5 st |
|---|---|---|---|---|---|---|
| Bach, every bar's LAST pitch | 6440 | +0.0 | -0.33 | -7.0 | +6.0 | 21.5% |
| Bach, phrase-CLOSING bar's last pitch | 1590 | **-1.0** | -1.44 | **-8.0** | +5.0 | **28.9%** |
| engine, span-closing bar's last pitch | 240 | **+0.0** | -1.70 | **-5.0** | +1.0 | **23.8%** |

**Bach's phrase closes sit LOWER than the engine's, not higher** -- a semitone lower at the
median, three semitones lower at p10, and he goes five or more semitones below his own
median 28.9% of the time against our 23.8%. The arch's return to base is idiomatic. Raising
the span's closing anchor would move us AWAY from him and is refuted here by measurement.

### 5. The cause, and it is not in this finding's stated scope

The stamp enters high; the body is where it should be. The entry pitch is decided by
`planner.cadence_planner.build_cadence_spec` -> `planner.cadence_planner_octaves._octaves_for`,
which "assigns the soprano first (the arc-driven outlier that must be free to climb)" from
`arc_planner`'s register band. It reads the ARC. It does not read, and cannot read, where
the body left the upper voice: `PeriodicModel.plan_spine` builds the `CadenceSpec` before a
single note exists, and at render time `driver_pipeline._render_cadences` runs AFTER
`model.render_body` while `cadence.render_cadence` takes no `placed` argument. Neither side
of the seam can see the other, at either stage.

**The channel for exactly this already exists and is unwired for the dances.**
`CadenceSpec.gather_target` is documented as "the corpus close register ... so the ending is
an idiomatic drop from the body rather than a plummet to the compass floor", stamped by
`attach_register_plan` only for a genre that declares a `register_slice` -- today invention
and prelude. Every dance cadence carries `gather_target: None` (verified on sarabande
Am/1000: both cadences). Widening that handover to the MEDIAL slot of a genre with no
register slice is the shape of the fix; it is a planner change, not a gait one.

**Scope corrected in the front matter.** It read `gait (the periodic form's second-half
entry seat; module not yet traced)`. The module is `planner.cadence_planner_octaves`, the
position is the MEDIAL cadence's entry, and the second-half entry is clean.

### Why it is STILL OPEN after being traced

The root is in `src/planner/cadence_planner*.py`, which this session was explicitly barred
from touching (another agent holds it). Nothing was changed. What is banked here is the
trace, the prevalence (77 of 80), Bach's rate at the position (0.32%), and one REFUTED
hypothesis the next session no longer has to test.

**What the next session must NOT do:** write a ceiling on the seam leap (Bach leaps wide at
a phrase seam 9.1% of the time -- twice his pooled rate); raise the gait span's closing
anchor (refuted above, it moves away from Bach); or reinstate any physical leap ceiling (the
`max_leap` excision, ruling 2026-08-31, stands).
