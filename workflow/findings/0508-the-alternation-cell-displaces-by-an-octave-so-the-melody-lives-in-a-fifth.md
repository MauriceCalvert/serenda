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

## Progress 2026-09-22 (drain triage) -- the ruled rhythm axis is blocked by ONE expression, and the corpus instrument it needs does not exist

**What this finding is about now.** Not "the octave cell is wrong" and not "the companion is too
similar" -- the ruling refused dropping the cell and closed the contour axis. It is now exactly two
things: (a) the 2026-09-21 ruling's FIRST sentence, *the long note takes the consonance*, which is
built NOWHERE at master, and (b) the 2026-09-22 ruled RHYTHM axis, which cannot be reached because
one expression in `companion_admits` rejects the only rhythm-enriching derivation categorically, by
construction, and because the corpus measurement that licenses replacing it has no instrument.
Every claim below was read out of this tree; nothing is carried over on report.

**The head still stands, verified.** The cell Bob named is live in the pool:
`data/grammars/device_schedule/motion_preludes_cells.yaml:136-139` -- source BWV 922/1, `intervals:
[-7, 7, -7]`, `durations: [1/16, 3/16, 1/16, 3/16]`. The short-long alternation IS the snap, so
claim 2 (which member of the pair carries the length) is a property of this row and not an
interpretation of it. Half one is unbuilt at master: `grep -rn heard_against_the_chord src/ tools/
tests/` returns nothing.

**Built, and where.**

* Half two is on master, `86d188265` *"feat(#0508): the companion is a SECOND figure at last"*
  (`git merge-base --is-ancestor 86d18826 master` passes), with `0101b10b1` recording its
  refutation. Concretely: `companion_admits` at `src/composition_model/device_schedule_seat.py:100`
  (the rule itself is the three lines at `:155-157`); `_figure_slots` at `:160`, calling
  `phase_figure_slots` (`src/planner/figure_slot_schedule.py:69`) so parity runs across the PIECE;
  `draw_derived_companion`'s `prefer` hook (`src/planner/cell_derivations.py:52-79`) wired to
  `is_bland` (`src/composition_model/device_schedule_cells.py:114`) at `device_schedule_seat.py:281`.
* Half one is held, ONE commit, `a2a4179b90db7a5a8d7d0759f06cc8c2fcda88c6` on branch
  `s/f0507-metre` (`git log --oneline master..a2a4179b9` is exactly that one line). **That sha is
  the only durable record** -- `git branch -D` takes the branch reflog with it. Its own subject says
  DO NOT MERGE, and the 2026-09-22 ruling says it is rebuilt, never revived. Do not diff it against
  master to judge it: master has moved far past its base, so `git diff master a2a4179b9` shows 196
  files and is meaningless -- read `git show a2a4179b9`.

**The ruled rhythm axis is blocked by one expression, and it was built to be.** `companion_admits`
is `n = min(len(cell.intervals), len(head.intervals))` then `_contour(cell)[:n] !=
_contour(head)[:n]` (`device_schedule_seat.py:155-157`). `subdivide_cell` returns
`intervals=cell.intervals + (direction,)` (`src/planner/cell_transforms.py:197`) -- the source
intervals are untouched and one is appended. So for any subdivision `n == len(head.intervals)` and
the two contour prefixes are IDENTICAL: `turns_over` is False for every cell in every pool, always,
with no data dependence. This is not a threshold that can be widened; it is an identity. And it is
deliberate: the finding's own second refuted rule was faulted precisely for ADMITTING `(-7, 7, -7,
1)`, which is this head subdivided. **The rule now named as the blocker was adopted because it
blocks exactly the transform the later ruling names as the live axis.**

Measured from the committed pools, read-only, no compose: `can_subdivide`
(`cell_transforms.py:172-177`, last duration >= 1/8) is true for **24 of 37** cells in
`motion_preludes_cells.yaml` and **11 of 21** in `preludes_cells.yaml`, so `derived_companions`
(`cell_derivations.py:36-44`) offers 70 subdivisions pool-wide (35 heads x `sub+`/`sub-`) and the
gate rejects **70 of 70**.

**Triage's framing is too strong and is corrected here: the gate does not forbid rhythm outright.**
Every other verb keeps the source rhythm by explicit construction -- `invert_cell`
(`cell_transforms.py:99-101`), `step_run` (`:144-155`, `durations=cell.durations`), `lift_rest`
(`:74-83`), `drop_anchor` (`:86-96`) -- but `retrograde_cell` (`:104-106`) routes through
`thematic_transform.retrograde` (`src/planner/thematic_transform.py:125-138`), which REVERSES the
duration list. For a cell whose durations are not palindromic that is a real rhythm change, and it
already passes the gate. Measured on the pools: durations are palindromic for **25 of 37** and **12
of 21** cells, for which retrograde is no rhythm change -- but the finding's own head is one of the
minority. `(-7, 7, -7)` retrogrades to intervals `(7, -7, 7)` (contour turns over at every
position) with durations `[3/16, 1/16, 3/16, 1/16]` -- the snap phase-flipped to long-short -- and
`cell_currency` (`src/composition_model/device_schedule_currency.py:50-60`) is the MODAL duration,
so the currency conjunct passes on an unchanged multiset, and `is_bland` is False so the `prefer`
rank keeps it. So a rhythm-phase companion is reachable TODAY for this head, without touching the
gate. That is the cheapest available experiment and nobody has run it.

**A latent defect found while verifying, not yet reached by any caller.** `can_subdivide` tests the
SUBJECT lattice floor (`cell.durations[-1] >= _GRID_UNIT * 2`, `_GRID_UNIT = 1/16` from
`sg_constants_tables.SLOTS_PER_WHOLE_NOTE = 16`), and `subdivide_cell` then halves that last note.
A dotted quaver last note (3/16) clears the floor and halves to **3/32**, which
`common/constants_duration.py:44-52` excludes from `VALID_DURATIONS` on purpose (its own note at
`:53-58`: "the DOTTED semiquaver (3/32) is deliberately still absent"). This is #0195's exact trap,
which `can_diminish` was fixed for by delegating to `VALID_DURATIONS`
(`cell_transforms.py:126-134`) and which `cell_transforms.py:42-44` already names in a comment
without the guard acting on it. Four pool cells carry a 3/16 last note (2 in each pool). It is
harmless only because the contour gate makes `sub+`/`sub-` unreachable -- **the moment the rhythm
axis opens that gate this becomes a live off-grid bug**, so `can_subdivide` must be re-based on
`VALID_DURATIONS` in the same change, not after it.

**Two citations in this file name things that do not exist; do not send a session after them.**
`sequence_cell` (lines 229 and 261 above, and repeated at `device_schedule_seat.py:147`) is not
defined anywhere in `src/` -- `grep -rn sequence_cell` returns only those three prose hits. And
`ornament_cell` IS built (`cell_transforms.py:159-169`) but is absent from `derived_companions`;
its only consumer is `derivation_scheduler._new_idea_cell`
(`src/planner/derivation_scheduler.py:79`), and that module has no importer in `src/` or `tools/` --
only `tests/prelude_derivation_test.py:18`. It is an island, not a precedent.

**Genuinely open, and the smallest correct next step.**

1. The ruled corpus measurement, FIRST, and it needs a new instrument. Nothing under `data/mined/`
   records more than one figure per source movement: `data/mined/preludes/cell_vocabulary.yaml` is
   21 cell rows over 21 distinct sources (catalogue numbers 1006, 807, 808, 810, 811, 846, 846a,
   847, 848, 850, 862, 869, 872, 879, 884, 887, 893, 924a, 926, 930, 996 -- one each), and
   `gesture_grammar.yaml` is aggregate only (`pieces: 34`; keys `marginals`, `succession`,
   `conversation`, `imitation`). The extraction to extend is `tools/corpus/build_prelude_cells.py`
   with `analysis/device/prelude_suitability.is_prelude_suitable` (`:72`). It must emit a per
   movement figure INVENTORY, then report n/n on: does the second figure differ in duration
   sequence, in note count, or only in contour?
2. Only if (1) licenses rhythm: replace or conjoin the single expression at
   `device_schedule_seat.py:155-157` with a term over `cell.durations`, re-base `can_subdivide` on
   `VALID_DURATIONS`, and only then add `("orn", ornament_cell(cell=head))` to `derived_companions`.
   Keep `draw_derived_companion`'s L021 assert (`cell_derivations.py:74-78`): a rhythm term that can
   empty the pool must throw, never fall back.
3. Independently of both: half one, REBUILT from the ruling and not revived from `a2a4179b9`.

**Blockers that are not engineering.** (i) `canonical.db` is main-checkout only and gitignored --
present at the main checkout, absent from this worktree's `corpus/` (which holds only `barok.sql`,
`samples/`, `subjects/`), so step 1 runs from the main checkout or not at all. (ii) The ear:
operator 2026-09-22, *"#0508 stays OPEN, and its axis has moved... The contour axis is closed... Do
not propose a fourth contour rule."* Bob's named fault, *"one figure, never varied"*, is the
acceptance test for any step 2, and he has already refused half two on it. (iii) Operator
2026-09-22, *"`s/f0507-metre` (`a2a4179b9`) stays held and DO NOT MERGE. Half one is not to be
merged; if it is ever wanted it is rebuilt, not revived."*


## Progress 2026-09-22 (drain) -- the `can_subdivide` off-grid trap is FIXED, and it was #0195's own rule never reaching its second site

The section above recorded this as *"the only item here I would have asked to file"*. It did not
need filing: the default is FIX, and the fix already existed elsewhere in the tree.

### What was wrong

`planner/cell_transforms.can_subdivide` gated on the LENGTH of the source note --
`durations[-1] >= _GRID_UNIT * 2`, i.e. at least a quaver -- where the question is what the HALF
is. A dotted value is two grid units and still halves off the vocabulary: **3/16 halves to 3/32**,
which `VALID_DURATIONS` excludes by a recorded decision (*"the DOTTED semiquaver is deliberately
still absent ... adding it is a one-line decision to be taken on its own merits"*).

**This engine already knew that.** `planner/thematic_transform.can_diminish` asks the identical
question and settles it in terms:

> *"this is STRICTER than `dur >= 1/8`: a dotted quaver (3/16) clears that bar and still halves to
> 3/32, which is off the 1/16 composed grid (#0195)"*

So this is not a new rule. It is **#0195's rule reaching the second of the two predicates that
needed it** -- `thematic_transform` was fixed, `cell_transforms` was not, and the two sat in
sibling modules disagreeing about the same question for as long as both have existed. #0195's own
title is *"four disagreeing duration vocabularies"*; this is a fifth disagreement of the same
family, in the predicate rather than in the table.

### What it admitted, measured over the committed pools 2026-09-22

**19 cells pass the length proxy and halve off `VALID_DURATIONS`** -- eleven to 3/32, seven to
5/32, one to 9/32 -- in `corpus_wide_cells.yaml`, `motion_preludes_cells.yaml`,
`preludes_cells.yaml` and `cell_vocabulary.yaml`.

**Stated carefully, because the number invites an overstatement.** That is a count of cells the
GATE admits wrongly. It is NOT a count of illegal notes in composed output: the pools already carry
tied values a single note cannot hold (a 5/16 last note appears seven times), so what the realizer
does with an off-vocabulary cell duration is a separate question and nobody has traced it. **The
defect repaired is the predicate, which is wrong on its own terms and against its own sibling.**

### The repair

`can_subdivide` now asks `half in VALID_DURATIONS`, written the same way `can_diminish` writes it,
against the same vocabulary, imported from the same module. `_MIN_SUBDIVIDED_NOTE = 1/16` sits
beside it to hold the floor exactly where it was: membership ALONE would newly admit a
semiquaver-final cell (halving to a legal demisemiquaver) and there are **64** of those in the
pools, which is a vocabulary WIDENING and not this repair.

It also takes the borrowed constant out of the predicate. `_GRID_UNIT` is
`theory.sg_constants_tables.SLOTS_PER_WHOLE_NOTE` = 16 -- **the SUBJECT GENERATOR's lattice**, and
`common/constants_duration.py` records that exact conflation as having been removed from
`score_source` when the demisemiquaver separated the two vocabularies: *"the figure vocabulary got
finer; the subject vocabulary did not."* It was still borrowed here.

Admitted before and after, so the change is provably non-expanding:

| last note | half | before | after |
|---|---|---|---|
| 1/2, 1/4, 1/8 | 1/4, 1/8, 1/16 | yes | yes |
| 3/8 | 3/16 | yes | yes (dotted, and its half is legal) |
| **3/16** | **3/32** | **yes** | **NO** |
| **5/16** | **5/32** | **yes** | **NO** |
| **9/16** | **9/32** | **yes** | **NO** |
| 1/16 | 1/32 | no | no (floor held deliberately) |

### Gates

`tests/cell_subdivide_grid_test.py`, 7 checks, four of them REJECT fixtures -- including one that
fails if anyone "fixes" the floor by dropping `_MIN_SUBDIVIDED_NOTE`, and a sweep over the whole
vocabulary asserting no admitted cell can emit an illegal duration.

**One existing test was edited, and it encoded the defect.**
`cell_derivations_test.check_every_derivation_is_related_and_distinct` required `sub+`/`sub-` of a
`_HEAD` whose last duration IS 3/16 -- i.e. it required a derivation that emits 3/32. The edit does
not weaken it to let a change pass: the claim is split so the six always-available verbs are still
required of that head, the subdivision pair is still required of a head that can legally subdivide,
and the refusal is now asserted explicitly with its reason.

Band: 90 passed, including `compose_brief_output`, `note_writer_contract` and `tracer` -- tests
named for the OUTPUT rather than for the changed module. Confirming composes: `prelude Bb/33`,
`C/1000`, `Am/1001`, all 0 errors, and **`Bb/33` reproduces #0507's record exactly** (24 bars, 419
notes, 0 errors, 0 warnings), so the change is inert on that piece rather than merely harmless.

### One thing found beside it and NOT fixed, because I do not know which side is right

`_ORNAMENT_NOTE_VALUE = _GRID_UNIT` = **1/16**, while `ornament_cell`'s own docstring says the
mordent's first two notes are **"at 32nds"**. Code and doc disagree by a factor of two. The
plausible story is the same conflation one line up -- the author reached for "the grid unit" and
got the subject lattice's 1/16 where the figure vocabulary's floor is 1/32 -- but that is a guess,
and changing an ornament's note values changes composed music. Carried on the session's outstanding
list rather than fixed blind: it wants either the ear or whoever wrote the 926-family derivation.
