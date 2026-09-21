---
id: 416
slug: periodic-dance-second-half-opens-a-major-seventh-above-the-first-half-s-last-note
severity: medium
disposition: superseded
scope: planner.cadence_planner_octaves (the MEDIAL cadence's soprano octave seat; measured EMPTY of live defect 2026-09-21 -- 0 of 48 interior stamps in the one live genre that stamps one. Surviving root absorbed into #0417, the retrieved FINAL's shared seat)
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

## TRACED ONE LEVEL FURTHER: the fault is the BAND, and three ways of moving it are refuted (2026-09-21)

Measured in `planner.cadence_planner_octaves` -- the scope the 2026-09-21 trace corrected this
finding to -- by instrumenting `_octaves_for` and reading the bands it actually seats in.
`disposition` stays **open**: the fix needs an input `_octaves_for` does not have, and the one shape
that supplies it is coupled to a second seat this session could not verify. Nothing here was changed.

### The band, in numbers, across six genre/key probes

| | soprano band at the MEDIAL | soprano band at the FINAL |
|---|---|---|
| sarabande / bourree / minuet, Am and C | **(72, 80)** in all six | (65, 73) / (65, 74) |

`arc_planner.register_target` interpolates bar 1 (instrument mid) -> the climax (`register_apex` +/- 3)
-> the final bar (lower mid). The medial falls in the climb to the apex, so the stamp is seated in
the arc's **APEX** band. The body is not: the gait seats its melody on `GAIT_MELODY_TARGET_MIDI`
(67) and its bass on `FIGURATION_LOWER_TARGET_MIDI` (52) -- named constants, not the arc -- and
`_arch_offset` returns 0 at a span's last bar, so the note before the stamp is the span's own
register base: the chord root nearest 67, E4 = 64 in Em, G4 = 67 in G.

Inside (72, 80) the medial's leading tone has **exactly one octave available**: D5 = 74 in Em
(raised to D#5 = 75), F#5 = 78 in G. 74 - 64 and 78 - 67 are the +11 in 78 of 80. That is the whole
mechanism, and it is a BAND fault, not a target fault.

**The root, one sentence:** the cadence and the gait body are seated by two different register
authorities that have never been reconciled -- the arc, which is a function of the INSTRUMENT's
compass and the climax, and the gait's two constants. It is #0417's root at a different seam.

### Three ways of moving it, all refuted here

1. **Seat the cadence by its ARRIVAL note** (the mechanism #0417's fix introduced,
   `assign_octaves(last_target=...)`). Worked through on all four dance closes: it reproduces every
   FINAL byte-for-byte, so it is safe -- and it does not move the medial at all, because inside
   (72, 80) degree 1 of Em has only E5 = 76. A target cannot fix a band that admits one octave.
2. **Seat every cadence in the piece's CLOSING band** (`register_target` at the last bar, (65, 73)).
   Fixes C major -- F#4 = 66 is in band, so the seam becomes G4 -> F#4, a -1 step -- and NOT A minor:
   widening for degree 7 re-admits D5 = 74 at 5 from the centre against D4 = 62 at 7. Half a fix.
   Worse, it is right only for a GAIT-bodied genre: an imitative genre's body is seated from that
   same arc band (`entry_planner_registers` reads `register_target`), so its interior cadence already
   agrees with its body and this would de-synchronise what is currently correct.
3. **Re-centre the arc band on the genre's own register, keeping the arc's width** (the arc states
   the SHAPE of the register trajectory; the genre's body states WHERE it sits). This is the one that
   works on the medial: (72, 80) has half-width 4, so re-centred on 67 it is (63, 71); `fit_register`
   widens it to (60, 74) for degree 7 in Em, the arrival (degree 1, E) then seats at E4 = 64 and the
   leading tone at D4 = 62 -> D#4, a **-1 step** from the body's E4. In G major (63, 71) admits F#4 = 66
   and G4 = 67 directly, also -1. **But it also moves the FINAL soprano**, and on a C-major descent
   clausula ([4, 4, 3, 2, 1], currently F4 F4 E4 D4 **C5**) the re-centred band drops the arrival to
   **C4** -- which then takes `_FINAL_BASS_DROP` and the bass grounding down with it. That is the
   exact class of fault #0417's census caught twice, and it lands in `_DESCENT_TEMPLATES`, whose
   whole existence (P3) is to stop a long descent folding an octave. Not verified; not attempted.

### What the next session no longer has to do, and what it must

Banked and no longer owed: the mechanism (a band, not a target), its numbers, and the three routes
above -- do not re-derive any of them. Also do not re-derive the input question: **a dance's body
register is not in the plan.** Measured on this tree, a dance's `FigurationSpec.gait_variant` carries
`register_targets = ()` and `bass_targets = ()`; the channel this finding's earlier trace proposed
(`CadenceSpec.gather_target`) is drawn from a register FRAME and a dance declares no
`register_slice`, so there is nothing to draw. The gait computes its register at RENDER time from
the grid plus those two constants.

What remains is the plumbing plus the coupled seat. The plumbing is small and additive: the periodic
model builds its own cadence specs (`periodic._binary_cadence` -> `cadence_planner.build_cadence_spec`),
so a `body_register: dict[int, int] | None = None` threaded through `build_cadence_spec` into
`_octaves_for` reaches the dances without touching any other genre, and the two numbers the periodic
model would pass are `GAIT_MELODY_TARGET_MIDI` / `FIGURATION_LOWER_TARGET_MIDI` -- the one home of
those values, so nothing is duplicated (L017). The work is route 3's second half: what the
re-centred band does to every dance's FINAL soprano, the descent clausula included, which changes the
last note of 80 pieces and is therefore ear-gated.

Blind Bob, given a sarabande and asked nothing about this finding, named the seam unprompted -- *"the
tune hurls itself almost an octave upward out of nowhere to reach its cadence note (bars 15 -> 16)"* --
and read it and #0417's bass joint as ONE fault: **"in both cases the chord tone was chosen and the
octave was not -- the cadential joint is assembled from harmony, so the line is free to land
anywhere."** That sentence is this finding and #0417 stated together, from the ear.

## Resolution -- SUPERSEDED into #0417 (2026-09-21, `s/f0416-cadoct`)

Closed `superseded`. Two things were measured this session; the first empties this finding's
stated scope of any live defect, and the second hands its surviving root to #0417, which already
owns that seam, that ruling and #0407.

### 1. The stated scope has no live defect: the interior stamp IS seated where the body is

This finding's scope reads `planner.cadence_planner_octaves` (the MEDIAL stamp's soprano seat).
The symptom -- +11 in 77 of 80 -- is measured only in the four binary dances, which the operator
SHELVED on 2026-09-21, and no dance was composed for this session. It did not need to be.

Every live genre was asked instead, through `tools/probe_cadence_seam_register.py` (new). Only
the **invention** stamps an interior cadence at all: sinfonia, duetto, prelude and
toccata_prelude are all `continuous_flow: true`, which inserts no interior cadence, so their only
cadence is the final. Over 24 inventions (C, G, Am, Dm, F, Em x seeds 1000-1003), 48 interior
stamps:

| invention interior stamps, n = 48 | ours | Bach across a four-bar phrase barline |
|---|---|---|
| exactly +11 | **0 of 48** | 5 of 1544 (0.32%) |
| interval of 10 semitones or more | **4.2%** | **9.1%** |
| seam, median | **+2** (min -7, max +14) | -- |
| close's first note vs the body's OWN last bar median | median **+2**, max +7 | -- |
| close's first note inside the BODY's own script window | **39 of 48** | -- |

The deterministic seventh does not occur once, and our leap rate at the joint is **less than half
Bach's own**. The mechanism this finding traced is intact and correctly described -- an apex band
admitting exactly one octave for the stamp's first degree -- but it requires a GAIT body sitting
on `GAIT_MELODY_TARGET_MIDI` while the stamp sits in the arc band, and **no live genre has a gait
body**. An imitative or device-schedule genre solves a register script, and its stamp lands where
that body is.

### 2. The surviving root is live at the FINAL, not the medial -- and that is #0417

This finding's root sentence -- *"the cadence and the gait body are seated by two different
register authorities that have never been reconciled"* -- survives, and is confirmed in the
invention: the arc band that seats a stamp sits a median **+6** above the register script's target
at the same bar (n=48, max +14; fully disjoint in 2 of 48). It does not reach the ear at an
interior stamp, because the body misses its own script target by a median +4 in the same
direction and the two errors largely cancel.

Where it does reach the ear is the **FINAL**, on the **retrieved** path, which this finding never
looked at. Over 36 finals in five live genres the upper voice enters the close outside Bach's
entire range: it rises an octave or more in **9 of 36 (25%)** against his **2 of 77 (2.6%)**, and
prelude C/1000 goes **E4 to F6, +25 semitones**, past his maximum of +19 -- error-clean. That is
the same defect this finding names, at the seam #0417 owns, under #0417's ruling ("the WHOLE
ending is written in the register the piece has been living in"), on the code path #0417's last
fix moved. Two findings for one joint is what produced #0407's absorption into #0417; this is the
same move, and the numbers now live in #0417 sections 1-5 of *"The TREBLE half of the ruling was
never measured"*.

### 3. Banked here, so nothing is re-derived

Do NOT re-open any of these; they are recorded in #0417 too.

* The dance mechanism and its three refuted routes (arrival-note target, closing band, re-centred
  arc band) stand as written above -- unchanged, and unreachable while the dances are shelved.
* **Refuted this session:** re-seating a cadence stamp on the register script. The script is a
  14-15 semitone-wide **permission**, not a position: the body misses its own target by a median
  +4 before an interior stamp (max +20) and -3 before the final (min -11), so seating the stamp
  on the script would worsen the interior seam by about ten semitones.
* **Refuted this session:** having the stamp read the realised body instead. `_render_cadences`
  runs before `_render_episodes` by design (the episode is handed the stamp's verticals, #0008 /
  #0518), and the material before a close is routinely an episode, so the notes do not exist yet
  and reversing the order is circular. The plan must state the body's register.
* The claim in this finding's own trace that *"an imitative genre's interior cadence already
  agrees with its body"* is **right in outcome and wrong in reason**: the invention does not read
  `register_target` for its body, it solves a register script, and the two bands differ by a
  median +6. It agrees by cancellation, not by construction.
