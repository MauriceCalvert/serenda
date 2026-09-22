---
id: 508
slug: the-alternation-cell-displaces-by-an-octave-so-the-melody-lives-in-a-fifth
severity: medium
disposition: open
scope: composition_model.device_schedule_seat (the figure-shape draw), the mined alternation cell, realizer (which note of the snap gets the length)
rules: []
blocked_by: []
---

# A prelude drawn on the alternation cell is one octave-snap on every beat, with the dissonance on the long note

## Problem

Blind Bob on `prelude --affect klage --seed 1001` (Cm, 2/4, 41 bars, **0 errors**, 2026-09-20).
Verdict: not fit to be auditioned, and his single biggest obstacle is the FIGURE, not the harmony:

> The octave-snap figure is the entire piece, and it must go or be broken. It runs on every beat of
> thirty-nine of forty-one bars; **it manufactures a four-octave range out of a melody that lives in
> a fifth**; it systematically assigns consonance to the sixteenth and dissonance to the note that
> actually sounds, which is why forty bars of C minor produce no grief; and because both voices play
> it identically, the two lines never become two singers -- they are one keyboard ornament
> photographed from different heights.

The trace names the cell exactly:

```
FIGURE   alternation 16th cell (-7, 7, -7)
```

Seven diatonic steps down, seven up, seven down -- an OCTAVE displacement, on a 16th. Every block of
the piece is that one cell (`D.trade` at bars 1-10, 11-15, 21-28; `D.sequence.up` at 16-18), handed
between the voices and otherwise unchanged.

## The two claims, both falsifiable, both his

1. **The range is a lie.** The piece spans C2-D#6, but every pitch above the band is a 16th flick;
   the notes that sound long sit in about D#4-D5. So the register arc is being satisfied by
   ornamental displacement rather than by a line that travels.
2. **The snap puts the dissonance on the long note.** In the figure the short note takes the
   consonance and the long note takes the friction -- bar 14 beat 2 (F over D on the 16th, then G#4,
   a tritone against D3, held three quarters of the beat and abandoned at the barline), bar 18 beat
   2, bar 25 beat 1, bar 37 beat 1. Bar 31 is the clearest: F#5, the consonant third over the D2
   pedal, arrives as the flick; G4, a fourth over that bass, is what sustains, so the 4-3 "resolves
   before it happens" and the fourth is walked away from in bar 32.

Claim 2 is the one that can be checked in code without an ear: it is a rule about WHICH member of the
cell gets the length, against the harmony of its slot.

## What to measure, and what NOT to make the work item

The corpus question is a DIAGNOSTIC, not a target (operator, 2026-09-19): where Bach writes an
octave-displacing alternation in a prelude, which member of the pair carries the length, and does he
run one unbroken on every beat of forty bars? The answer says whether the defect is

* the mined CELL (an octave displacement admitted where Bach's is a third or a sixth),
* the DRAW (one shape taken for the whole piece with no second idea -- compare seed 1002, which
  draws an even-8th shape and reads quite differently), or
* the REALISER (the right cell with the length on the wrong member).

Bob's sentence is the spec: *give the upper voice a real note on the beat that lasts, and find out
whether there is a melody under the glitter.*

## Not a class-wide klage fault

`prelude --affect klage --seed 1002` draws a different shape entirely -- 22 bars, 122 notes, plain
8ths, 0 errors and 0 warnings, no snap -- so this is the alternation cell's behaviour, not the
affect's. Any seed that draws the shape gets it.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre prelude --affect klage --seed 1001 --no-pdf --out output\f0508
```

41 bars, 0 errors, 14 warnings. (This seed composes only since #0480's spelling fix landed; before
that it refused at engrave and nobody had read it.)

## Related

- #0480: the fix that made this piece composable at all. Its 14 warnings are all `chord_not_stated`,
  which is #0467's class, not this one.
- Bob also notes the piece ends on a bare octave. That is NOT per se a fault: #0399's corpus
  calibration found unison/octave is 87.5% of Bach's two-voice final upper pitches. His objection is
  that it is the fortieth consecutive octave, which is this finding.

## Operator ruling 2026-09-21

**THE LONG NOTE TAKES THE CONSONANCE, AND A SECOND FIGURE IS FORCED INTO EACH PIECE.** Both halves,
in one change.

Half one: the note that actually SOUNDS long takes the consonance; the quick flick may take the
clash. Today it is the wrong way round, which is precisely why forty bars of C minor produce no
grief -- the ear never hears the dissonance that is notionally there.

Half two: a second figure is required per piece. One octave-flicking ornament running forty bars is
the other half of the complaint, and fixing only the length rule leaves both the monotony and the
fake four-octave range in place.

Dropping the octave figure outright is REFUSED: it loses a figure Bach attests, and it would leave
the wrong-note-gets-the-length rule broken for every other figure.

Consequence, accepted: every prelude's figure schedule moves; ear check after.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.

## HALF TWO is BUILT, and it works (2026-09-21)

Baseline first, on this tree, because the population has moved since the 2026-09-21 attempt:
**`prelude --affect klage`, seeds 1001-1020, is 17 of 20 error-clean.** The three errors -- 1006,
1007, 1015 -- are ALL one class, `unwarranted_chromatic` on a raised natural 6th or 7th in a minor
key. That is the baseline any attempt must not lose ground against.

Half two is the ruling's *"a second figure is required per piece"*. Three parts, and the third is
the follow-on fault the previous attempt stopped on:

1. **Distinctness is a CONTOUR test over the OVERLAP.** `companion_admits` requires the companion's
   contour to TURN OVER against the head's. The old rule was `cell != head`, a tuple inequality, and
   it delivered nothing: seed 1001's head `(-7, 7, -7)` drew `(-6, 7, -7)` -- one interval nudged
   one step, the same gesture -- and 25 of 30 drawn preludes ended with both figures in a single
   shape class. Non-empty by construction: `invert_cell` negates every interval and a drawable cell
   has no repeated pitch, so the inversion's contour differs at every position.
2. **Reach.** `phase_figure_slots` runs its head/companion parity across the PIECE rather than
   restarting per ground, so a ground split by a skipped climax or liquidation panel can no longer
   become two all-head grounds with no companion at all -- that was 2 of 30 preludes silently
   running one figure end to end.
3. **The companion draw answers to the head's own anti-blandness.** `draw_derived_companion` takes a
   `prefer` callable and the seat passes `device_schedule_cells.is_bland` (made public: one rule,
   two draws). The companion draw was a uniform `rng.choice` while the head's was ranked and gated
   -- an asymmetry that never showed only because the companion used to be a near-copy of a head
   that had already passed both.

Two candidate distinctness rules were measured and REFUTED before this one, and neither may be
re-proposed; both now carry reject fixtures in
`tests/device_schedule_companion_seat_test.py`:

* **A different SHAPE class.** No derivation of a scale head changes its shape class, so the gate
  empties for 9 of motion_preludes' 37 cells and 5 of preludes' 21. A gate that can empty is a bug.
* **Whole-tuple contour inequality.** It refuses the `(-6, 7, -7)` nudge and then ADMITS
  `(-7, 7, -7, 1)` -- the head SUBDIVIDED -- because a length change alone makes two tuples unequal.

**Evidence that it works.** Seed 33's companion is now the head's inversion
`(-2, 3, -3, 2, -2, 4, -4, 3, -3, 2, -2)`; seed 1018's is an inversion-family cell
`(-3, -2, 6, -4, -2, 6, -4, -1, 6, -2, -4)` and NOT the `run+` the previous attempt was pushed onto,
so part 3 held. Half two touches only the DRAW, never the realiser, so its draw behaviour is
identical with or without half one.

**Measured in ISOLATION, on the metre gate plus half two and nothing else:** `prelude --affect
klage`, seeds 1001-1020, is **18 of 20 error-clean against the 17/20 baseline.** It gains a seed and
introduces none. The two that remain, 1007 and 1015, are the pre-existing `unwarranted_chromatic`
class, untouched.

That isolation also CORRECTS an attribution: seed 1006 is repaired by half two alone, so the
speller repair built alongside half one is NOT what fixed it -- the figure schedule moving is. Half
two touches only the DRAW, never the realiser, so it is separable from half one by construction and
now by measurement.

## 2026-09-21 DEVIATION FROM THE RULING, and Bob's answer to half two's own claim

Two things the operator must see, and the second is the harder one.

### 1. The ruling said "both halves, in one change". Only half two landed.

Half one was built, measured and found **broken**: it snaps the long note of *every* sub-group, so
two groups over one chord land on the same rung and become identical (seed 1018 bar 23, baseline
`D5 F5 B5 | D5 F5 A5` becoming `D5 F5 A5 | D5 F5 A5`, a `literal_repeat` ERROR); and on the
ruling's own example, seed 1001 bar 31, a chord tone of the SLOT is still not consonance against
the sounding BASS, so it does not deliver the ruling's intent. Measured in isolation on the tree it
would land on, half one **loses a seed and gains none**:

| tree | `prelude --affect klage` 1001-1020, error-clean |
|---|---|
| baseline | 17 / 20 |
| + metre gate + **half two** | **18 / 20** |
| + half one + speller repair | 17 / 20 |

So half two landed alone at `86d18826` and half one is held, unmerged, marked DO NOT MERGE in its
own subject line. **Separability was proved, not asserted**: half two touches only the DRAW and
never the realiser. The same measurement corrected an earlier attribution -- seed 1006 is repaired
by **half two alone**, so the speller pass-2 deference built beside half one is not what fixed it,
and this population demonstrates nothing for it.

**This is a departure from an instruction and only the operator can bless it.** Bob is the ear, not
the author of rulings, and no session may vary how work lands. **#0508 must NOT close
`implemented` on half two**: half of a two-half ruling is not the ruling.

### 2. BOB DOES NOT HEAR A SECOND FIGURE, and he read the landed piece

Half two's claim is in its own commit subject: *"the companion is a SECOND figure at last."* The
blind read taken tonight was of `output/f0507/prelude_Bb_33.note`, verified by sha256 to be
**byte-identical** to the file `86d18826` produces -- so this is a read of the landed change, not
of a neighbour.

Asked to describe the recurring figure and say how often it changes, he answered without being
asked about companions at all:

> *"Two interleaved strands at semiquaver speed: one note struck six times as a pedal, and between
> its strikes a six-quaver line... **Bars 7-10 invert it** (1̂-2̂-1̂-3̂-2̂-1̂, pedal below). That is the
> entire vocabulary. **Beyond that inversion and a change of pitch level, it does not change once
> in twenty-two bars.**"*

He **perceived the companion block** -- bars 7-10 are exactly where half two changes the piece --
and classed it as the head INVERTED, not as a second figure. He then ranked *"one figure, never
varied"* as the piece's **second worst fault**, and named the piece's worst fault as inertness.

So on its own target half two is **not corroborated by the ear**: it moves the notes and buys a
seed of error-cleanliness, and the listener still hears one figure. That is not a fault-scoped
refusal to be set aside -- the fault he names IS this half's target.

**It was left on master rather than reverted**, and the reasoning is recorded so the operator can
overrule it: it introduces no error, it gains a seed against the tree it landed on, and reverting a
measured improvement on a midnight judgement call would be a second unilateral decision on top of
the first. But it is **unvalidated by the ear on its own claim**, and that is the state he should
be shown.


### The contour AXIS is refuted, not just this rule -- do not propose a fourth of the same kind

Read out of the code rather than inferred. `companion_admits` is
`_contour(cell)[:n] != _contour(head)[:n]`, and its own non-emptiness proof is *"`invert_cell`
negates every interval... so the inversion's contour differs at every position"*. Those are the
SAME FACT: the transform that guarantees a contour gate can never empty is the one that turns the
contour over everywhere, and that is precisely what Bob heard as *"the head INVERTED"*.

That makes three refuted rules of one kind -- a different shape class (empties for 9 of 37 cells),
whole-tuple contour inequality (admitted the head SUBDIVIDED), and now contour-over-the-overlap.
**Three refutations of the same kind means the axis is wrong, not the threshold.**

The hypothesis left, stated as untested: what is missing may be a second RHYTHM. `sequence_cell`,
`invert_cell` and the derived run keep the source's rhythm note for note, and `_figure_slots`
excludes the panels that would bring `diminish_cell` and `augment_cell`; `subdivide_cell` and
`ornament_cell` do change rhythm and are unexplored. The corpus question comes first and is
measurable today: **does Bach's second figure in a prelude differ from his first in rhythm, in
note count, or only in contour?**

## OPERATOR RULING 2026-09-22 -- THE SPLIT IS BLESSED, AND THE AXIS IS THE RHYTHM

**Half two stays on master.** The session that landed it alone at `86d18826`, against the "both
halves, in one change" ruling, is retrospectively blessed.

His reasons, as put to him and accepted: separability was **proved, not asserted** -- half two
touches only the DRAW and never the realiser; half two is measured better on its own
(**18/20 against 17/20** error-clean over `prelude --affect klage` 1001-1020, no new errors); and
half one as built is **broken**, so holding half two hostage to it costs music for the shape of a
ruling. Half one introduces a `literal_repeat` ERROR (seed 1018 bar 23) and does not deliver the
intent on the ruling's own example (seed 1001 bar 31), and it loses a seed and gains none.

**`s/f0507-metre` (`a2a4179b9`) stays held and DO NOT MERGE.** Half one is not to be merged; if it
is ever wanted it is rebuilt, not revived.

**#0508 stays OPEN, and its axis has moved.** Half two is still unvalidated by the ear on its own
claim -- blind Bob read the landed piece and called the companion *"the head INVERTED... that is
the entire vocabulary"*, ranking *"one figure, never varied"* as the piece's second worst fault.
The blessing is of how the work landed, **not** of the claim in its commit subject.

**The contour axis is closed.** Three rules of one kind are refuted, and by construction:
`companion_admits` tests whether the contour turns over, and `invert_cell` negates every interval,
so an inversion is simultaneously the maximally admissible companion AND the thing guaranteeing
the gate never empties. **Do not propose a fourth contour rule.**

**What is live is the RHYTHM.** `sequence_cell`, `invert_cell` and the derived run all keep the
source's rhythm note for note, and `_figure_slots` excludes the panels that would bring
`diminish_cell` and `augment_cell`; `subdivide_cell` and `ornament_cell` do change rhythm and are
unexplored. The corpus question comes first and needs no ruling: **does Bach's second figure in a
prelude differ from his first in rhythm, in note count, or only in contour?**
