---
id: 415
slug: a-returning-root-replays-its-bar-note-for-note
severity: medium
disposition: open
scope: realizer.spun_bar, realizer.spun_cell, planner.figure_register_trajectory, planner.harmonic_grammar
rules: [D019, D010]
blocked_by: []
---

# A returning root replays its bar note for note in the device-schedule prelude

Filed 2026-09-16 from the Bob checkpoint of prelude break plan step B1b (the pedal-prelude line,
`docs/Tier3_Design/prelude_break_plan.md` §5.3 B1). That line was retired the same day by the
operator's ear and reverted; the defect is the spun engine's and stays in `prelude`.

## Problem

Blind, fed only the `.note`, Bob called the same thing on three of the five `pedal_prelude` seeds:
*"the opening stands still for three bars ... bar 3 is a copy of bar 1"* (high confidence). The
pedal walk went I–x–I and bar 3 replayed bar 1. Measured on the accepted line itself, `prelude`
seeds 1–5 at master `da1806fe` (upper voice, exact onset/pitch/duration, bars at least two apart):

| piece | literal upper-voice bar repeats |
|---|---|
| `prelude` Bb/1 | (1, 5), (1, 24), (5, 24) |
| `prelude` F/2 | (1, 5) |
| `prelude` Bb/3 | (1, 7) |
| `prelude` Bb/4 | (8, 16), (11, 19) |
| `prelude` Eb/5 | (1, 19) |

Bar 1 is the most-replayed bar. The retired pedal line exposed it worst — the replay two bars in,
over an identical bass (`pedal_prelude` Bb/3 carried eight replayed pairs, bars 1/3/5/8 all alike).

## Mechanism (read from source)

- The body harmony forbids only ADJACENT identical roots (`body_max_root_run: 1`, operator ruling
  2026-08-16, whose stated reason is exactly this: "a repeated root renders as a literally identical
  bar"). A root that RETURNS after one or more bars is legal, and the spun figure re-seats to the
  chord root with its rotation reset each bar, so the returning bar is the earlier bar again.
- A develop rosalia does not prevent it: `spun_rosalia` steps statements WITHIN a bar and
  `spun_bar` re-opens each bar on the same chord tone the state rotation uses, so a one-statement
  cell on a returning chord repeats even while "ascending".

## What the corpus says

In the five tonic-pedal openings of the motion slice (BWV 846, 860, 861, 872, 865) the bar-level
chord returns in three (861, 872, 865) and no bar is replayed: 846 steps the figure up, 865 rises a
third over a repeated iv, 860 and 861 fall (861 an octave), 872 varies by neighbour motion and its
inner voice. Bach's answer to a returning chord is a figure that travels across bars; the spun engine
has no cross-bar figure motion to reach for. Forbidding every return instead (distinct roots) cannot
fill a span longer than the admissible chord set.

## What a fix must address

A bar-identity rule the body obeys — no two bars sound the same notes unless a repeat is planned —
enforced where the notes are chosen (the per-bar seat / register trajectory, or the develop schedule
across bars), not a checker repair. The operator's 2026-08-16 ruling chose "make the harmony move"
over "re-voice a held chord in the figure"; harmony alone cannot guarantee it on a returning root, so
which mechanism is his call. `prelude` byte-identity will not survive a fix; re-delivery to his ear
(against `d:\downloads\serenda\preludes2`, which he rated "quite good") is the gate.

## Repro

```
compose.cmd --genre prelude --seed 1 --seed 5 --out output\f0415
```

Upper voice of `prelude_Bb_1`: bars 1, 5 and 24 identical in onset, pitch and duration; of
`prelude_Eb_5`: bars 1 and 19.

## Operator ruling 2026-09-21

**MAKE THE FIGURE TRAVEL.** On a chord that comes back, the figure moves ON across bars instead of
resetting to where it began -- which is what Bach does in all five of his tonic-pedal openings.

A bare ban on repeating an earlier bar is REFUSED: it only scrambles the offending bar, and
scrambling is not the same as going somewhere. Leaving it is also refused -- the operator approved
the five preludes of 2026-09-19 WITH these repeats in them, but Bob's "the opening stands still"
stays true of everything else this engine writes, and the approval was of those pieces, not of the
mechanism.

Consequence, accepted: every prelude re-renders and comes back to his ear. Deliver B alone, never
an A/B.

Repro for the session: `prelude_Bb_1` bars 1, 5 and 24 are identical in onset, pitch and duration;
`prelude_Eb_5` bars 1 and 19.

**READY FOR CODE — SPENT, 2026-09-21.** It was: the ruling above was taken end to end, built and
censused, and the census refuted it as sufficient. Do not pick this line up again as stated; read
the session measurement below first, which says what a next ruling has to choose between. The
premise of the finding is confirmed and stands.

## Session measurement 2026-09-21 -- the ruled fix was BUILT, MEASURED and REVERTED

The premise of this finding is CONFIRMED and the ruled mechanism is REFUTED as sufficient. Both
halves are measured; the code was written, censused and backed out, and the branch carries no
engine change.

### Bach first: his returning bar is NEW MATERIAL, not a travelled figure

Over the 20 members of the `motion_preludes` slice, selected by CATALOGUE (BWV 821, 846, 847,
850, 851, 856, 860, 861, 863, 865, 866, 868, 871, 872, 888, 899, 901, 925, 927, 937), running
voice = the actuator with the most onsets in the bar, pairs of bars at least two apart whose
DOWNBEAT chord agrees in root and quality: **295 usable bars, 161 pairs.**

| measure | n/n | share |
|---|---|---|
| the bar is replayed note for note | **5/161** | 0.031 |
| ... of those, in BWV 846 alone | 5/5 | the other 19 pieces are **0/120** |
| the bar is a TRANSPOSED copy (same rhythm, same successive intervals, moved) | **4/161** | 0.025 |
| the opening pitch is the SAME pitch | 31/161 | 0.193 |
| the opening pitch is a whole number of octaves away | 38/161 | 0.236 |
| the opening pitch is neither | **92/161** | 0.571 |

The commonest single non-zero move is -12 (22/161), then +12 (11/161). And the run-on reading --
"the figure simply continues from where the last bar left it" -- is REFUTED outright: over 355
barlines the bar's opening sits within a step of the previous bar's close in **116/355 (0.327)**
and within a fifth in 214/355 (0.603).

**The negative result is the load-bearing one.** Bach's answer to a returning chord is not the
same figure moved: a transposed copy is 4/161. He writes a different bar. An engine that spins ONE
invariant cell per span cannot reach that by travelling, because travelling only relocates the
same cell.

### The ruled fix, built

"The figure moves ON across bars instead of resetting to where it began" has exactly one home in
this engine: `spun_rosalia._spin_bar_rosalia` sets `anchor = start_anchor` at every bar and
advances it per statement, so the march is re-seated at each barline. Built: a `march_phase` (the
statements the span already marched, relief-aware, keyed on the derivation bar) added to the
opening anchor, so a develop span's rosalia crosses the barline. Targeted tests green (161 in the
spun/device/prelude set), lawcheck clean.

**This also repairs a defect worth recording on its own:** at ONE statement per bar the march is
INERT -- the `anchor + step` at the foot of the loop is computed and thrown away -- and one
statement per bar is the device_schedule genres' dominant regime (measured over `prelude` seeds
1-20: 13 of 29 bars in Bb/1, 16 of 22 in C/9, 21 of 29 in Bb/15, 14 of 25 in Eb/5). So `descend`
renders byte-identically to `state` on those bars, which is precisely why
`planner.develop_schedule`'s premise "a marching bar never repeats" (planner_authority.md S12.2)
is false, as harmonic_journey_spine.md S2.1 already observed without finding the cause.

### The census, and why it is a REFUTATION

`prelude` seeds 1-20, 499 bars, literal bar repeats read exactly as this finding defines them
(same voice, bars at least two apart, identical in onset/pitch/duration):

| | before | after |
|---|---|---|
| repeat pairs | **72** | **68** |
| pieces carrying at least one | 20/20 | 18/20 |
| error-clean pieces | 19/20 | 19/20 (seed 19's one error is pre-existing) |
| bars changed by the fix | -- | 121/499 (0.242) |

Of the 72 original pairs the march removed **28**; it CREATED **24** new ones; and **43 of the 44
survivors have NEITHER bar touched by it.**

Three roots, in order of how much they matter:

1. **The survivors are STATE bars, and a state bar has no degree of freedom left.** Its notes are
   `seat + opening chord tone + cell`. The seat is the planner's exact per-bar octave
   (`figure_register_trajectory`, L025); the opening chord tone is ruled (root for a bass figure,
   the third for an upper one -- `spun_cell._UPPER_FIGURE_OPENING`, measured 2026-08-05, and
   moving it puts the bass off the root again); the cell is invariant per span. Two state bars
   agreeing on chord and seat are byte-identical BY CONSTRUCTION, and nothing inside
   `realizer.spun_*` can separate them without re-opening one of those two rulings.
2. **The carried phase resets at every SPAN, and `spun_develop` is a SPAN property while the
   schedule draws a per-BAR run.** The device_schedule's spans are 1-2 bars (trace of `prelude`
   Bb/1: a `descend x4` bar run is realised as spans b11-12, b13-13, b14-14), so the phase a bar
   inherits is 0 or 1 on most bars and the march never accumulates. Keying the march on the
   develop RUN rather than the span means the renderer must see a unit it is not given --
   a change in `device_schedule_device_isa` / `planner.develop_schedule`, not in the realizer.
3. **Any bounded travel is periodic, so travel alone cannot stop a bar recurring.** The compass
   bounds the march (L003, `_in_compass_anchor`); a bounded, direction-constant offset repeats,
   and the 24 NEW pairs are exactly that -- two bars at the same phase of two different spans over
   the same chord and seat. This is the ruling's own objection to a bare ban ("scrambling is not
   the same as going somewhere") arriving at a different address: travelling relocates the
   collision, it does not remove it.

### What is owed, and it is a fresh ruling, not code

The 2026-09-21 ruling is implementable and was implemented; it does not close the finding. The
measurement says the two mechanisms that WOULD close it are the two the operator set aside:

- **Vary the cell** -- re-voice a held chord in the figure (the WTC C-major technique, set aside
  2026-08-16), or draw a second cell per span. This is what Bach does: his returning bar is new
  material in 157/161 pairs.
- **Move the opening chord tone per bar** -- reopen the 2026-08-05 rotation-opening ruling, paying
  the bass-off-the-root cost it was made to avoid.

Nothing in `realizer.spun_bar` / `spun_cell` / `planner.figure_register_trajectory` reaches this
without one of those. The seat is not a candidate: moving it to separate two bars is turning a
register knob to make a reported fault go away.

`tools/` carries no new probe: both Bach readings are one-off SELECT work over `canonical.db` and
are reproduced by the tables above.

## Second reading 2026-09-21 — confirmed spent, and #0404 arrives at the SAME fork

A second drain session re-read this finding and its census, took no code action on it, and confirms
the banner: the ruled line is spent and the two mechanisms that would close it are the two the
operator set aside. Nothing here was re-run; re-running it would only reproduce 72 -> 68.

What the session adds is a CONVERGENCE, and it changes what the owed ruling is worth. Working #0404
(the prelude's bar-long seventh) from a different symptom and a different measurement — Bach's
passing-tone rule, `tools/probe_skip_chordtone.py`, leap->leap 15662/16585 (0.944) against
step->step 15799/23312 (0.678) over the `preludes` slice — that finding lands on the SAME two
rulings as this one's root 1:

- **the 2026-08-05 rotation opening** (an upper figure opens on the THIRD), and
- **the 2026-07-13 refusal to re-fit the cell to the chord** (option 2: snapping a fast spun cell
  flattened the subject and collided adjacent notes into a stutter).

#0404 names the arithmetic under both: a `GestureCell`'s intervals are DIATONIC scale steps and the
rotation transposes the cell by a DIATONIC anchor, so moving the cell changes which chord its skips
spell. This finding says two state bars on the same chord and seat are byte-identical by
construction; #0404 says a bar's figure does not project its own chord. **They are one fork seen
from two sides: the cell is invariant and it is not re-fitted to what it is spun over.** A ruling on
whether a drawn cell may be re-fitted (or screened at the draw, in
`composition_model/device_schedule_cells`) is therefore worth TWO closures, not one, and should be
taken there rather than in `realizer.spun_*` — which is where both findings measured that nothing
reaches.

This finding stays OPEN and stays AWAITING A RULING. Nothing further is owed from a code session.


## 2026-09-21 PARKED on the operator -- `assignee: operator`, and this is what to put to him

Set by the overnight drain. The two sections above are right and nothing about them changed: the
ruled line is SPENT, it was built, and the two mechanisms that would close this finding are the two
the operator set aside. **Bob cannot discharge it.** He reads notes and can tell you a returning bar
sounds like a photocopy -- he has, three times -- but he cannot choose between two legitimate
designs or reopen a ruling. Delegating the EAR to Bob did not delegate JUDGEMENT, and forcing this
closed on a blind read tonight would be a false finish.

Checked before parking, because a ruling given and never applied is WORK and not a question
(2026-09-21 rule): the **2026-09-21** ruling here was implemented end to end and is spent; the
**2026-08-16** ruling ("make the harmony move") was taken and is what `body_max_root_run: 1`
encodes; the **2026-08-05** rotation-opening and **2026-07-13** cell-refit rulings were both
DECISIONS TO SET ASIDE, and reopening either is precisely the question. So there is no unapplied
ruling hiding here. It is a genuine fork.

### The question, in one sentence

**May a drawn `GestureCell` be re-fitted to the chord it is spun over -- or screened against that
chord at the DRAW -- accepting the cost the 2026-07-13 and 2026-08-05 rulings were made to avoid?**

### Why it is worth more than one finding

It closes **#0415 and #0404 together.** They were measured independently, from different symptoms
and different corpora, and land on the same two rulings:

- **#0415**: two bars on the same chord and seat are byte-identical BY CONSTRUCTION -- the cell is
  invariant. Bach's returning bar is new material in **157/161** pairs.
- **#0404**: a bar's figure does not project its own chord -- the cell is not re-fitted to what it
  is spun over. Bach's leap-bounded notes are chord tones in **15662/16585 (0.944)** against
  **15799/23312 (0.678)** for step-bounded.

One is the cell not CHANGING, the other is the cell not FITTING; both are the same invariance seen
from two sides. A ruling belongs in `composition_model/device_schedule_cells` (the draw), not in
`realizer.spun_*` -- both findings measured that nothing there reaches it.

### What each answer costs, so the choice is a real one

- **Re-fit or screen at the draw**: pays the 2026-07-13 cost -- snapping a fast spun cell flattened
  the subject into a chord-tone arpeggio and collided adjacent notes into a stutter -- and/or the
  2026-08-05 cost, an upper figure opening on the THIRD putting the bass off the root.
- **Leave both rulings standing**: both findings stay open permanently, and the operator has
  already refused leaving it (*"scrambling is not the same as going somewhere"*).

### Explicitly NOT owed from a code session

A census was run and refuted the ruled line already (72 -> 68 pairs: 28 removed but **24 created**).
Re-running it reproduces 72 -> 68 and nothing else. Moving the SEAT to separate two bars is turning
a register knob to make a reported fault go away -- the named hard stop. **Do not compose for this
finding.** It needs a sentence from the operator, not a run.

## OPERATOR RULING 2026-09-22 -- SCREEN AT THE DRAW

**A drawn `GestureCell` is SCREENED against the chord it will be spun over, at the DRAW. It is
never bent.** A cell that does not fit is rejected and another drawn.

This closes the fork that was put to him, and it closes it for **#0404 and #0415 together**.

**Why the screen and not the re-fit, in his own terms.** Re-fitting pays the 2026-07-13 cost the
ruling was made to avoid -- snapping a fast spun cell flattened the subject into a chord-tone
arpeggio and collided adjacent notes into a stutter. Screening avoids that *by construction*: it
never touches a cell's notes, it declines the cell. And #0404's measurement is already
screen-shaped -- it states WHICH notes have to be chord tones (leap-bounded, 0.944 in Bach against
our 0.678), which is an admission test, not a repair.

**Where it goes:** `composition_model/device_schedule_cells`, the draw. Both findings measured
that `realizer.spun_*` cannot reach this; do not build it there.

**The cost he accepted, and the thing to watch:** a smaller admissible pool. A chord for which no
drawn cell passes the screen must not silently fall back to an unscreened one -- that is L021, and
it would reinstate the defect precisely where the pool is tightest. If the pool empties, throw and
say which chord and which cells were rejected.

**Still refused, so it is not re-proposed:** bending a drawn cell onto its chord (2026-07-13);
scrambling an offending bar (*"scrambling is not the same as going somewhere"*); moving the SEAT to
separate two bars (a register knob, the named hard stop).

**READY FOR CODE.** Nothing further is owed from the operator on either finding.
