---
id: 507
slug: the-preludes-3-4-bar-groups-six-and-six-so-the-barline-does-no-work
severity: high
disposition: implemented
scope: data/mined/motion_preludes (the figure pool's 3/4 cells), composition_model.device_schedule_cells (the cell draw), brief.brief_resolver_metre (the palette that offers 3/4)
rules: []
blocked_by: []
---

# A 3/4 prelude's figure groups 6+6, so it reads as compound duple with barlines that do nothing

## Problem

Blind Bob, asked plainly whether a 3/4 prelude phrases in its own metre
(`prelude Eb/34` pinned to 3/4, 23 bars, 0 errors, 2026-09-20):

> No -- it fights the metre, and the fight is structural rather than incidental. The twelve-
> semiquaver cell is built in two mirrored halves of six: the first six climb away from the axis,
> the second six fall back to it, and the salient event (the leap to the fifth) recurs at
> semiquavers 2 and 7. That divides the bar **6+6** -- two dotted crotchets -- so the ear hears a
> compound duple pulse, 6/8 twice over, while the barline insists on three crotchets. **Beat 2
> receives no articulation of any kind in fourteen of the twenty-three bars**; beat 3 is marked
> only by the axis note returning, which is the same event that marks the two off-beat semiquavers
> around it.

And the control he supplied himself, unprompted:

> The one genuinely metrical gesture in the piece -- the five-semiquaver B-flat in bar 10 that spans
> beat 2 entire -- works precisely because it acknowledges a three-beat bar to syncopate against,
> and it happens once. Bars 19-21, in quavers, do group plausibly in three, which rather proves the
> point: the same material in a slower rate finds the metre the fast version cannot.

**This is the genre's own 3/4, not an artefact of how that piece got its metre.** The piece Bob read
had its metre pinned by a brief (#0478), so the obvious objection is that a pinned metre forced a
figure drawn for another one. It did not: seed 33 DRAWS 3/4 from the palette with no pin, and its
bar 1 carries the same twelve-semiquaver axis cell --

```
D5 C5 D5 F5 | A5 F5 D5 A5 | F5 D5 A4 A#4     (seed 33, bar 1, upper voice, all 1/16)
```

-- axis, lower neighbour, axis, third, fifth, third, axis, fifth, third, axis, and away. Same
shape, same 6+6 reading, drawn rather than pinned. Both pieces are error-clean.

## What must be measured before any fix

The claim to test is Bob's, against the corpus and not against a ratio (operator, 2026-09-19):

1. **Bach's own 3/4 prelude figures.** Where the WTC preludes run semiquavers in 3/4, does the
   salient event fall on beats 2 and 3, or does the figure group 6+6 as ours does? If Bach's do
   articulate the three beats, the mined cell is being drawn into a metre its internal grouping
   contradicts and the draw is the defect.
2. **Which cells the 3/4 draw actually reaches.** `mined_metres("motion_preludes")` offers 3/4, so
   some pool cell attests it; the question is whether the cell drawn for a 3/4 piece is one mined
   FROM a 3/4 bar or one re-fitted to twelve semiquavers from elsewhere.
3. **The articulation of beat 2**, directly: Bob's "fourteen of twenty-three bars" is countable
   from the `.note` for every 3/4 prelude seed, and is the cheapest possible check of the claim.

Only then whether the answer is a cell screen, a metre-aware cell draw, or a `metre_exclude` ruling
retiring 3/4 for this genre the way toccata_prelude retired 3/8 (#0476).

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre prelude --seed 33 --no-pdf --out output\f0507
```

24 bars, 0 errors, 0 warnings, 3/4 drawn from the palette.

## Related

- Bob's other refusals of this piece -- one invariant cell for fourteen bars, bars 19 and 20
  identical in both voices, no apex after bar 8 -- are the prelude's known repetition faults
  (#0415's class) and are not this finding's.
- #0476 retired 3/8 from toccata_prelude on an ear verdict; if 3/4 goes the same way for the
  prelude it is the same mechanism (`metre_exclude` in the genre YAML), and the same kind of
  ruling.


## MEASURED, the same day: the cell is drawn without ever consulting the metre it was written in

Bob's sentence turns out to be a four-line mechanism, and the number is worse than 3/4.

**`_draw_mined_cell` filters on two gates and neither is the metre the cell came from.** It admits
the first shuffled cell that passes `_fits_metre(cell, bar_length(brief.metre))` and `_interesting`
(plus the caller's seat gate). `source.metre` is recorded on every pool row -- the palette asserts
it is present -- and then never consulted by the draw. `_fits_metre` asks only that the cell DIVIDE
the bar. A cell whose own span is half the bar therefore tiles TWICE, and the piece's real period
becomes the cell's, not the metre's.

Over `data/grammars/device_schedule/motion_preludes_cells.yaml` (37 cells, 7 source metres), the
cells each metre can actually draw, by the metre they were MINED in:

| composing metre | drawable cells | mined in that metre | where the rest come from |
|---|---|---|---|
| 3/8 | 6 | **6** | -- |
| 4/4 | 15 | 12 | 2/2 x2, 2/4 x1 |
| **3/4** | 17 | **9** | **3/8 x6, 6/8 x2** |
| 2/2 | 15 | 2 | 4/4 x12, 2/4 x1 |
| 2/4 | 5 | 1 | 4/4 x4 |
| **6/8** | 17 | **2** | **3/4 x9, 3/8 x6** |
| **9/8** | 7 | **1** | **3/8 x6** |

**A 3/8 cell laid twice into a 3/4 bar IS Bob's 6+6.** Six of the seventeen cells a 3/4 prelude can
draw are 3/8 cells, whose period is half the bar; two more are 6/8. That is a compound-duple cell in
a simple-triple container, and it is why "beat 2 receives no articulation of any kind in fourteen of
the twenty-three bars" -- the cell's own boundary falls at the half-bar, where 3/4 has no beat.

And 3/4 is not the worst case, which is why this is now `high` rather than a prelude-metre
curiosity: **6/8 draws 15 of its 17 cells from a metre it was not written in, and 9/8 draws 6 of 7
from 3/8.** Only 3/8 and 4/4 are mostly served by their own material.

`device_schedule_metre_palette.mined_metres` has the same hole one level up: it computes
`drawable = {m for m in attested if any(_fits_metre(c, bar_length(m)) and _interesting(c) for _m, c
in pool)}` -- the `any` iterates the whole pool and **discards each cell's source metre `_m`**. So a
metre is offered because SOME cell fits its bar length, not because Bach wrote a figure in it.

### What this does NOT settle

The fix is a ruling, not a patch, because every route changes what the genres can compose:

* **Draw only a cell mined in the composing metre.** Honest, and it guts the palette: 6/8 would
  have 2 cells, 9/8 one, 2/4 one, 2/2 two. Several metres become effectively unavailable -- which
  may be the right answer, and is exactly the kind of narrowing #0476 made for toccata_prelude's
  3/8 on an ear verdict.
* **Admit a shorter cell only where its tiling AGREES with the metre's beat grouping.** A 3/8 cell
  laid twice is a 6/8 bar, so it belongs in 6/8 and not in 3/4; a 4/4 cell in 2/2 is the same bar
  re-barred and is fine. This is the musically correct rule and matches Bob's reading exactly, but
  it needs the grouping stated per metre rather than inferred.
* **Re-mine for the thin metres**, so each metre is served by its own material.

The 3/4 piece Bob refused and the naturally-drawn seed-33 3/4 piece are both still the evidence; what
has changed is that the cause is now named and counted rather than inferred from two pieces.

## Operator ruling 2026-09-21

**A REPEAT MUST FIT THE BEATS.** A short figure may repeat WITHIN a bar only where the repeat
agrees with where that bar's beats fall. So a two-unit figure may not tile a three-beat bar
six-and-six down the middle, which is the exact case that makes the barline do nothing.

This needs the beat GROUPING written down per bar type -- that is part of the work, not a
prerequisite session.

REFUSED, so neither is re-proposed: "own metre only" (a figure usable only in the bar it was
written for), because it drops 6/8 to two figures, 9/8 to one and 2/4 to one, making those bar
types effectively unusable; and retiring 3/4 from the preludes, which is the narrowest move but
leaves 6/8 and 9/8, which the measurement shows are worse.

If 6/8 and 9/8 come out too thin AFTER this rule lands, re-mine those metres then -- supply is a
second, separate question and must not be used to avoid the rule.

Consequence, accepted: every prelude re-draws. Ear check after, as verification.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.

## The ruling is BUILT and measured; and the residual 6+6 is now REFUTED as a cell problem (2026-09-21)

### What landed

`composition_model/device_schedule_cell_metre.py` -- `cell_fits_metre`, threaded through the cell
draw, the metre palette, the currency ranking, the shape ranking and the seat. Every pool row now
carries the metre it was MINED in (`SourcedCell`); `source.metre` moves from documentary to
load-bearing and the loader throws on a row without one. Two clauses sit over the old tiling test:
the statement's period must be commensurate with the DESTINATION's notated beat, and the two
metres' beats must be commensurate with each other. The beat is `theory.metre.beat_length`, so the
ruling's "beat grouping per bar type" is read where it already lived rather than restated (L002).

**The counted effect is exactly the one the ruling intended.** Cells a draw can reach (metre gate +
`_interesting`) over `motion_preludes_cells.yaml`, before -> after:

| metre | before | after | kept from |
|---|---|---|---|
| 3/4 | 17 | **9** | its own 9 only |
| 6/8 | 17 | **8** | its own 2 + the six 3/8 cells (a 3/8 cell laid twice IS a 6/8 bar) |
| 4/4 | 15 | 15 | unchanged |
| 2/2 | 15 | 15 | unchanged |
| 2/4 | 5 | 5 | unchanged |
| 3/8 | 6 | 6 | unchanged |
| 9/8 | 7 | 7 | unchanged |

`preludes_cells.yaml` moves the same way (3/4 11 -> 5, 6/8 11 -> 5, 9/8 5 -> 4, rest unchanged). **No
metre is emptied**, so `mined_metres` is byte-identical for all three pools -- same-metre-only,
which the operator REFUSED, would have left 6/8 with two cells and 9/8 with one.

A cell CAN be refused in the metre it was mined in, and that is the rule working: three rows across
the pools are a half-bar statement in a TRIPLE bar, each tiling its own bar twice with its boundary
at the half bar. That IS the 6+6 this finding was raised about, and a `source_metre == metre` escape
hatch would have re-admitted it.

Confirming compose, predicted before running and confirmed on every point: `prelude --seed 33`
stays 3/4 (the palette is unchanged, so the metre draw is bit-identical), 24 bars, 419 notes,
**0 errors, 0 warnings**, and the drawn cell is BWV 884's whole-bar 3/4 figure
`(2, -3, 3, -2, 2, -4, 4, -3, 3, -2, 2)`. `output/f0507/prelude_Bb_33.note`.

### The residual: Bob's routes 1 and 2 are REFUTED BY BACH, and route 3 is out of scope

A previous attempt built this same gate and blind Bob still refused the re-drawn 3/4 piece --
*"a piece in 6/8 wearing a 3/4 barline"* -- on a NEW root: the drawn cell does not repeat within the
bar at all, and its single interior leap falls at the half bar, so the bar is halved by the figure's
own INTERNAL shape. He named three routes that would fix it: the figure tiles the BEAT; its interior
gaps third the bar rather than halve it; or the bar's accentual profile distinguishes beat 1.

**The measurement this finding asked for first (item 1 above, "Bach's own 3/4 prelude figures") was
never taken. It is taken now, and it kills two of the three routes.** For every mined cell, the
salient interior boundary -- the onset of the note FOLLOWING the widest interval, which is Bob's
gap -- was tested against `theory.metre.is_pulse_onset` in the cell's OWN source metre:

| pool | cells | gap ON a pulse | gap OFF the pulse |
|---|---|---|---|
| `motion_preludes` | 37 | **7** | **30** |
| `preludes` | 21 | **5** | **16** |

**Bach puts the salient gap off the pulse roughly four times in five, in his own bars.** And the
specific cell Bob refused is BWV 884's, mined from a Bach 3/4 prelude, gap at 3/8 -- the half bar.
Bach wrote the thing Bob refused.

So, within this finding's scope:

* **Route 2 (a gap-position screen) is refuted.** As a filter it would reject 30 of 37 of Bach's own
  figures in Bach's own metres. As a *preference* it is the same claim wearing a ranking, and it is
  a knob reached for to silence a reported fault -- which the method forbids twice over.
* **Route 1 (the figure tiles the BEAT) is refuted the same way.** Almost every mined cell states
  the whole bar; requiring a beat-length statement would gut every pool.
* **Route 3 (the bar's accentual profile) is the only survivor and it is NOT a figure-pool
  question.** Bob's own counts say so: beat 1 took 48 attacks, beat 2 forty-four, beat 3 forty-six,
  with 16/15/17 notes longer than a sixteenth -- *"there is no downbeat in this piece."* Bach's 884
  works with this figure because the bass and the harmonic rhythm mark the bar; ours does not mark
  it at all. That is the accompaniment, the harmonic rhythm and the downbeat event -- outside
  `data/mined/motion_preludes`, `device_schedule_cells` and `brief_resolver_metre`, which are this
  finding's whole scope.

### What is settled, and what a later session must not redo

* The REPEAT rule is landed, counted and tested (`tests/device_schedule_cell_metre_test.py`, with
  the reject fixture for each clause including the same-metre half-bar case). Do not re-open it.
* Do not re-propose same-metre-only, or retiring 3/4 from the preludes: both REFUSED above.
* **Do not propose a screen or a preference on the cell's interior gap position.** Refuted here,
  30/37 and 16/21, against Bach.
* The live residual is route 3 and it needs a different scope. It should be carried as the
  accentual-profile question -- what marks beat 1 in a device-schedule prelude at all -- not as a
  cell-pool question, and it wants the operator's word on scope before code.

**Bob has not read the piece built here.** `output/f0507/prelude_Bb_33.note` is error-clean and is
the read owed. Expect him to repeat the 6+6 verdict; that will now be evidence for route 3, not
against the gate.

## BLIND BOB ON THE GATED PIECE: route 3 is now NAMED, and it is the degree-to-quaver mapping (2026-09-21)

`output/f0507/prelude_Bb_33.note` -- the piece built above, 3/4, 24 bars, 0 errors, 0 warnings --
read blind and asked only where he hears the downbeat. **He still hears 6+6, and he named the
producer himself, without being told what had been changed or what this finding contains.**

> It splits into **two halves of three quavers**, not into three beats... **The root falls on
> quaver 4, every time.** The moving line is 3^-2^-3^-1^-2^-3^. The local chord's ROOT therefore
> lands on quaver 4 -- the "and" of beat 2, the weakest position available -- and its THIRD lands on
> the downbeat. Bar 1: D-C-D-**B-flat**-C-D over B-flat. Bar 2: A-G-A-**F**-G-A over F. Bars 4, 5,
> 15, 17, 19, 20, 21, 22 -- all the same. **Twenty-two bars of systematic metric inversion.**

Two corroborations he supplied unprompted: the BASS roots the downbeat while the melody roots quaver
4, so each half-bar gets its own rooted arrival -- *"that is 6/8"*; and the figure's own gestalt is
3+3, with quaver 4 the contour's nadir, *"a restart, not a continuation."* Triple metre is asserted
in only four bars (3, 6, 9, 13), and because those are the REST bars *"they read as hesitations
rather than as metric assertions."* His conclusion: *"A listener will hear this piece in 6/8 from
beginning to end and never suspect it was conceived in 3/4."*

### What this settles

**The metre gate is NECESSARY AND NOT SUFFICIENT.** It closed the counted tiling mechanism -- a 3/8
figure laid twice into a 3/4 bar -- and that mechanism was real, is gone, and must not be re-opened.
It does not close this finding.

**Route 3 is no longer "the bar's accentual profile" in the abstract.** It is specific and it is
measurable without an ear: **which DEGREE of the bar's chord lands on which quaver.** Our figure
puts the third on the downbeat and the root on quaver 4, every bar, for twenty-two of twenty-four.
That is a property of the cell's contour READ AGAINST the seated chord -- not of the cell alone, and
emphatically not of where its widest gap falls, which is the measurement already refuted above (7 of
37 and 5 of 21 of Bach's own figures put the gap on a pulse in their own metre).

Bob's separately-named fault for this piece is **(d) inertness** -- bars 17-22 are six verbatim
reprints of bars 4, 14, 5, 4, 15 and 2. That is the stamp-not-develop family, #0496's and #0415's,
and it is NOT this finding's.

### Provenance of that read, stated so it is not over-claimed

Bob was given a build carrying this metre gate AND #0508's half two (a different companion figure).
Composed from the metre gate ALONE the piece is the same 24 bars, 419 notes, 0 errors, 0 warnings,
the same 3/4 and the same head cell; **the only bars that differ are 7-10, the one companion
block.** Every bar he cites -- 1, 2, 4, 5, 15, 17, 19, 20, 21, 22 -- is byte-identical between the
two, so his root cause and his inertness observation both transfer to the metre-gate-only piece
unchanged.

### What the next session must not do

* Do not re-open the repeat rule, and do not re-propose same-metre-only, retiring 3/4, or a screen
  or preference on the cell's interior gap position. All four are refused or refuted above.
* **Do not build the degree-to-beat screen tonight or on a session's own authority.** Whether a
  figure may be screened on the degree it lands on the downbeat is the same shape of question as
  #0404/#0415's cell-refit fork, which is parked on the operator. It changes what every figure genre
  can compose and it needs his word first.
* When it is built, the measurement it owes is Bach's: in his own motion preludes, which chord
  degree falls on the downbeat and which on the half-bar quaver. The gap measurement above is the
  model for how to take it and for how a refuted answer is recorded.

## THE OWED BOB READ, TAKEN 2026-09-22 -- and he does NOT repeat the 6+6 verdict

The section above recorded that *"Bob has not read the piece built here"* and expected him to
repeat 6+6, which would have been evidence for route 3. **He did not.** The piece reproduces
exactly as recorded (`prelude Bb/33`, metre gate alone, **24 bars, 419 notes, 0 errors, 0
warnings**), and blind, told only to say whether he can hear where the bar begins, he answered
something sharper:

> *"You can hear where the bar begins, but only because the chord changes there. **You cannot hear
> the beat at all.** Re-bar this in 6/8, 3/8 or 12/16 and nothing audible is lost."*

And he named the four missing things precisely, unprompted:

1. **the figure's own period is an eighth**, dividing the bar into six equal units -- *"six units
   cannot tell you whether you are in three or in six"*;
2. **there is no accompaniment cell** -- roughly twenty different left-hand rhythms in twenty-four
   bars; bars 1, 4 and 7 leave beat 2 unmarked entirely, bar 14 has two bass notes in the whole bar;
3. **the harmonic rhythm is one chord per bar for all twenty-four bars, without a single
   exception**, so there is no hypermetre either -- no two-bar or four-bar group is audible;
4. **the downbeat is not an arrival**: the treble's downbeat note is the note the bar ends on
   (bar 1 opens and closes on D, bar 4 on Bb).

**This CONFIRMS the scope conclusion this finding already reached** and did not have the ear
behind: (2) and (3) are the accompaniment and the harmonic rhythm, which this finding's own text
places *"outside `data/mined/motion_preludes`, `device_schedule_cells` and `brief_resolver_metre`,
which are this finding's whole scope."* The residual is confirmed out of scope by the ear, not
merely argued out of scope by a session.

**It also does not support route 3 as stated.** Route 3 is the degree-to-quaver mapping -- which
chord degree lands on which pulse. Bob did not name it. He named the absence of a cadence and of
an accompaniment as what teaches an ear where a downbeat is: *"cadence is what teaches an ear
where a downbeat is."* Route 3 may still be true, but this read is not evidence for it.

### What he named that this finding does NOT have, and it is his central fault

> *"What you actually hear on top is that repeated pedal pitch, and its succession across the
> piece -- F5, C5, D5, G5, F4, Eb4, C5, F5, Eb6, E5, G5, F#4, D5, E5, G5, D5, G5, C5 -- lurches by
> sevenths and octaves with no shape whatsoever. **The audible top line of this piece has no
> contour. That is the central fault and everything else is downstream of it.**"*

That is a per-bar pedal pitch chosen bar by bar and never composed as a line. It is not the cell
pool, not the metre gate and not the degree mapping. It belongs with the register/trajectory
family, and it should be read beside `figure_register_trajectory` before anyone opens route 3.

His inertness observation -- bars 17-22 carrying no new upper-voice material, six bars recycled
from 2, 4, 5, 14 and 15 -- is the stamp-not-develop family (#0496, #0415), as already recorded.

### One small thing worth carrying, measured not inferred

He flagged two durations as off-grid, and the count confirms it: of 419 notes the vocabulary is
`1/16 x339, 1/8 x44, 1/4 x17, 1/32 x7, 3/8 x4, 3/16 x4, 1/2 x2` -- **and exactly one `5/16` and
one `5/32`**. Two quintuple-unit values in an otherwise wholly binary piece. They are notatable as
ties, and the checker passes them, so this is an observation rather than a fault; but one-of-each
in 419 reads as an artefact, not a decision, and nobody has looked at where they come from.


## Resolution 2026-09-22 -- IMPLEMENTED. The ruled fix is on master, the owed ear check was taken, and the residual is out of scope BY THE EAR.

**1. The operator's rule -- *"a figure cell carries the metre it was written in, and a repeat must
fit the beats"* -- is built.** `composition_model/device_schedule_cell_metre.cell_fits_metre` is
the gate; it reads the row's SOURCE metre, which is why `SourcedCell` exists and why the pool no
longer discards it. It is threaded through every path that can put a cell in a bar, not just the
draw:

- `device_schedule_cells._draw_mined_cell` (`device_schedule_cells.py:247`) -- the draw;
- `device_schedule_metre_palette.mined_metres` (`:42`) -- the palette that decides which metres may
  be OFFERED at all, whose single consumer is `brief/brief_resolver_metre.py:68`;
- `device_schedule_currency.currency_first` (`:92`) and `device_schedule_shape.shape_first` (`:83`)
  -- the two ranking paths, gated too, so a cell cannot re-enter by being ranked in.

Landed as `f0714bf37` (verified an ancestor of master). Tested by
`tests/device_schedule_cell_metre_test.py` -- 10 checks, green, carrying a REJECT fixture per
clause including the same-metre half-bar-in-a-triple-bar case.

**2. No metre was emptied**, which is the thing that would have made this a regression rather than
a fix: `mined_metres` is unchanged, so the REFUSED route (same-metre-only, which would have retired
3/4 outright) was genuinely avoided rather than reached by accident.

**3. The ear check this finding owed was taken, and HE DOES NOT REPEAT THE 6+6 VERDICT.**
`workflow/completed/20260922-105436355712_the-bob-read-0507-owed-he-does-not-repeat-6-6-an.md`.
Blind on `prelude Bb/33` off the metre gate alone (24 bars, 419 notes, 0 errors, 0 warnings), asked
only whether he can hear where the bar begins: *"You can hear where the bar begins, but only
because the chord changes there. You cannot hear the beat at all."* The finding predicted he would
repeat 6+6 and counted that as the evidence for route 3. He did not, so **route 3's predicted
confirmation did not arrive.**

**4. Everything still audible is OUTSIDE this finding's scope, and now by the ear rather than by a
session's argument.** His four named absences: the figure's period is an eighth (six units cannot
tell three from six); there is no accompaniment cell (~20 different left-hand rhythms in 24 bars);
the harmonic rhythm is one chord per bar for all 24 bars, so there is no hypermetre either; and the
downbeat is not an arrival. Two of those are exactly what this finding already placed outside
`data/mined/motion_preludes`, `composition_model.device_schedule_cells` and
`brief.brief_resolver_metre` -- its whole `scope:` line. And **his central fault is not in this
finding at all**: *"The audible top line of this piece has no contour. That is the central fault
and everything else is downstream of it"* -- a per-bar pedal pitch chosen bar by bar and never
composed as a line, which belongs with the register/trajectory family beside
`figure_register_trajectory`, not with the cell pool.

### Carried to the session's outstanding list, NOT filed (CLAUDE.md: ask him first)

- **Route 3 (the degree-to-quaver screen) stays parked on the operator**, by this finding's own
  text and by `continue_code_drain.md`. The read it was waiting for did not support it. It changes
  what every figure genre can compose, so it still needs his word -- and it should be read beside
  the top-line contour fault above, not before it.
- **The top line's absent contour** has no open finding covering it. It reads beside
  `planner.figure_register_trajectory`, which is already named in #0415's `scope:` line.
- **One `5/16` and one `5/32` in 419 notes.** Notatable as ties, the checker passes them, so it is
  an observation and not a fault -- but one-of-each in an otherwise wholly binary piece reads as an
  artefact and nobody has traced where they come from. Small, non-blocking.

### The falsifier, stated so this closure can be overturned cheaply

Iterate `_load_vocab` over `data/grammars/device_schedule/*_cells.yaml` and, for every
`(source_metre, cell, metre)` triple the gate ADMITS, assert that `cell_span(cell)` is commensurate
with `theory.metre.beat_length(metre)` and that every tiling boundary `k * cell_span` is a pulse
onset. **One admitted row whose boundary falls at a half bar in a triple metre** proves the gate
insufficient WITHIN scope and reopens this as code. The weaker falsifier is a blind read of a
freshly drawn 3/4 device-schedule prelude that names the CELL's tiling -- not the accompaniment,
not the harmonic rhythm, not the top line -- as the producer of 6+6.
