---
id: 415
slug: a-returning-root-replays-its-bar-note-for-note
severity: medium
disposition: wontfix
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

## THE SCREEN WAS BUILT 2026-09-22, AND BOTH WIRINGS ARE REFUTED

The ruling was taken to code the day it was given. **The screen itself works and reaches its
target.** What is refuted is every way of wiring it into the draw, and the two failures have one
cause. Nothing reaches master but the L017 constant unification; the build is preserved at
**`237245a7a`** (`git branch -D` takes the reflog, so the sha is the record).

### First: the leap-bounded population SPLITS, and only one half is the cell's

Not previously measured, and it decides what a cell screen can and cannot reach. Six prelude
seeds (C/1, C/2, C/3, Bb/4, G/5, Eb/6), upper voice against `plan.harmonic_grid`, the corpus's own
classifier (step iff `|interval| <= 2` semitones):

| where the leap-bounded note sits | n | chord tones | share |
|---|---|---|---|
| INSIDE one cell statement | 172 | 106 | **0.616** |
| at a statement SEAM | 125 | 106 | 0.848 |

Bach is **0.944**. So the within-statement half is the defect and the seam half is nearly right.
The seam notes are bounded by the NEXT statement, which is the rotation's choice of opening chord
tone -- not a property of the cell, and not screenable at the draw. **The cell screen reaches
exactly the faulty half**, which is what makes the ruling the right instrument.

And it does reach it. With the screen live, within-statement goes **0.616 -> 0.919** and the seam
half improves incidentally to 0.890. That is the mechanism working.

### But every wiring fails, and for one reason

**The screen has a DEGENERATE MAXIMISER: octave displacement.** A `+/-7` diatonic leap returns to
the SAME pitch class, so a cell built of octave displacements keeps every leap-bounded note on
whatever chord tone it anchored to -- it passes trivially, always, over every chord. A genuine
arpeggio moves between different chord tones and fails on any passing tone it happens to leap
into. **The screen therefore rewards octave-snapping and punishes real arpeggiation**, which is
the opposite of the musical intent: #0404's complaint is that the figure does not project its
chord, and an octave snap projects it in the most literal and least musical way available.

Both wirings are that fact in different clothes.

**(a) Screened inside the feasibility sets.** `piece_currency` and `piece_shape` are drawn from
the currencies and shapes that have a *seatable* cell, so folding the screen into `seats` moves
those distributions instead of choosing better inside them. Eight fresh seeds, `prelude C/11-18`:

| | distinct cells | arpeggio figures | octave-snap `(-7, 7, -7)` |
|---|---|---|---|
| master | 6 of 8 | **5 of 8** | 0 of 8 |
| screened | 5 of 8 | **1 of 8** | **3 of 8** |

It collapses the figure onto the cell **#0508 is named for** -- the one blind Bob refused
outright: *"The octave-snap figure is the entire piece, and it must go or be broken... it
manufactures a four-octave range out of a melody that lives in a fifth."* Note counts fell ~38% on
three of six seeds (C/2 324 -> 205, G/5 256 -> 156, Eb/6 186 -> 115) as the drawn currency moved
with the feasible set. This also defeats a mechanism built for exactly this: `piece_shape` draws
at the pool's own counts because the operator heard five pieces of one shape on 2026-09-16.

**(b) Screened at the cell draw alone**, leaving currency and shape on the unscreened `seats`.
The distributions are preserved -- and **5 of the same 8 seeds then REFUSE to compose**, all on
`companion_admits`: *"no derivation of the head (7, 1, -7) is admissible as its companion (its
contour turns over, at the piece's currency, seatable)"*. The heads the screen selects are the
octave-displacement ones, and a companion cannot be derived from them. The same five compose
clean at master. This lands inside #0508's live ruling -- the contour axis is closed and its
replacement is not built -- so it is not this finding's to force.

### What the operator has to decide, and it is small

**Should an OCTAVE count as a leap for this screen?** It is the degenerate solution and excluding
it dissolves both failures: `(-7, 7, -7)` would then have no leap-bounded notes at all and gain
nothing from the screen, and a real arpeggio would be judged on its real skips.

The honest cost, stated because it is the whole risk: **Bach's 0.944 was measured with octaves
counted as leaps**, so the target has to be re-measured excluding them before the screen is judged
against it. Measuring our side against his old number while classifying ours a new way is the
instrument drift this finding has already paid for twice.

### What landed, and what did not

**Landed:** the leap/step cut is now named ONCE (`constants_piece.LEAP_OR_STEP_SEMITONES`, L017).
It had three copies -- the corpus decorator that BAKES it into `tNoteDeco.leap_or_step`, the
probe that compares Bach to us through it, and the screen. A screen that classified a candidate
cell differently from how the corpus classified Bach would be measuring nothing.

**Not landed:** the screen. `237245a7a` holds it, wiring (b), with both `lawcheck: L028`
justifications in place and the pre-commit gate green.

### Two instrument faults this cost, recorded so they are not paid for again

1. **The first predictor was wrong and looked right.** It fed absolute pitch classes to
   `harmony_scale.diatonic_pos_to_midi`, which takes OFFSETS, so its `pc < root_pc` octave branch
   fired wrongly and corrupted precisely the semitone intervals the leap/step classifier reads. It
   reported the drawn cell at 0.000 against a realised 0.789. **The disagreement with the composed
   piece is what caught it** -- predict, then check the prediction against the music.
2. **A batch of single-seed composes reported 5 of 8 FAILED, and they had not.** It is
   `compose_run.py`'s pool (the outstanding list's own entry); `--workers 1` composed every one.
   I was one step from recording "the screen refuses 5 of 8" as a property of the screen. It is a
   property of the runner. The real refusal count, measured with `--workers 1`, is the same 5 --
   but for `companion_admits`, an entirely different reason, and that distinction is the finding.

## 2026-09-22, SECOND BUILD: the octave ruling is discharged, and the QUANTIFIER is the defect

The operator ruled an octave is not a leap for this screen, and that Bach be re-measured the same
way before ours is judged against it. Both are done. **The re-measurement discharges his stated
risk: the target does not move.**

| Bach, `preludes` slice, 96 movements | leap->leap chord tones | share |
|---|---|---|
| counting octaves as leaps (the original) | 15662/16585 | **0.944** |
| OCTAVE-BLIND (the screen's own classifier) | 14160/15021 | **0.943** |

So only 1564 of 16585 leap-bounded notes involved an octave, and they were chord tones at the same
rate. The comparison stays like for like, and `tools/probe_skip_chordtone.py --bach` now prints
both readings so it can never drift again.

### The screen rebuilt octave-blind still fails, and the reason is NOT the octave

5 of 8 seeds still refused. The diagnosis, measured per cell against three refusing seeds' real
grids (`clean_anchors` over every spun chord window):

`prelude C/11`, 42 windows, 15 cells past the metre and interest gates:

| verdict | windows with NO clean anchor | cell |
|---|---|---|
| passes | 0 of 42 | `(-7, 7, -7)`, `(7, 1, -7)`, `(7, -7, 7)`, `(-1, -1, -1)`, `(3, -1)` ... |
| **REJECTED** | **1 of 42** | `(2, 3, -5, 2, 3)` |
| **REJECTED** | **1 of 42** | `(-3, -1, 1, -2, 2, -1, 1)` |
| REJECTED | 42 of 42 | `(2, 2, -4, 3, 2)`, `(4, 2, -6, 1, 4, -6, 2, 4, -6, 2, 3)` |

**A genuine arpeggio is thrown out for failing ONE window in forty-two**, while the cells that
pass are the ones with nothing to judge -- octave snaps and neighbour figures, whose leap-bounded
set is EMPTY once octaves are excluded, so they pass VACUOUSLY. Seed 16 is the same shape (`2, 3,
-5, 2, 3` rejected on 5 of 34); seed 13 the same (`(5, -2)` on 1 of 23).

**The quantifier is the defect, not the criterion.** "Every chord must have a clean anchor"
demands 42/42 where Bach is 0.943, and an all-or-nothing filter over a whole piece necessarily
selects for cells with the fewest judged notes. Octave-blindness removed the *reward* for octave
snapping and left the *vacuous pass* untouched.

### What the measurement says the right granularity is

The decision the screen is trying to make is **per statement, not per piece**: `rotation_anchors`
already chooses which chord tone each statement opens on, freely, among chord tones. For
`(2, 3, -5, 2, 3)` on seed 11 there is a clean anchor on 41 of 42 chords -- so preferring a clean
anchor where one exists would state the chord 41 times and simply not on the 42nd, which is what
0.943 looks like. Rejecting the whole cell for that one chord is the granularity error.

`realizer.spun_seat.clean_anchors` (built, at `237245a7a`) is exactly the function such a
preference needs, and preferring among anchors is not bending a cell -- it chooses among the chord
tones the rotation was already free to choose, which is why it is not the 2026-07-13 route.

**It is nevertheless a departure from "screen at the DRAW" and so it is the operator's.** The
mechanism moves from the cell draw to the anchor rotation; the ruling's principle (screen, never
bend) is untouched.

### Landed from this pass

- `tools/probe_skip_chordtone.py` reports BOTH readings, and carries
  `returns_same_pitch_class`. **It also had a live NameError**: the previous commit's L017 rewrite
  replaced the constant's definition without inserting its import, so the tool raised on import on
  master. An unasserted string replacement silently did nothing while an asserted one succeeded --
  the reason every edit in that script now asserts its own match.
- Not landed: the screen. `237245a7a` holds it; the octave-blind version is not committed because
  it is refuted by the quantifier, not by the octave rule it implements.

## 2026-09-22, THIRD BUILD: the anchor lever works, gains 0.041 of a 0.327 gap, and the EAR names a fourth root

The operator ruled the mechanism down to the anchor rotation. Built, measured, and **not landed**.
Preserved at **`cb8516a60`**.

### What it does, and it is the right shape

`spun_anchor_states.kept_anchors` DROPS the anchors from which the cell cannot state its chord,
never below `_MIN_ROTATION_ANCHORS = 2` -- the rotation exists so consecutive statements open on
different chord tones, and trading that away would repair #0404 by reintroducing #0415.

**It has to DROP, not merely order**, and that cost a build to learn: `spin_bar_figure` cycles
through every anchor it is handed, so an unclean one left in the list still sounds, and
`rotation_anchors` sorts the result ascending to keep the rising broken chord -- which discards
any ordering. The first version preferred without removing and changed *nothing*: seven of eight
seeds byte-identical, the share unmoved to three decimals.

### The measurement

Within-statement leap-bounded chord tones, six prelude seeds:

| | C/1 | C/2 | C/3 | Bb/4 | G/5 | Eb/6 | pooled |
|---|---|---|---|---|---|---|---|
| master | -- | 0.606 | 0.841 | 0.524 | 0.600 | 0.286 | **0.616** |
| anchor lever | -- | 0.636 | 0.841 | **0.762** | 0.600 | 0.286 | **0.657** |

Bach is **0.943**. So the lever closes **0.041 of a 0.327 gap**. It is free -- note counts
identical on all six, warnings neutral (one lost, one gained), 0 errors, no refusals -- and it is
nowhere near enough.

**Why it cannot do more, measured:** across four pieces there are only 38 rotations, and the
rotation's reachable set is the three chord rungs nearest the seat. Two clean anchors are
available in 23 of them, one in 12, **none in 3**. Where the floor binds, or where no reachable
anchor is clean, the off-chord statement sounds regardless. The cell's interval shape puts a
leap-bounded note on a non-chord degree *from every anchor it can reach* -- which only the DRAW
could fix, and the draw is too coarse (the 1-in-42 quantifier, above).

### Why it is not landed

Blind Bob read the piece it moved most (`prelude Bb/4`, 0.524 -> 0.762) and **did not confirm the
target fixed**. He names the chord unclear in eleven bars -- 1, 4, 7, 8, 9, 13, 14, 16, 18, 19, 20
-- which is #0404's target area exactly. Under the fault-scoping rule that is not a pass, so the
change ends.

### AND HE NAMES THE ROOT, WHICH IS NONE OF THE THREE MECHANISMS TRIED

> *"The cause is twofold -- **a static figure with a moving bass** (1, 4, 12), and, from 17
> onward, no third voice and no figure."*

That is not the cell's shape, not the anchor, and not the draw. It is the **bass walking under a
figure that holds one chord**: bar 1's figure states Bb while the bass walks G-A-Bb, so beat 1
sounds like G minor and beat 2 is a ninth. The figure is not failing to project ITS chord; the
support voice is sounding a DIFFERENT one underneath it.

He gives the second half too, and it belongs elsewhere: from bar 17 the running figure is
abandoned for the last fifth of the piece -- *"a running-figure prelude that stops running before
its cadence has thrown away its only idea at the moment it was needed."*

**So #0404's title may be wrong in the same way its premise was.** "The figure does not project
its chord" assumes the figure is the voice at fault. The ear says the two voices disagree, and
names the bass. That is measurable without an ear -- for each bar, does the SUPPORT voice sound a
chord tone of the slot the figure is spun over? -- and nobody has measured it. It should be the
next thing done on this finding, before any fourth mechanism is proposed.

### The three mechanisms tried, so none is re-proposed

1. **Screen the cell at the draw, inside the feasibility sets** -- collapses figure variety onto
   the octave-snap cell Bob refused (arpeggio 5 of 8 seeds -> 1, `(-7,7,-7)` 0 -> 3). `237245a7a`.
2. **Screen the cell at the draw, cell only** -- 5 of 8 seeds refuse on `companion_admits`; and
   octave-blind the filter passes vacuous cells and rejects a real arpeggio for 1 window of 42.
3. **Drop unclean anchors at the rotation** -- safe, free, and worth 0.041 of 0.327. `cb8516a60`.

## Progress 2026-09-22 (drain triage) -- the SCREEN ruling never could reach THIS finding, and #0415 owns the figure-anchor build

**What this finding is about now.** Its premise is unchanged and still the only one in this family
that is: two `state` bars of a device-schedule prelude on the same chord and the same seat are
byte-identical by construction, and nothing built since 2026-09-21 has been measured against that.
What has changed is that its banner is wrong about the remedy -- the 2026-09-22 *SCREEN AT THE
DRAW* ruling above says "it closes it for **#0404 and #0415** together", and the screen cannot
separate two bars of one piece under any wiring, because the cell it screens is drawn **once per
piece**.

### Correction to this file's own record: both "held" builds are ON MASTER, and one build is preserved nowhere

Both shas this file names are **ancestors of master**, not branch tips -- `git merge-base
--is-ancestor` is true for each against master tip `c0c0b491d`. They were committed to master and
reverted by the commit immediately after:

| sha | what it added | reverted by |
|---|---|---|
| `237245a7a` | the chord-statement screen: `spun_seat.py` +122, `device_schedule_seat.py` +26 | `0ff61f249` (same two files, -122 / -26) |
| `cb8516a60` | the anchor lever: `src/realizer/spun_anchor_states.py` +93, `spun_bar.py`, `spun_cell.py` | `d4898ef2c` (deletes the module, reverts the other two) |

So the sentence "`git branch -D` takes the reflog, so the sha is the record" understates it: nothing
here can be lost while master exists. Master's TREE carries none of it -- there is no
`src/realizer/spun_anchor_states.py`, and `grep -rn "clean_anchors" src/ tools/ tests/` returns
nothing; `git log -S clean_anchors --all -- src/` returns exactly those two commits.

**What did land** from `237245a7a`: `common/constants_piece.py:404` `LEAP_OR_STEP_SEMITONES = 2`,
re-exported at `common/constants.py:33` and read by `corpus/tools/canonical/decorate_line.py:19,31`
and `tools/probe_skip_chordtone.py:42,55`. The probe carries `returns_same_pitch_class` at
`tools/probe_skip_chordtone.py:69` and its `octave_blind` path at `:83-87`, `:101-120`, `:207-208`.

**What is preserved NOWHERE: the octave-blind rebuild of the screen** (the SECOND BUILD section
above). No commit holds it -- only its numbers survive, in this file. A session re-taking that line
rebuilds it from scratch.

### The screen could not reach this defect, and this finding has no measurement after 2026-09-21

Read from source, not inferred. The cell is drawn **once per piece**:
`composition_model/prelude_arch.py:317-320` draws "the piece's INVARIANT cell";
`composition_model/device_schedule_seat.py:269` draws one `head` for the piece (plus, at `:275-281`,
one cell DERIVED from that head as the companion). A screen decides WHICH cell the piece spins. Both
bars of a returning-root pair spin the same cell, at the same seat, opening on the same chord tone
(`realizer/spun_cell.py:89-90` `_BASS_FIGURE_OPENING = 0` / `_UPPER_FIGURE_OPENING = 2`, applied by
`figure_opening_offset` at `:96-110`). That is root 1 of the 2026-09-21 measurement restated as a
property of the draw: a per-piece choice has no authority over a per-bar identity.

And the three 2026-09-22 builds each report exactly ONE number -- the within-statement leap-bounded
chord-tone share, which is **#0404's** metric (0.616 -> 0.919 screened; 0.616 -> 0.657 at the anchor
lever; Bach 0.943). **Not one of them reports a bar-repeat count.** This finding's only census
remains 2026-09-21: 72 literal pairs over `prelude` seeds 1-20, 499 bars, and the march that moved
it to 68 is not on master either.

### #0415 owns the RE-VOICE THE FIGURE'S ANCHOR build, and the reason is the POPULATION

The 2026-09-22 ruling *"Stop hard-anchoring the figure to the chord ROOT. Anchor it on root / third
/ fifth"* is pasted verbatim into four findings -- `#0414:354`, `#0417:728`, `#0435:460`,
`#0515:391` -- and appears in **none of their `scope:` lines**. It is in this finding's, line 6.

Measured here, not assumed: `stamp_figure_register` has exactly **two** production importers,
`composition_model/device_schedule_model.py:69` and `composition_model/prelude_arch.py:91`;
everything else naming `figure_register_trajectory` is a comment. And `data/genres/`: `prelude` and
`toccata_prelude` are `form: device_schedule`, `prelude_arch` is `form: prelude_arch`, while
`invention`, `duetto` and `sinfonia` are `form: imitative` and never reach it. **The ruled lever
moves notes in the figuration genres ONLY -- which is this finding's population and not #0414's or
#0435's.** `#0417:865-874` and `#0515:471-489` reached the same conclusion independently and both
name #0415 as the nearest owner; both of those are `disposition: superseded`, and #0414's and
#0435's copies of the ruling say nothing about it, so recording it here is what keeps it findable.

It is not a free win. Moving the figure's opening off the root is this finding's OWN second owed
mechanism ("move the opening chord tone per bar", the 2026-09-21 section), which the 2026-08-05
ruling set aside. The anchor ruling reopens that door for the figure's OCTAVE; whether it reopens it
for the opening chord TONE is the question below, and it is the operator's.

### Refuted, with the measurement, so none is re-proposed

1. **The march across barlines** (`spun_rosalia._spin_bar_rosalia`): 72 -> 68 pairs, 28 removed and
   **24 created**, 43 of the 44 survivors with neither bar touched. Also `continue_code_drain.md`
   section 4.
2. **Screen inside the feasibility sets** (`237245a7a`, wiring a): arpeggio figures 5 of 8 seeds ->
   1, octave-snap `(-7, 7, -7)` 0 -> 3, note counts -38% on three of six seeds.
3. **Screen at the cell draw alone** (`237245a7a`, wiring b): 5 of 8 seeds refuse on
   `companion_admits`; rebuilt octave-blind it passes vacuous cells and rejects a real arpeggio for
   1 window of 42.
4. **Drop unclean anchors at the rotation** (`cb8516a60`): 0.616 -> 0.657 against Bach 0.943, and
   blind Bob on `prelude Bb/4` did not confirm the target fixed.
5. **A bare ban on repeating an earlier bar** -- operator 2026-09-21, *"scrambling is not the same
   as going somewhere"*. **Moving the SEAT** to separate two bars -- the named hard stop.

### Genuinely open, and the smallest correct next step

**First, a measurement this file has never taken at master, and it is a PREDICTION check, not a
probe.** Re-run this finding's own census -- literal upper-voice bar repeats, `prelude` seeds 1-20,
bars at least two apart, identical in onset/pitch/duration. Every engine half built since the
census was reverted (`0ff61f249` reverts `237245a7a`; `d4898ef2c` reverts `cb8516a60`), so the
prediction is **exactly 72 pairs**; any other number is a full stop and means something else moved.
Use `--workers 1` -- `compose_run.py`'s pool reported 5 of 8 seeds FAILED when they had not (this
file, SECOND BUILD, instrument fault 2).

**Then the fork, which is the operator's.** The two mechanisms the measurement leaves are both cell
**variation**, never cell **fitting**, so neither is answered by SCREEN AT THE DRAW (which ruled on
bending a cell, not on which cell sounds):

- **A second cell per span.** The seam already exists: `device_schedule_seat.py:269` draws the head
  and `:275-281` draws a derived companion through `draw_derived_companion` / `companion_admits`.
- **Vary the opening chord tone per bar** -- `spun_cell.figure_opening_offset:96-110`, which
  reopens the 2026-08-05 ruling.

### Blockers that are rulings, not engineering

- **2026-08-05, the rotation opening.** `spun_cell.py:160-168` records its measurement: over 233
  composed bars the figure opened on the root 33% and the fifth 48%, and the lowest sounding voice
  stated the planned chord root on **1.7% of bars**. Moving the opening puts the bass off the root
  again.
- **2026-07-13, no re-fit.** `spun_cell.py:130-137`: snapping every note "flattened the subject into
  a chord-tone arpeggio and, spun fast, collided adjacent notes into a stutter".
- **2026-08-16, "make the harmony move"**, encoded as `body_max_root_run: 1`
  (`data/genres/prelude.yaml:32`, read at `brief/brief_resolver.py:323`). It forbids only ADJACENT
  identical roots and is silent on a return, which is this finding.
- **2026-09-22, SCREEN AT THE DRAW** -- spent by build, and never addressed this finding's defect.
- **Bob cannot discharge this** (the 2026-09-21 parking section stands): he reads notes and has
  called the photocopy three times, but he cannot choose between two legitimate designs.

**Doc drift carried, not fixed here** (this pass appends to this finding only):
`workflow/continue_code_drain.md` item 1 of *THE STOPPING CONDITION IS GONE* still advertises SCREEN
AT THE DRAW as the live direction for "#0404 + #0415", after three builds refuted it and the ear
named a fourth root.

## 2026-09-23 -- THE ANCHOR LINE WAS BUILT ONCE AND IS REVERTED: the register lever works, the moving peer cannot take it

The 2026-09-22 ruling *"re-voice the figure's anchor"* (owned here, see the drain-triage section
above) was designed, predicted in writing, built once and composed once. **The figure half did
exactly what was predicted; the second voice did not, and that is a hard stop.** The build is
preserved at **`1714fc477`** (wip) and undone by the commit after it; `git revert` of that revert
restores it whole, its 20 checks included. The disposition is unchanged.

### The instrument, and this finding's first census on master since 2026-09-21

`tools/probe_bar_repeats.py` (new, stays): literal bar repeats in BOTH voices, every pair of distinct
bars (adjacent and not, same-chord and cross-chord), plus the figure's per-bar register move (centre
and opening, per voice) and the lowest-downbeat-voice-on-the-root rate. It reproduces the drain
reader's **16** upper-voice pairs on `drain0922/output/f0404base` exactly. Seed set, `--workers 1`:
`prelude` C/1 C/2 C/3 Bb/4 G/5 Eb/6 (`--home-key` as named) and C/11-18. Base composed at master
`4834937bd` (C/2, C/3, Bb/4, G/5, Eb/6 are byte-identical to f0404base; C/1 differs in one note, bar
13, the L010 amendment).

**Base: 74 literal pairs in 333 bars = 0.222 per bar** (v0 47, v1 27; adjacent 8; cross-chord 40);
this finding's own definition (upper voice, bars at least two apart) **45**; 14 of 14 pieces carry
one. Seven of the 74 are the pedal family's held bass, which repeats by design.

### The rule, as built

- The OCTAVE is exactly today's (`figure_register_trajectory`, register targets unchanged; the DP never
  sees the figure -- S13.7/S13.14 untouched, so the ruling's STOP condition did not fire).
- A bass figure and `spun_parallel` (#0329) keep the root.
- An upper figure opens on a THIRD or FIFTH within an octave of its ear-tuned opening: the fifth
  below its seated root, the third above it, or the fifth above it -- never the root (2026-08-05) --
  each only where its cell is born in compass (one test, `seat_window.anchor_cell_fits`, shared with
  the rotation).
- Key: not the voice's previous opening pitch, then not the one two bars back, then nearest the
  previous opening, then nearest the ear-tuned third. The two exclusions are what a proximity rule
  gets wrong: it prefers a COMMON TONE (distance 0), and with one invariant cell a shared opening IS
  the earlier bar -- the cross-chord half of this finding -- while its neighbour return is *"bar 3 is
  a copy of bar 1"*.
- Corpus ground (`motion_preludes`, 20 pieces, running voice's bar openings): same pitch as the
  previous bar 48/312, as two bars back 32/235 -- and 12 of the 20 pieces never do the first, 12
  never the second, **8 never either**; the pooled rates are carried by 846/847/872, whose figure is
  re-derived per chord so a shared opening does not replay the bar. Median opening move 3.00. (The
  preserved build's module docstring says "neither in 12 of the 20"; 8 is right, 12 is each alone.)

### Predictions (written before the build) against the one confirming compose

| | base | predicted | measured |
|---|---|---|---|
| errors (E010) | 0 | 0 | **0** on all 14 |
| upper-figure bar-opening move, median | 5.00 | 3.00 (2.5-3.5) | **3.00** |
| both-voice opening move / per-bar CENTRE move, median | 4.00 / 3.67 | 3.0-3.5 / 3.0-3.5 | **3.00 / 3.17** (Bach 2.46) |
| literal pairs, both voices | 74 (0.222/bar) | 40-55 | **59 (0.177/bar)** -- missed high |
| ... this finding's definition | 45 | -- | 38 |
| pieces carrying a pair | 14/14 | >= 12/14 | 12/14 |
| **lowest downbeat voice on the planned root** | **0.839** | **0.82-0.85** | **0.567 -- HARD STOP** |
| warnings | 40 | -- | 50 (`chord_not_stated` 36 -> 46, one new `unrooted_arrival`) |
| notes moved (E011; a listener named this fault, so no bar applies) | -- | >= 25% | 30.56%, 0 of 14 bit-identical |

### Why it is reverted -- the second voice, localised

Split by what the upper figure opens on, lowest downbeat note on the root:

| figure opens on | `spun_dialogue` (moving peer) | `spun_gesture` (held) | `spun_suspension` |
|---|---|---|---|
| the third, base | 133/141 | 9/9 | 11/14 |
| the third, build | 52/54 | 3/3 | 5/5 |
| **the fifth, build** | **0/88** | 7/7 | 11/14 |

The held families keep the root under a fifth; the moving peer never does. `spun_peer.
_ranked_peer_positions` ranks its PINNED downbeat `(cons, clear, root, ...)`: imperfect consonance
with the figure outranks the root. Under a figure on the fifth the root is a perfect fifth below it,
so any imperfect interval wins -- a non-chord tone if need be: `prelude` Bb/4 bar 4, B-flat major,
figure F5 over **A2**. **It is the 2026-08-05 mechanism one member over.** Then an upper figure on
the ROOT made the bass root an octave; now one on the FIFTH makes it a fifth. Both are perfect, the
peer ranks perfect under imperfect, and so only the THIRD makes the root the uniquely best bass note
-- which is exactly why the anchor was hard-set to the third, and why re-voicing the figure alone
cannot work while the peer ranks this way.

**Bob was not asked.** The stop fired before the ear gate: a surprise and a follow-on fault on the
2026-08-05 guard. A piece whose bass leaves the root in 88 bars rebuilds the fault that ruling was
made against; the ear could only name it again.

### What re-taking this needs, and it is a SECOND-VOICE decision

*(Taken the same day as the combined attempt and found NECESSARY BUT NOT SUFFICIENT -- the anchor
must also refuse a diminished fifth. See the second 2026-09-23 section below.)*

The figure half is done and correct at `1714fc477`. What it needs before it can sound is one change in
the moving peer: on the PINNED downbeat, the root must outrank a PERFECT consonance with the figure,
with only a DISSONANCE still ranked above it -- i.e. `cons` split into "clash" (first, as now) and
"perfect vs imperfect" (under `root`). The pinned branch's own docstring already says a travelling
line must not pull the bass off its root; `cons` conflates a clash with a preference. It is near
byte-identical at master by construction (an upper figure opens on a fifth in 1 of 186 base bars),
and it is NOT the key order #0404 refuted (that was the UNPINNED whole-bar onset). Its cost, stated:
a bare fifth or twelfth between figure and bass on the downbeat of roughly half the upper-figure
bars, and hollowness is what Bob has faulted at cadences -- so it is ear-gated, and it is a second
mechanism, which this session's one-build rule forbade taking.

Even then the census will not reach 40-55: the residue is the tonic reached the same way twice (C/1
bars 1/5 still pair), `spun_parallel`'s fixed root openings meeting dialogue openings on the same
pitch, and the pedal bass (7 of the 59).

**Do not re-propose:** the anchor line WITHOUT the peer's root key (`1714fc477`: peer on the root 0/88
under a fifth). Everything in the refuted list above still stands.

The carried doc-drift note at the end of the previous section is stale: `continue_code_drain.md`
item 1 already reads *"BUILT AND REFUTED THE SAME DAY -- this is no longer a direction"*. Item 5
there now records this build's outcome.

## 2026-09-23 (second) -- THE COMBINED ATTEMPT: the root rule works, the guard fails on DIMINISHED chords, REVERTED

The coordinator, under the operator's delegation, ordered ONE combined attempt: (a) the anchor line
exactly as built; (b) the second-voice rule named above -- on the pinned downbeat the moving peer
ranks the chord ROOT above every consonance, only a dissonance above the root, the
perfect-versus-imperfect preference under it; (c) the docstring count. Built once, composed once,
and **stopped on the guard**. Preserved at **`dd6571e7f`** (wip), undone by the commit after it.

**Sha map, because the branch was rebased onto master `fc511092e` first:** the first build is now
**`1714fc477`**. It was `30c4174ff`, then `a38812a80` after that rebase; a second rebase onto master
`7c5f4cf1e` at the end of the session moved all three builds again (combined `ec563f249` ->
`dd6571e7f`, final `1ee4cd6a4` -> `ef404b4a4`), and every sha in this file and the two docs is the
final one. Log entries and commit messages, never edited, carry the older shas.
The re-composed base is byte-identical to the `4834937bd` base on all 14 pieces, so the base
numbers stand.

### (b) as built, and why it is not #0404's refuted key order

`spun_peer._ranked_peer_positions`, pinned branch only: `(cons, clear, root, tier, approach, seat,
step, contrary)` -> `(clash, clear, root, cons, tier, approach, seat, step, contrary)`, where
`clash` is `cons == DISSONANT_RANK` (the dissonance value, named once in `spun_vertical` and read by
`spun_suspension` too). #0404's `bar_change_rank` added a chord-membership term to the UNPINNED
whole-bar onset of a BASS-led span and moved it over or under the REGISTER keys (`tier`,
`in_window`): over them it bought the chord with a 21-semitone lurch, under them it was inert. This
adds no term and moves no register key -- the root's octave is still `seat`'s (2026-08-05), `tier`
stays where #0329 put it -- and it acts only where the plan already owes the root (#0381). It keeps
a ruled obligation working under a new figure opening; it does not raise the root rate past the
pin. Reject fixture `tests/spun_peer_pinned_root_test.py` fails on the old key (checked).

### Predictions (written before the run) against the one compose

| | base | 1714fc477 alone | predicted | measured |
|---|---|---|---|---|
| errors | 0 | 0 | 0 | **0** |
| upper-figure opening move, median | 5.00 | 3.00 | 3.00 exactly | **3.00** |
| centre move, median | 3.67 | 3.17 | 3.17 exactly | **3.17** |
| literal pairs, both voices | 74 | 59 | 59-66 | **62** (v0 38, v1 24; 12/14 pieces) |
| chord_not_stated | 36 | 46 | 34-41 | **28** -- better than predicted |
| parallel_perfect | 0 | 0 | 3-8 | **3** |
| peer on the root under a fifth opening | -- | 0/88 | >= 80/88 | **70/88 -- missed** |
| **lowest downbeat voice on the root** | **0.839** | 0.567 | 0.83-0.86 | **0.797 -- guard FAILED (0.82)** |
| notes moved (master's onset-based probe) | -- | -- | -- | 26.55%, 0 of 14 bit-identical |

**Bob was not asked.** The guard failed and the miss was a surprise; both are hard stops.

### The root, and it is the anchor's, not the peer's

The 18 fifth-opening bars where the root is still lost, split by the chord's own fifth:

| figure opens on the fifth of | peer on the root |
|---|---|
| a chord with a PERFECT fifth | **70/71** |
| a DIMINISHED chord | **0/17** |

On a diminished chord the fifth is a TRITONE over the root, so a root under the figure's opening is
a dissonance and the new key -- correctly, by its own rule -- does not buy it. Every miss is a vii°
or ii°: `prelude` Bb/4 bar 2 (A C E-flat, figure opens on E-flat), F/E, Em/D#, C/B, G/F#, Em/F#,
Eb/D, Cm/A, Gm/E, Bm/G#. **The anchor line admits the diminished fifth as an opening, and must not**:
it is the "turkish" b5 of planner_authority.md S12.6 (a figure hammering a chord's diminished fifth
as its pivot), reached through the anchor instead of the rosalia. The rule was written "third or
fifth"; the corpus reading behind the ruling (S2's "root, third, fifth") is of a triad whose fifth
is perfect.

With that one condition the estimate -- not a prediction for a run -- is the 17 bars back on their
third, where the base puts the root under a diminished chord 16 of 23: about 255/305 = 0.84.

### Also found

- `tests/half_bar_clock_test.py::check_a_change_onset_is_a_line_onset_never_a_tritone` goes red:
  its FOIL used the pinned downbeat's old key to reach a tritone (F2 under a D5 figure over G); the
  new key takes the root G there. The test's subject (the change onset) is untouched; its foil must
  be re-derived with the new key. Red at `dd6571e7f`, green here.
- chord_not_stated IMPROVED past the base (36 -> 28) where I predicted about 38: stating the root
  under the fifth fills the chord the figure's fifth-opening cell leaves open. Not understood beyond
  that; recorded, not claimed.

### What the next attempt is, and it is small

*(Taken as the FINAL attempt the same day, `ef404b4a4`: every number as predicted, and blind Bob
refused 3/3. See the third 2026-09-23 section below.)*

`dd6571e7f` plus: (1) in `planner.figure_anchor_line._members`, a fifth (below or above) is a member
only where it is a PERFECT fifth over the root; (2) the `half_bar_clock` foil re-derived. The 20 +
4 checks stay; add a reject fixture for the diminished fifth. It is still one change with coupled
parts, and it still goes to Bob on the three pieces named (Bb/4, C/1, and one with many fifth
openings) before it ships.

**Do not re-propose:** the anchor line without the peer's root key (`1714fc477`); the combined
change with a diminished fifth admitted (`dd6571e7f`: guard 0.797).

## 2026-09-23 (third, FINAL) -- perfect fifths only: every number as predicted, blind Bob REFUSES 3/3, REVERTED

The coordinator approved one final attempt, principled rather than a knob: a figure opening on a
diminished fifth is the flattened fifth refused in planner_authority.md S12.6. Built on `dd6571e7f`,
composed once, gated green, read blind. **Refused on all three pieces; reverted.** Preserved at
**`ef404b4a4`** (wip), undone by the commit after it. No further attempt; the coordinator sets the
disposition from this outcome.

### The change

`dd6571e7f` plus: (1) `figure_anchor_line._members` admits a fifth (below or above) only where the
chord's fifth is PERFECT -- the root's perfect fifth is a chord tone -- so a diminished chord keeps
its third; (2) `half_bar_clock_test`'s change-onset foil moved to a figure the pinned root clashes
with (A5 over G, where the downbeat key still takes the tritone F2 from B2), the subject assertion
kept under the original D5 figure too, so nothing is weakened; (3) a reject fixture,
`check_a_diminished_chord_never_opens_on_its_fifth`, checked to fail on the old rule. Gates at
`ef404b4a4`: 237 targeted checks, lawcheck `--new-only` exit 0, M008 measured (largest module 80,
largest function 27), validate clean.

### Predictions (written before the run) against the one compose

| | base | combined `dd6571e7f` | predicted | measured |
|---|---|---|---|---|
| errors | 0 | 0 | 0 | **0** |
| lowest downbeat voice on the root | 0.839 | 0.797 | >= 0.82, point 0.835 | **0.836** |
| upper-figure opening move, median | 5.00 | 3.00 | 2.5-3.5 | **3.00** |
| centre move, median (Bach 2.46) | 3.67 | 3.17 | 3.0-3.5 | **3.33** |
| literal pairs, both voices | 74 | 62 | 58-68 | **59** (upper 33, lower 26); #0415's definition 45 -> 33 |
| chord_not_stated | 36 | 28 | 26-34 | **31** |
| parallel_perfect | 0 | 3 | 2-6 | **4** |
| peer on the root under a (perfect) fifth opening | -- | 70/88 | -- | **70/71** |
| notes moved (onset-based) | -- | 26.6% | 24-28% | 21.25% -- below range: the 17 diminished bars and the openings after them went back to base |

The mechanism was understood and every musical number landed. **The ear refused it.**

### Bob, blind, fed only `bob.md` and a neutrally named `.note` (Bb/4, C/1, C/18 -- C/18 has 9 fifth openings)

**`prelude` Bb/4 -- REFUSE.** *"It has parallel fifths between the outer voices, twice. The bass
contradicts the tune at the two places where the harmony is meant to arrive. The second half mostly
re-deals bars from the first half at the same pitch."* His first fault: *"Parallel fifths, bar 17 ->
18. A5 over D3 moves to G5 over C3 ... structural, not hidden by the figure"*, and the second pair
at bars 8 -> 9. Replays: *"19 replays 11 ... the closest to a literal copy"*; bars 8/1, 16/4, 14/9
five notes of six.

**`prelude` C/1 -- REFUSE.** *"Bar 5 replays bar 1. The upper voice is identical note for note,
over the same C3 on the downbeat, four bars later"*; *"bar 24's upper voice is bar 1 exactly (the
third time)"*. Worst fault: *"The bass does not support the figure, and the two voices move in step
at dissonant intervals"* -- parallel fourths and ninths, bar 21 *"the worst moment in the piece"*;
bars 26-27 *"six beats of bare fifths, octaves and fourths"*.

**`prelude` C/18 -- REFUSE.** *"For about a third of its length the two hands are playing different
chords, and the middle section replays itself instead of going anywhere."* Replays: *"Bar 18
replays bar 13 ... the plainest copy in the piece"*; bars 16 and 20 replay 11; bar 22 replays 14.
Root cause as he states it: *"the figure's repeated high note sits a 7th or 9th above the bass on
the downbeat chord in bar after bar ... In this kind of figure the repeated note should be the most
consonant one. Here it is the most dissonant."*

### What the refusal says, sorted by whose fault it is

- **This change's own, and the first fault named on Bb/4.** Both parallel fifths there are NEW
  against the base (Bb/4's base trace has no `parallel_perfect`; the final's two are exactly bars 9
  and 18) and both are the mechanism: a root a PERFECT fifth under a fifth-opening figure, entered
  in similar motion from a barline that was also a fifth. This was predicted (2-6 new
  `parallel_perfect` over the set) and accepted as a warning; the ear hears it as structural. The
  peer's pinned downbeat cannot see the previous bar (`_first_parallel_free` is called without the
  seam), so it cannot refuse the root there. Making the fifth ship requires that seam veto -- a
  third part, and outside this attempt.
- **Not removed by it: the replays.** C/1 bar 5 = bar 1 survives because bar 1 is the voice's first
  figure bar (the ear-tuned third) and bar 5, a returning tonic reached through a different
  harmony, re-finds the same nearest member; the two-bar exclusion window cannot see four bars
  back. C/1 bar 24 is `spun_parallel`, whose root opening the rule leaves alone. On C/18 the
  anchor line moved WHICH bars coincide rather than removing the coincidence (base upper pairs
  1/7, 1/11, 7/11, 13/16, 13/18, 13/20, 16/18, 16/20, 18/20; final 11/16, 11/20, 13/18, 14/22,
  16/20). This is 2026-09-21's root 3 again: a bounded line over a small chord set is periodic, so
  travel relocates a collision rather than removing it.
- **Not this change's: the cells.** Bob's root cause on C/18 is the drawn cell's repeated high
  note sitting dissonant against the bass, and C/1's parallel fourths and ninths are the peer's
  unpinned onsets against the cell -- #0404's and #0513's territory, present at the base.

### Carried forward, so none of it is re-proposed

The three builds, all on the branch's own history: `1714fc477` (anchor line alone -- peer drops the
root under the fifth, 0/88), `dd6571e7f` (+ the peer's pinned root -- diminished fifths open on the
tritone, guard 0.797), `ef404b4a4` (+ perfect fifths only -- all numbers as predicted, Bob 0/3).
What stands from the work: the anchor lever is real and measured (upper-figure opening median
5.00 -> 3.00 with the octave untouched, S13.7/S13.14 intact); a figure may open on its fifth only
if the second voice both states the root under it AND vetoes the fifths that root makes across the
barline; and **the anchor does not reach this finding's own defect** -- literal replays fell 74 ->
59 and every piece Bob read still replays a bar.


## Resolution 2026-09-23 -- WONTFIX: every ruled and proposed mechanism is built and refused; the remaining lever is the one #0508 closed on

Disposition set by the drain session under the operator's delegation of 2026-09-22 (*"make sensible decisions
yourself"*). The operator refused *"leaving it"* on 2026-09-21; this closes it only after every mechanism on the
record has been BUILT and refused, and says so.

**The premise stands on master and is measured.** `tools/probe_bar_repeats.py` (landed here; it reproduces the
reader's 16 upper-voice pairs on the six f0404base seeds exactly): 74 literal bar-repeat pairs over 14 prelude
seeds, both voices. Only 9 of 16 upper pairs on the six seeds are a returning root; 7 are different chords that
open on the same pitch.

**Refused, all of them:**

| mechanism | outcome |
|---|---|
| the march across barlines | 72 -> 68 pairs, 24 new; reverted 2026-09-21 |
| the screen at the draw, two wirings; the octave-blind screen | built and reverted (the draw is per PIECE, so no screen can tell two bars of one piece apart) |
| dropping unclean anchors (`cb8516a60`) | reverted; Bob did not confirm |
| the operator's RE-VOICE THE ANCHOR ruling, alone (`1714fc477`) | the register move halved (5.00 -> 3.00) and the bass left the root (0.839 -> 0.567): the 2026-08-05 guard -- hard stop, reverted |
| + a root-first second voice (`dd6571e7f`) | the guard missed at 0.797 (diminished chords opened on their tritone) -- hard stop, reverted |
| + perfect fifths only (`ef404b4a4`) | every predicted number landed (0 errors, root 0.836, opening move 3.00, pairs 74 -> 59) and blind Bob REFUSED all three pieces: new parallel fifths across the barline (Bb/4 bars 8-9, 17-18), and the replays he hears survive (C/1 bar 5 is bar 1; C/18 bars 16/18/20 replay 11/13) |

**What is left, and why it is not a session's lever.** A replay is the same drawn cell over the same opening pitch.
Moving the opening (the anchor) moved WHICH bars coincide and bought fifths across the barline; the replays left
are a tonic reached the same way twice, `spun_parallel`'s root openings (#0329's ruling) meeting dialogue openings,
and pedal-bass repeats. Removing them needs either a figure that VARIES per bar (the derivation vocabulary -- #0508,
closed wontfix on the same day) or a second voice placed jointly with the figure so a changed opening does not buy
a new fault underneath (the structural root #0508 closed on).

**Reopen when** the prelude's voices are seated jointly or its figure vocabulary can vary a bar's cell, and re-run
from `ef404b4a4` then: it carries the rule, its tests (a diminished-fifth opening rejected; the root-first peer),
and a record of what a fifth opening still owes (a veto on the fifths its root makes across the barline).
**Do not re-propose** any row of the table, a bare ban on replaying a bar, moving the seat, or bending a cell.
