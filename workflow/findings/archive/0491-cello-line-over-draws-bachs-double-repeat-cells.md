---
id: 491
slug: cello-line-over-draws-bachs-double-repeat-cells
severity: medium
disposition: implemented
scope: composition_model/solo_line
rules: []
blocked_by: []
---

# The solo line draws Bach's double-repeat cell as an ordinary option, not as the rarity it is

Two blind readers, one per piece, independently put "three or more identical adjacent semiquavers" in
their top three faults on the two error-clean cello preludes of S3g -- *"three separate bow strokes on
one unchanging pitch for no harmonic reason"*. Seed 1002 bars 17 and 22, seed 1013 bars 42 and 72. The
checker reports zero errors on both pieces, so nothing in the pipeline refuses it.

## The planned cells, and Bach's own rate

The cells are real family shapes, drawn legally. `data/grammars/cello_prelude/line_cells.yaml` holds 65
shapes over 598 mined cells, and three of them carry TWO consecutive repeat tokens -- three identical
adjacent pitches inside one beat:

| shape | cells Bach wrote |
|---|---|
| `0.1.2.3\|-1 +0 +0` | 1 |
| `0.1.2.3\|+1 +0 +0` | 1 |
| `0.1.2.3\|-2 +0 +0` | 1 |

**3 cells in 598, 0.5%.** Composed: 2 in 168 cells on seed 1002 (1.2%), 5 in 264 on seed 1001 (1.9%).
Before the S3g clock change seed 1002 drew none in 647 notes, so the change made it visible -- but it did
not create the mechanism, and the same three shapes were drawable throughout.

## Root

`shape_matrices` normalises every shape to its own total in the window's register
(`solo_line_cell_weights.shape_matrices`, and that normalisation is load-bearing for a different and
correct reason -- a short shape would otherwise outweigh a long one hundreds to one). The consequence
here is that a shape whose tokens have NO freedom keeps its whole mass wherever it fits, while a
leap shape loses most of its realisations to the band. A repeat token has exactly one size, so a
double-repeat shape is almost never pruned.

So when the chain asks a cell to move ONE diatonic step across four notes -- which the exclusive floor
and the seam weights make common -- the double-repeat shapes are the only things in the family that do
it exactly, and they win a share the family's own counts never gave them. `count` says Bach wrote the
shape once; the matrix says it is the only fit; the product is an ordinary option.

## Why this is its own session

- It needs Bach's ADJACENT-REPEAT rate mined properly, not inferred from the cell vocabulary: how often
  does a cello-prelude line sound the same pitch on two, three, four consecutive onsets, and where (a
  bariolage figure and a dead repeat are not the same thing).
- The repair is a STYLE LAW the checker can fail (cello_prelude.md S2.12, S5's stage, which is unbuilt),
  not a weight nudged in the draw -- and it is adjacent to `literal_repeat`, which measures a different
  grain (a whole cell looped across bars) and misses this entirely.
- It is cross-cutting: the same normalisation argument applies to any shape whose tokens have no
  freedom, so the fix should be stated once for the whole vocabulary.

## Repro

```
compose.cmd --genre cello_prelude --seed 1002 --out output\lab\x
```

Then, on the `.note`, count runs of three or more consecutive rows with the same `midi`: two, ending at
bar 17 beat 4.75 (F3 x3) and bar 22 beat 4.75 (G2 x3). Seed 1013 gives four-in-a-row at bar 72.
The planned cells are `0.1.2.3|-1 +0 +0` in both cases.

## Not to be re-proposed

Removing the repeat token from the vocabulary. It is Bach's -- several shapes carry a SINGLE `+0`, and
those are ordinary. The defect is the rate of the DOUBLE repeat, not the token.

## The mine, 2026-09-21: Bach's adjacent-repeat rate, and ours is fifteen times it [MEAS]

The measurement this finding asked for, taken through the cello mine's own reader
(`tools/mine_cello_prelude_figures.load_sections`, whose `Event.top` is the melodic note of each onset
group) against `corpus/canonical.db`, movements 368 / 375 / 382 -- the R1 family, read-only, nothing
re-derived. A **RUN** is a maximal stretch of consecutive onsets sounding one pitch; a run of length L
contributes L-1 repeat LINKS.

### Bach, BWV 1007 / 1008 / 1009

| | onsets | repeat links | runs of 2 | runs of 3 | runs of 4+ | onsets inside a run of 3+ |
|---|---|---|---|---|---|---|
| BWV 1007 | 654 | **17 / 653 = 0.0260** | 5 | 6 | 0 | 18 / 654 = 0.0275 |
| BWV 1008 | 634 | **1 / 633 = 0.0016** | 1 | 0 | 0 | 0 |
| BWV 1009 | 995 | **7 / 994 = 0.0070** | 7 | 0 | 0 | 0 |
| **family** | **2283** | **25 / 2280 = 0.0110** | **13** | **6** | **0** | **18 / 2283 = 0.0079** |

1007's 0.0260 is `cello_prelude.md` S21.8's published figure to the thousandth, and the family's 2283
onsets are exactly the 2283 notes `cells.yaml` `chord_tone_by_slot.whole_cells` counts: two independent
cross-checks that this reads the same surface the cell grammar was mined from. (S21.8 gives 1009 as
0.006 against 0.0070 here, one link apart -- it read the melodic top of each onset group as this does,
so the difference is a single pair at a boundary and is not worth chasing.)

**And the WHERE is categorical, which is what makes it a law rather than a rate.**

- **All six of the family's three-runs are BWV 1007's, all on MIDI 57 -- the open A string -- and all in
  bars 33-36**, its dominant-pedal passage (bar 33 twice, bar 35 three times, bar 36 once). **6 of 6 on
  an open string.**
- **The family never sounds a pitch four times running: 0 of 2283 onsets.**
- **A stopped pitch never sounds three times running: 0 of 2283 onsets.**
- A run of TWO is ordinary and rare -- 13 in 2283 -- and is the mirror image: **11 of 13 are on a stopped
  pitch**, and 9 of 13 straddle a beat boundary (2 a bar line, only 2 sit inside one beat). A repeated
  pitch across a seam is a different event from a repeated pitch inside a figure.

The wider six (1010/1011/1012, 3521 onsets) confirm that the long run IS the bariolage and nothing else:
128 links = 0.0364, and BWV 1012 alone carries eleven runs of five, **every one of them beginning on the
first onset of a beat** and every one on D3, A3, G2 or E4. (1011 is scordatura and 1012 the five-string
instrument, so "open string" read against standard tuning is indicative there, not exact. 1010: 4 links
in 843, no run longer than two.)

### Ours, on the surface that actually composes

Nine seeds, 1000-1008, on master `47213309`: 8 of 9 error-clean (seed 1000 carries 1 error), 6709 notes.

| | Bach's family | composed |
|---|---|---|
| repeat links per note | **0.0110** | **0.1657** (1112) |
| onsets inside a run of 3+ | **0.0079** (18 / 2283) | **0.0969** (650 / 6709) |
| longest run | **3** | **14** (seed 1007 bar 21, A3), then 12, 12, 10, 9, 8, 8 |
| three-runs on a STOPPED pitch | **0 of 6** | **106 of 136** |

**Fifteen times the link rate, twelve times the onsets inside a long run, and Bach's one discriminator
inverted.** Per seed the link rate runs 0.1375 to 0.2371; not one seed is within an order of magnitude of
the family.

### What this does to the finding's ROOT -- half of it is superseded

The root argued above is `shape_matrices`' normalisation in the CELL path, and that argument still
stands **for the cell path**. But the cell path no longer composes: S21 re-pointed the Form at
`solo_line_weave`, and `cello_prelude_rules_layer.md` §1 records `line_cells.yaml` and its four siblings
as dead code. So the 1.2% / 1.9% double-repeat-cell rate measured here is not what a listener hears
today. The live offender is the WEAVE, and S21.8 already named its own root: *"The forcing decides which
pitch states a member; the ORDER of the members is the figure, and nothing models it"* -- two adjacent
slots drawing the same chord member take the same forced seat, which is a repeated note.

**That makes this finding's own conclusion stronger, not weaker.** Two unrelated generators over-draw the
repeat for two unrelated reasons, which is exactly the argument for stating the constraint ONCE as a
style law the checker can fail rather than as a weight inside either draw. No weight was nudged.

### The law the mine supports, stated n/n

A spine and a short partner list, not a band:

- **SPINE: a pitch sounds three or more times running only on an OPEN STRING.** 6 of 6 in the family;
  0 of 2283 onsets carry a stopped three-run.
- **A run never exceeds three.** 0 of 2283 onsets in the family; the bariolage preludes reach five, and
  they begin on a beat (11 of 11 in 1012).
- **A run of two is ordinary, rare and a SEAM event**: 13 runs in 2283 onsets, 11 of 13 stopped, 11 of 13
  straddling a beat or a bar line.

### Why it stays open

S5's checker stage (`cello_prelude.md` S2.12) is still unbuilt -- `cello_prelude_rules_layer.md` §7 lists
**S5 "restore the pooled surface"** as not built and *"necessary and NOT sufficient"*, blocked behind
**#0513**. The repair is that stage plus a genre-wide texture change on the live weave, which is
ear-gated. The rate is now in hand, so the next session starts from data rather than from a count of
cells.

**Not to be re-proposed** (in addition to the item above): a weight on the repeat token in either
generator; a rule keyed on the run's LENGTH alone -- the family's discriminator is the open string, and a
length rule that admits A3 x3 also admits every stopped three-run Bach never writes.

### Bob, blind, on master's own output, confirms it from the ear and finds the SAME number

A fresh isolated read of `cello_prelude_C_1002.note` (seed 1002, 0 errors, 0 warnings) on master
`47213309`, given the rubric and the file and nothing else. **NOT FIT TO BE HEARD**, and the repeat is
his SECOND of three faults, unprompted:

> *"Across the whole piece **one note in six is an immediate repeat of the one before it** (105 of 658).
> On a solo cello that is not figuration, it is the same note re-bowed -- dead air with a bow-stroke on
> it."*

His 105 of 658 is this session's census figure for that seed to the note (0.1596). He names where it
hurts -- *"bar 13 is nine F3s inside a three-semitone band"*, bars 29-31 stalling *"exactly where a
prelude should be winding up for its last ascent"* -- and his THIRD fault independently reproduces the
mine's "where" clause from the other side:

> *"Pedal-point bariolage works because the low note is metrically fixed -- every second or every fourth
> semiquaver, without exception. That fixity is the whole trick: it is what licenses the ear to split one
> line into two. Irregular placement doesn't weaken the effect, it abolishes it."*

Which is exactly what the corpus says: BWV 1012's eleven runs of five all begin on the first onset of a
beat, 11 of 11. **So the law is not "fewer repeats" -- it is that a repeat run is a METRICALLY PLACED
open-string figure or it is nothing.** His first fault is #0513's (no figure), and nothing in this
session changed a note, so this is a baseline read rather than a verification: it raises the finding's
priority and settles its shape, it does not release anything.

## Corroborated by the ear, and it is now the genre's top fault (2026-09-21)

#0513 landed -- the cello prelude draws one principal figure and holds it over stretches -- and blind
Bob, on an error-clean seed 1006, released that fault (*"Is there a FIGURE? **Yes** -- and it is the
best thing here"*) and refused the piece on THIS one instead, unprompted and without the numbers:

> **The line stops moving while the note-stream doesn't -- bars 12, 31 and 33** (with 19 and 32 close
> behind). [...] Bar 12: E3, twelve times out of sixteen. [...] Bar 33: three pitches for the whole
> bar, G2/A2/B2, mostly just wobbling A-B-A-B. [...] In a piece with no rhythmic variation
> whatsoever, pitch is the only thing carrying it, so a bar of three pitches is a bar of silence that
> keeps making noise. Seventeen percent of this piece is in that condition, and the worst of it --
> bars 31 through 33 -- falls in the run-up to the climax.

His seventeen percent is this finding's 0.166 links per note, heard rather than counted, against
Bach's 0.0110. It sits in the FREE windows: the HELD windows cannot state a repeat at all, because
#0513's figure is drawn with the repeat move excluded at its source on this finding's evidence
(`solo_line_weave_figure.draw_figure`). So the constraint now exists in one place and is enforced for
a fifth of the surface; what is left is the other four fifths -- `solo_line_weave._slots`, where two
adjacent slots of one window land on the same seat because the bass's slots, the top's slots and the
filler's members are each drawn without reference to the slot before.

Naive fixes are ruled out by the S4e gate, not by taste: forbidding a strand two adjacent slots moves
the per-slot shares that `tests/solo_line_weave_test.py` holds to BWV 1007's own. This still needs
the design session the finding was filed for.

## The build, gated 2026-09-21: the law WORKS and the S4e gate refuses the construction [MEAS]

The salvaged WIP of `9ac6f45f` (rebased onto master `c4b86fd5`) was run through the gates for the
first time. **The law is right and the census proves it; the GENERATOR half is the naive fix this
finding's own last paragraph ruled out, and the S4e gate caught it exactly there.**

### What passes

| gate | result |
|---|---|
| `lawcheck_run.py`, 14 explicit `.py` paths | **exit 0** |
| `workflow/tools/validate.py` | **exit 0**, 489 findings valid |
| M008, measured directly with lawcheck's own tokenizer | `piece_checker_repeat_runs.py` **48** statements (cap 80); `solo_line_weave_deal.py` **51**; every function under 30 |
| `tests/piece_checker_repeat_runs_test.py` + `voice_capability_test.py` | **20 passed** |
| falsifiability (E007) | neutering `check_repeat_runs` fails exactly the 4 MUST-REJECT fixtures, the 8 MUST-NOT-REJECT stay green |

### The census: fifteen times Bach's rate becomes 1.76 times it

Three composed pieces, read with `tools/probe_repeat_runs.py` (2366 notes):

| | master (9 seeds, this finding above) | this branch (3 seeds) | Bach's family |
|---|---|---|---|
| repeat links per note | **0.1657** | **0.0194** | 0.0110 |
| onsets inside a run of 3+ | 0.0969 (650/6709) | **0.0000 (0/2366)** | 0.0079 (18/2283) |
| longest run | **14** | **2** | 3 |
| three-runs on a STOPPED pitch | 106 of 136 | **0** | 0 of 6 |

Bob's refusal was *"one note in six is an immediate repeat"* (0.1657) and *"seventeen percent of this
piece is in that condition"*. It is now roughly one note in fifty. The checker is live in the
pipeline and falsifiable on real output, not only in fixtures: seed 1013 composes 0 errors and **1
`unseated_repeat` warning** at bar 35 beat 1.25, which is the WARNING tier doing exactly its job.
Seeds 1002 and 1006 are **0 errors, 0 warnings**.

### What the gate refuses, and it is this finding's own prediction

`tests/solo_line_weave_test.py` on the branch is **3 failed, 9 passed**. The four new repeat-law
parametrisations all PASS. The baseline was taken in the same worktree by checking out master's
`solo_line_weave.py` and `solo_line_top.py` over the branch's and deleting `solo_line_weave_deal.py`,
then restoring — so the two runs differ only by this change:

| check | master | this branch |
|---|---|---|
| `strands_sit_on_the_slots[1009-F]` | FAIL | FAIL (**not mine**) |
| `states_the_chord_as_often[1009-F]` | FAIL, 0.784 vs floor 0.848 | FAIL, **0.791** vs 0.848 (**not mine**, and it moved 0.007 TOWARDS its band) |
| `states_the_chord_as_often[1007-C]` | **PASS** | **FAIL, 0.776 vs floor 0.780 — MINE** |
| | `2 failed, 6 passed` | `3 failed, 9 passed` |

```
1007 slot 1: a chord tone 0.776 of the time, outside the model's [0.780, 0.931]
read off 79 of its own notes -- short by 0.0039
```

The cell path is untouched: `tests/solo_line_line_test.py` is **11 failed, 54 passed**, the same
eleven names master carries (#0492), although this branch changes `draw_top`.

This finding already said it would: *"Naive fixes are ruled out by the S4e gate, not by taste:
forbidding a strand two adjacent slots moves the per-slot shares that `tests/solo_line_weave_test.py`
holds to BWV 1007's own."*

**ROOT CAUSE, and it is not the band.** `solo_line_weave_deal._filler` strikes the seat the previous
slot took out of the live set *before* drawing the chord function. A member whose only interior seat
IS that seat is therefore dropped from `live` entirely, so the draw falls through to a member that
still has a seat — and the members that survive are disproportionately the non-chord tones. The
no-adjacency law is being paid for out of the chord-tone marginal, which is precisely the quantity
S4e pins to Bach's own. The same mechanism is why `_end`'s boxed-in branch exists at all.

**The candidate repair, NOT built and not to be built without the design session.** Draw the MEMBER
on its own measured share first, unconditioned, and only then choose a SEAT for it that is clear of
`before`; fall through to another member only when that member has no other seat in the window. That
keeps the marginal the gate measures while still refusing the repeated pitch. It is a different
construction, not a tuned constant, and it needs its own measurement — a window is often too narrow
to hold a second seat for the same member, so how often the fall-through still fires is an open
number. **Not to be re-proposed: widening the S4e band.** The band is Bach's own 79 notes and
#0492 already recorded that widening it is the knob the method forbids.

**Disposition: stays OPEN.** The checker half is finished, gated and correct. The generator half
delivers the music and fails the architectural gate, and which of the two gives way is the design
session this finding was filed for.

## The repair: the legality binds the SEAT, never the member draw (2026-09-21) [MEAS]

Built on `s/f0491-repeat` rebased onto master `ed4a6c5d`. The `[1007-C]` regression recorded above
was confirmed independently on master (BWV 1007 GREEN there, 2 failed / 6 passed, both `[1009-F]`),
so it was this branch's alone.

**The defect was a legality silently deducting from a measured quantity.** `solo_line_weave_deal._filler`
struck the previous slot's seat out of `offers` *before* drawing the chord function, so every member
whose only interior seat was that one vanished from `live` and its mined count was shared out among
the survivors. The repeat rule was being paid for out of the chord-tone marginal — the one quantity
S4e pins to Bach's own. That is a fix at source, not a tolerance: the rule belongs to the SEAT.

`offers` is now every interior seat stating a member, exactly as before this law existed; the member
is drawn at the mine's own count; the seat is then taken clear of `before`; and only a member with no
seat the law leaves falls through to `_boxed`, which redraws over the members that still have one.

### The fall-through fires only where the window is narrow, which is what the design predicted

The owed measurement. Three composed pieces, 1135 filler draws, counted by instrumenting `_filler`
and `_boxed` through `compose.py` and reverting:

| interior seats | filler draws | fell through | rate |
|---|---|---|---|
| 0–2 (**narrow**) | 172 | 46 | **0.2674** |
| 3–6 | 533 | 53 | 0.0994 |
| 7–9 | 231 | 8 | 0.0346 |
| **10 and wider** | **199** | **0** | **0.0000** |
| **all** | **1135** | **107** | **0.0943** |

So the conditioning that remains is confined to windows with one or two interior seats, where a
member genuinely has nowhere else to sit; from ten interior seats up it never fires at all, over 199
draws. The standing deduction is gone and what is left is the window's geometry.

### The music is unmoved by the repair

| | master | law, before the repair | law, after the repair | Bach |
|---|---|---|---|---|
| repeat links per note | 0.1657 | 0.0194 | **0.0203** | 0.0110 |
| onsets inside a run of 3+ | 0.0969 | 0 | **0** | 0.0079 |
| longest run | 14 | 2 | **2** | 3 |

All three seeds compose **0 errors and 0 warnings** (seed 1013's lone `unseated_repeat` is gone).

### THE REPAIR DOES NOT RECOVER THE GATE, AND IT MOVES THE NUMBER THE WRONG WAY [MEAS]

Stopped here rather than chased. `tests/solo_line_weave_test.py` is still **3 failed, 9 passed**:

| check | master | before the repair | after the repair | band |
|---|---|---|---|---|
| `states_the_chord[1007-C]` slot 1 | **PASS** | 0.776 | **0.769** | floor 0.780 |
| `states_the_chord[1009-F]` slot 0 | 0.784 FAIL | 0.791 FAIL | **0.786** FAIL | floor 0.848 |
| `strands_sit[1009-F]` | FAIL | FAIL | FAIL | — |

**So the deduction was real but it was NOT the cause, and this measurement refutes the root cause
written above.** Restoring the unconditioned member draw moved `[1009-F]` back to master's own value
(0.791 -> 0.786 against master's 0.784), which is exactly what restoring master's marginal should do
and is the check that the repair does what it claims. It moved `[1007-C]` FURTHER from the band
(0.776 -> 0.769, now short by 0.0110 rather than 0.0039). The conditioning was therefore *flattering*
slot 1 by accident — the member it deleted at a taken seat was disproportionately a NON-chord tone
there, so removing the deduction removed an accidental credit as well.

**What that leaves as the live suspect, NOT investigated and not to be guessed at.** Two other things
in this branch move slot 1's chord-tone share and neither is `_filler`: `_strand_slots`' own
no-adjacency rule, which relocates where the bass and the top sound and so changes which slots are
fillers at all, and `solo_line_top._floor`, which raises the roof and rebuilds the seat ladder every
member is drawn onto. Slot 1 is the slot immediately after the pinned bass, so it is precisely the
slot a bass-adjacency rule displaces. That is the next measurement, and it is a design session's.

**The repair is KEPT even though its number is worse**, because a legality silently deducting from a
measured marginal is wrong on principle whatever the arithmetic happens to be, and reverting to a
construction known to be wrong because its number sat nearer the band is tuning to the gate — the
thing the method forbids. Reverting it is one revert of this commit if the operator disagrees.

**Still not to be re-proposed:** widening the S4e band, and now also "fix `_filler`" — it is fixed,
and the gate did not move with it.

## 2026-09-22 THE EAR RELEASES IT, AND IT COSTS ONE ARCHITECTURAL GATE — both measured

### The target, measured on the piece Bob read

`cello_prelude C/1006`, 42 bars, 659 notes, composed on master and on this branch, diffed:

| | master | this branch | Bach (BWV 1007/1008/1009) |
|---|---|---|---|
| **immediate repeat links** | **95** | **12** | 25 in 2283 onsets |
| per note | 0.144 | **0.018** | 0.011 |
| onsets in runs of 3+ | 650 / 6709 | **0 / 2366** | 18 / 2283 |
| longest run | 14 | **2** | 3 |

Bob's original sentence on this defect was *"one note in six is an immediate repeat."* 95 of 659 is
exactly one in seven. It is now one in fifty-five.

### The blind read: a fault-scoped PASS, and he validates the law's own distinction

His verdict was REFUSE and his named fault is **bars 32-33** -- *"twenty-four consecutive
semiquavers drawn from four pitches spanning five semitones"*, class (d) inertness inseparable
from (c). **That passage is byte-identical on master**: 32 notes, 5 distinct pitches, a 7-semitone
span, on both trees. So are bars 12, 31 and 25-26, the other passages he names. Under the
2026-09-21 fault-scoping rule that is a PASS for this finding.

**What matters more is that he independently drew the law's own line.** Unasked, he split the
repeated notes into two kinds:

> *"**Not faults -- deliberate and idiomatic.** Bars 25 and 26 (C4 struck six times per bar over a
> moving lower line), bar 17, bar 38, bar 39... These are genuine **bariolage / upper-pedal
> writing**: the recurring pitch is a fixed upper voice and the alternating notes underneath are
> largely open strings, which is exactly how a cellist gets two voices out of one bow. In bars
> 25-26, 38 and 40 this is **the best writing in the piece**."*

That is the SPINE of the law arrived at from the other side: a run on an open string is a figure,
a stopped re-bow is a dead repeat, and nothing but the string tells them apart. He then read the
residue correctly too -- the surviving 12 are *"a construction signature, not a gesture... the
material is assembled in eight-semiquaver cells and where two cells abut, the last pitch of one
equals the first of the next"*, all at a barline or the exact half-bar, none anywhere else.

### The cost, stated plainly: this branch turns a GREEN gate RED

`tests/solo_line_weave_test.py`: master **2 failed / 6 passed**; this branch **3 failed / 9
passed** (it adds four reject fixtures of its own). The new red is
`check_a_slot_states_the_chord_as_often_as_the_model_does[1007-C]` -- band floor **0.780**, branch
**0.769**.

**The red is caused by the LAW, not by the repair built for it.** Measured in sequence: master
GREEN, law alone 0.776 FAIL, law + repair 0.769 FAIL. So there is no version of this fix that keeps
`[1007-C]` green -- forbidding a slot the seat the slot before it sounded necessarily spends part
of the chord-tone marginal, because the chord tone you may not repeat is sometimes the only one the
window offers. The repair is kept on its own terms and its own evidence: it returned `[1009-F]` to
master's share to three decimals (0.791 -> 0.786 against master's 0.784), which proves the deduction
it removed was real; that it did not help `[1007-C]` says the deduction was not that gate's cause.

**No band was widened and no test was edited.** The alternative -- reverting to a construction
already proven wrong because its number sat nearer the band -- is tuning to the gate.

### What this leaves, and it is an operator question, not a session's

Two contracts both derived from Bach now disagree: **this finding's repeat-run law** (0 of 2283
stopped three-runs) and **S4e's chord-statement share**. A law measured on Bach cannot be satisfied
alongside a band measured on Bach without one of them being mis-specified -- most likely S4e's
reference population, which was measured WITHOUT the no-adjacency constraint the generator now
obeys. **Re-deriving that band is not a session's call**, because re-deriving a band to make a test
pass is indistinguishable from widening it unless the operator rules the population wrong.
#0491 therefore stays OPEN on `[1007-C]`.


## 2026-09-22 PARKED on the operator -- `assignee: operator`, and the question is which of two Bach measurements is wrong

The law is BUILT, landed, and released by the ear: repeat links on `cello_prelude C/1006` went
**95 -> 12** of 659 notes (0.144 -> 0.018 against Bach's 0.011), runs of three or more **650/6709 ->
0/2366**, and blind Bob -- who called this defect *"one note in six is an immediate repeat"* --
separately identified the open-string bariolage the law exempts as *"the best writing in the
piece."*

**What remains is not session work.** It is `check_a_slot_states_the_chord_as_often_as_the_model_does[1007-C]`,
which this law turned red: band floor **0.780**, actual **0.769**.

### Why no session can take it

Measured in sequence, so the attribution is not in doubt: master **GREEN**, the law alone
**0.776**, the law plus its repair **0.769**. **There is no version of this fix that keeps the gate
green.** Forbidding a slot the seat the slot before it sounded necessarily spends part of the
chord-tone marginal S4e pins, because the chord tone you may not repeat is sometimes the only one
the window offers.

So **two contracts both measured on Bach now disagree**, and at least one is mis-specified:

- **this finding's repeat-run law** -- a stopped pitch sounds three times running **0 of 2283**
  onsets in the spec family, categorical;
- **S4e's chord-statement share** -- a band whose reference population was measured **WITHOUT the
  no-adjacency constraint the generator now obeys.**

The likelier mis-specification is S4e's population. **But re-deriving a band so that a test passes
is indistinguishable from widening it** unless the operator rules the population wrong, and
*"widening the band to pass is the knob the method forbids"* is that document's own line. A session
cannot tell those two apart from the inside; he can.

### What he is choosing between

1. **Re-derive S4e's reference under the no-adjacency constraint.** Honest if the constraint is
   real music; indistinguishable from tuning if it is not.
2. **Rule the repeat-run law too strong** and narrow it -- but it is categorical over the spec
   family, so narrowing it means admitting stopped three-runs Bach never writes.
3. **Accept the red** as a standing, declared cost, as it is today.

Nothing further is owed from a code session. The law is in, the cost is declared in
`workflow/todo.md`'s red register, and **no band was widened and no test was edited.**

## OPERATOR RULING 2026-09-22 -- S4e's REFERENCE POPULATION IS THE MIS-SPECIFIED ONE

**Re-derive S4e's chord-statement band with the no-adjacency constraint the generator now obeys.**
The repeat-run law stands as built.

He was shown that a session cannot tell "re-deriving the right population" from "widening a band to
pass" from the inside, and ruled the population wrong. The evidence he ruled on: Bach writes a
stopped three-run **0 of 2283** onsets in the spec family -- categorical, not a rate -- so the
no-adjacency constraint is real music and not a tuning choice. A band measured over a population
that ignores a constraint the generator obeys is measuring a different generator.

**So this is a re-measurement, not a widening**, and that distinction is his to make and is now
made. The floor may move up as easily as down; whatever it comes out at is the number.

**What it must not become.** The new band is derived from the corpus under the constraint, ONCE,
and whatever it yields is kept. It is not tuned until `[1007-C]` passes -- if the re-derived band
still refuses the piece, that is a finding, not a licence to adjust. **No test is edited.**

**The law is not touched.** It is built, landed and ear-released: repeat links on `cello_prelude
C/1006` went 95 -> 12 of 659 notes (0.144 -> 0.018 against Bach's 0.011), runs of three or more
650/6709 -> 0/2366, and blind Bob separately named the bariolage the law exempts as *"the best
writing in the piece."*

**READY FOR CODE.** `[1007-C]` comes off `todo.md`'s red register when the re-derived band lands.


## 2026-09-22 THE BAND IS RE-DERIVED, ONCE, AND KEPT -- and `[1007-C]` still refuses the piece [MEAS]

Built in `serenda-wt\f0491band` (`s/f0491band`), uncommitted. The ruling is implemented as written: the
population is corrected, the number is whatever the corpus yielded, no band was tuned and **no test was
edited**. It does not close this finding.

### The instrument

`tools/mine_cello_prelude_strands.py` gained `stat_slots_no_adjacency`, a COMPANION emitted as
`harmony_stated.figure_slots_no_adjacency` beside `harmony_stated.figure_slots`, which is left exactly as
it was -- `mine_cello_prelude_surface.constant_weave_head` promotes S22.5's pooled family scalars off it
and the ruling does not reach them. The companion runs the same per-slot histogram over only those figure
windows in which no ONSET GROUP sounds a pitch the group before it sounded: the deal's own law, read on
Bach, at the grain the deal owns it (inside the window; the boundary is left alone on both sides).

Both models promote `weave.rows` from the new key. **The WHOLE row moves, including `bass_share` and
`top_share`, and that was a judgement, stated here so it can be reversed.** The ruling names a
POPULATION, not a column; `weave.rows` is one table over one population; `_strand_slots` obeys the same
law; and no half-measure is structurally available, because `notes` sets the Wilson width of the STRAND
gate as well as the chord-statement gate and the model contract allows one `row_source` per row list.
Promoting half the row would have made it a two-population chimera whose `notes` misstates the precision
of the columns it widens.

### What the constraint actually removes -- it is eight windows, not a fresh reading of Bach

| part | figure windows | dropped | notes dropped | root | third | fifth | seventh | nct |
|---|---|---|---|---|---|---|---|---|
| BWV 1007 | 84 | **8** | 64 | 11 | 14 | 14 | 8 | 17 |
| BWV 1008 | 187 | **0** | 0 | 0 | 0 | 0 | 0 | 0 |
| BWV 1009 | 254 | **2** | 8 | 4 | 0 | 0 | 2 | 2 |
| BWV 1010 | 181 | 5 | 36 | 7 | 6 | 7 | 2 | 14 |
| BWV 1011 intro | 52 | 18 | 109 | 31 | 19 | 15 | 11 | 29+4 no_chord |
| BWV 1012 | 208 | 44 | 284 | 151 | 45 | 33 | 12 | 43 |

The law is nearly FREE in 1008 and 1009 and expensive in the 1011 introduction and 1012 -- the two parts
whose figures restate a pitch inside the window, and neither is a model. Everything `[1007-C]` turns on is
the eight windows of BWV 1007, which is about eight notes per slot, and it should be read as that rather
than dressed up as a new measurement of Bach.

### The band, and the outcome

BWV 1007 slot 1, the only slot that ever failed: **69/79 = 0.8734, floor 0.7802 -> 63/71 = 0.8873, floor
0.7908.** The eight dropped notes at that slot were SIX chord tones and two non-chord tones, below the
slot's own 0.873 chord-tone rate, so removing them RAISED the share and the floor with it. That is the
worst of the three arithmetics a prior read enumerated, and it is what the corpus said.

The generator reads the new table, so it moves too: **0.769 -> 0.783.** Floor 0.791.
**`check_a_slot_states_the_chord_as_often_as_the_model_does[1007-C]` FAILS by 0.007**, where it failed by
0.011. Gate run: `4 failed, 8 passed in 149.13s` against master's `3 failed, 9 passed in 149.80s`.

`[1009-F]` is untouched by the filter, as expected from 2 windows in 254: 0.786 -> 0.787 against a floor
of 0.848 -> 0.847. It pre-dates this law and is nobody's regression.

### The surprise, and it is the reason this stops here

`check_the_strands_sit_on_the_slots_the_model_gives_them[1007-C]` was GREEN and is now RED -- slot 0, the
bass sounds it **0.445** of windows against the re-derived model's 0.579 and a floor of 0.465. The
prediction written before the run was that it would track the row and stay green. It did not, and the
method's answer to a surprise is a diagnosis, not another attempt.

**The cause is not the new number; it is that the gate and the draw disagree about what `bass_share`
means.** *(REFUTED 2026-09-23 -- `_strand_slots` never weight-draws slot 0; the cause was the clock's
marginal pin rate. See the 2026-09-23 section below.)* `_strand_slots` draws ONE slot weighted by the eight `bass_share` values. They sum to 1.368 --
the bass sounds 1.368 slots per window, which is the same fact as `strikes_per_window` -- so slot 0 can
only be realised at 0.579 / 1.368 = **0.423** of single-strike windows (66 of 84 windows are
single-strike) however the marginal is measured. The gate compares that normalised draw against the
UNNORMALISED marginal. Under master's row the same arithmetic gives 0.524 / 1.381 = 0.379 against a floor
of 0.416: **the gap was always there and the band was merely wide enough to hide it.** The re-derivation
raised the marginal by 0.055 and the draw by only 0.044, and the gap surfaced.

So this is an OLDER mis-specification exposed, not one created. It is not closed by moving a share, and it
is not this finding's chord-statement band.

### What is still owed here

1. `[1007-C]`'s chord-statement band. The ruling's guard-rail is explicit: a re-derived band that still
   refuses the piece is a finding, not a licence to adjust. It is this one, and it stays OPEN.
2. The strand gate's normalisation, above. Whether that is this finding's or its own is the operator's
   call and has not been taken.
3. NOT re-derived, and named so it is not assumed: `strikes_bass` / `strikes_top` and `forced_share` /
   `two_seats_lower_share` are still measured over every figure window. The same argument reaches them;
   the ruling does not.


## 2026-09-23 BOTH `[1007-C]` REDS ARE GREEN, IN THE GENERATOR -- one event, one population [MEAS]

Built on `s/f0491-chord` off master `a83280f0c`. No band, no test and no floor was touched. The
operator's 2026-09-22 ruling put S4e's per-slot table on the no-adjacency windows; the orchestrating
session ruled (2026-09-23) that it reaches every model scalar measuring the same windows, and that the
clock's quantity is the CONDITIONAL the clock applies. Both were built through the mines and promoted,
never hand-edited: `tools/mine_cello_prelude_strands.py` gains `stat_carrying` and a
`figure_level_no_adjacency` block (the per-window strand statistics over the ruled population);
`tools/mine_cello_prelude_voices.py` gains `filler_seats_no_adjacency`; both models re-point
`clock.opens_window`, `weave.strikes_bass`/`strikes_top`/`forced_share`/`two_seats_lower_share` and
`top.window_gap` at them, and `tests/analysis/cello_prelude_model_test.py` passes (15).

### The strand red: the mechanism written above is REFUTED, and the real one is the clock

*"`_strand_slots` draws ONE slot weighted by the eight `bass_share` values ... 0.579/1.368 = 0.423"*
is wrong. `_strand_slots` never weight-draws slot 0 (`solo_line_weave_deal.py`: forced where the
clock pinned the window, excluded from the live set otherwise). Decomposed over the test's 40 draws,
the realised 0.445 is pinned windows 0.408 (slot 0 lowest in every one) + carrying-unpinned 0.374
(in none) + clear 0.218 (in 0.165). The clock pins only CARRYING windows, and it pinned them at
`opens_window` = 0.524 -- a share over ALL 84 windows, clear ones included. The quantity it needs is
the conditional, measured three ways on Bach's no-adjacency windows and agreeing to the count:

| anchor definition | BWV 1007 carry | P(open \| carry) | BWV 1009 carry | P(open \| carry) |
|---|---|---|---|---|
| the census's bar anchor (statistic 8) | 62/76 | **39/62 = 0.629** | 157/252 | **87/157 = 0.554** |
| the chord window's lowest pitch (promoted) | 62/76 | 39/62 | 157/252 | 87/157 |
| the bar's lowest pitch | 62/76 | 39/62 | 155/252 | 87/155 |

Over every window it is 0.582 / 0.557; the marginal the model carried was 0.524 / 0.437.

### The chord red: measured by seat count, and it was the population again

Bach's slot-1 chord share by window seat count against ours (1007, the test's draws):

| seats | Bach windows (no-adj) | Bach slot 1 | ours windows | ours slot 1 |
|---|---|---|---|---|
| <=4 | 0.066 | 5/5 | 0.111 | 0.519 |
| 5-7 | 0.342 | 22/26 = 0.846 | 0.280 | 0.726 |
| 8-9 | 0.145 | 8/11 = 0.727 | 0.157 | 0.866 |
| >=10 | 0.447 | 28/29 = 0.966 | 0.452 | 0.855 |

Our narrow share (0.111) is Bach's ALL-window share (0.119), not his no-adjacency one (0.066): the
roof's `window_gap` was still read over every window. Every BWV 1007 window whose extremes sit closer
than a fourth restates a pitch inside itself -- **4 of 4** (gaps of 3 and 4 semitones: 4 in 84, 0 in
76) -- a figure the repeat law cannot write, so the generator filled those windows with a filler forced
onto the one interior seat, a non-chord step. Instrumenting `_filler` at slot 1 also showed the law's
boxing (a slot whose member's only seat is the one the slot before took) at 0.10 of fillers with a
chord share of 0.57, and a slot after the pinned BASS is never boxed. So the conditional clock alone
lifts slot 1 (more slot-1 fillers follow the bass), 0.783 -> 0.791, and the no-adjacency gap and strike
histograms the rest.

### The gates, before -> after

| | base `a83280f0c` | this branch |
|---|---|---|
| `strands_sit[1007-C]` slot 0 | 0.445 RED (floor 0.465) | **0.518 green** |
| `states_the_chord[1007-C]` slot 1 | 0.783 RED (floor 0.791) | **0.804 green** |
| `tests/solo_line_weave_test.py` | 4 failed, 8 passed | **2 failed, 10 passed** |
| `tests/solo_line_line_test.py` + `solo_line_weave_figure_test.py` + model test | 11 failed, 82 passed | 11 failed, 82 passed (same eleven) |

The two remaining reds are `[1009-F]`'s and pre-date this finding. The conditional clock moves that
model's strand slot 0 to 0.452 and top slot 0 to 0.220 against [0.335, 0.451] and [0.221, 0.326], a
hair outside, inside a check already red at slot 2 (0.188 against 0.168). It is recorded in
`cello_prelude_rules_layer.md` S5 with its cause.

### E011 and the ear

Three seeds composed before and after in C: 1006 and 1002 (the 1007 model), 1013 (1009). All six
error-clean and the three after-pieces warning-clean too (1013 carried one warning before). Notes moved: 0.731, 0.784, 0.463 -- the
screen says nothing and Bob decides. Figure coverage unchanged on the two pieces he read (12 of 82
windows; 54 of 261). Repeat links: 11 -> 17, 9 -> 5, 29 -> 31.

Blind Bob, four isolated reads -- each given the rubric and one file under a neutral name, nothing
else: the two after-pieces, then the same seeds composed at the base, so that what he names can be
scoped to this change or not. **All four refuse, and on the same three faults before and after.**

| seed | base (read blind) | this branch (read blind) |
|---|---|---|
| C/1006 (1007 model) | *"no figure is held"*; *"stalls with no bass, in bars 12, 20-22 and 31-33"*; *"no arch in the top line"*, C4 ceiling, climax *"by a two-octave jump"* | *"no held figure"*; *"the C4 ceiling and a middle that circles, bars 10-30"*, wobbles at 21-22 and 31; *"scattered register and a peak reached by a jump"* |
| C/1013 (1009 model) | *"no figure is held"*; *"the line goes nowhere"*, peak at 48 a lurch; the bass strand *"sometimes a semiquaver late ... sometimes missing for whole bars ... the ear cannot follow it as a line"* | *"no figure is ever held"*; wriggles at 72-74 and 77; *"no rise to a peak, and the peak is a scatter"*, bars 48-49; and *"the lowest notes do make a bass line that goes somewhere ... the only layer with direction"* |

**Fault-scoped (the 2026-09-21 rule), that is a PASS for this change.** No fault class is new; the
two he names are the figure's hold and the register's arch and ceiling, both recorded as the genre's
binding constraints (`cello_prelude_rules_layer.md` S11 and S11.6), and neither is #0491's. Where the
change reaches something he can hear, he moved the right way: seed 1006's bass-less stalls go from
bars 12, 20-22, 31-33 to 21-22 and 31 (bars 12, 32 and 33 no longer span a fifth or less), and
seed 1013's bass goes from a strand *"the ear cannot follow"* to *"the only layer with direction"*. The
operator may overrule the scoping; the four reads are quoted here so he can.

## Resolution

**Implemented, 2026-09-23.** The repeat-run law (`checker/piece_checker_repeat_runs.py`, the deal's
seat-not-member repair) landed and was ear-released on 2026-09-21/22; the operator's 2026-09-22 ruling
put S4e's per-slot table on the no-adjacency windows (`df2703ed4`); and this commit made the model read
every per-window scalar over that same population -- the clock's pin as the conditional it is
(0.629 / 0.554), the two strike histograms, the filler's seat split and the roof's window gap -- which
turned both `[1007-C]` reds green in the generator with no band and no test touched
(`tests/solo_line_weave_test.py` 4 failed -> 2, both `[1009-F]` and older than this finding). Bob's
refusals are fault-scoped to the figure and the register, which are not this finding's.

**Residue, none of it filed:** `cello_prelude_rules_layer.md` S5, *"What #0491 leaves"* -- `[1009-F]`'s
per-note slot-0 row against a per-window gate; the roof's member drift (non-chord 0.42 against the
model's 0.195), which is four fifths of the remaining chord-statement gap and a roof-chain design item;
the filler reading whole-slot function counts; the S22 family `opens_window` still being the marginal;
one opening rate for pedal and free windows.
