---
id: 508
slug: the-alternation-cell-displaces-by-an-octave-so-the-melody-lives-in-a-fifth
severity: medium
disposition: wontfix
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

**[Corrected 2026-09-23: the experiment above is REFUTED by reading, and needs no run.** The
multiset is unchanged but the MODE is not: `cell_currency` takes `Counter(durations).most_common(1)`,
and on a tie that returns the value encountered FIRST. The head `[1/16, 3/16, 1/16, 3/16]` is a
2-2 tie, so its mode is 1/16 (currency `16th`); its retrograde `[3/16, 1/16, 3/16, 1/16]` has mode
3/16, which is at `_CURR_8TH_CEIL` and bins `other`. The currency conjunct therefore REFUSES the
retrograde of this head, and no rhythm-phase companion is reachable for it today.]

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

## Progress 2026-09-22 (the ruled corpus question, ANSWERED) -- Bach's second figure ALWAYS turns the contour over, and in two cases out of three it changes the rhythm as well

**The question, as the 2026-09-22 ruling put it:** *does Bach's second figure in a prelude differ
from his first in rhythm, in note count, or only in contour?* It is answered, over the staged
`preludes` slice, with a new instrument. **The disposition does not move**: this answers one
question, it does not close the finding, and it authorises no build.

**The one-sentence answer.** CONTOUR is the only axis Bach moves every time -- **21 of 21** -- and
it is necessary but not sufficient: he *also* changes the rhythm in **14 of 21**, of which **9 of
21** are a real note-VALUE change rather than the same values counted over a longer statement, and
he **never** changes the rhythm while keeping the contour (**0 of 21**, at every floor).

### The instrument, because it did not exist

The triage section above recorded that nothing under `data/mined/` holds more than one figure per
source movement. That is now built, and it is the SAME read, not a second one:

* `src/analysis/device/cell_bar_shapes.py` (NEW) -- the bar-cell read, MOVED out of
  `extract_cell_vocab` unchanged: the statement reduction, the diatonic level space, the 1/32 grid
  refusal, and the `(contour, rhythm)` bucket. It was moved rather than copied because
  `extract_cell_vocab` stood at **132 statements against an M008 cap of 80**; it now stands at
  **56**, under the cap for the first time, and the new module at 79.
* `src/analysis/device/figure_inventory.py` (NEW, 65 statements) -- the RANKING over that bucket
  dict, plus `compare`, which states the three axes.
* `tools/mine_figure_inventory.py` (NEW) -- the DB reader; writes
  `data/mined/preludes/figure_inventory.yaml`.
* `tests/analysis/figure_inventory_test.py` (NEW, 10 checks, every one a REJECT fixture).

**Rank 1 is the committed cell, PROVED not asserted.** `mine_cells` takes `max` of the bucket dict;
the inventory takes `sorted(..., reverse=True)` of the same dict by the same key. Every run of the
tool re-emits the whole of `cell_vocabulary.yaml` from the very rows it measured and refuses to
write unless the text is **byte-identical** to the committed file. It is, so the move is inert on
the artefact as well as on the reducer, and the inventory's first figure IS the cell the engine
draws rather than a second reading of it.

### The numbers, dated 2026-09-22, over `preludes` on the 2026-09-21 corpus

Population: the slice's 96 movements; **21** have a first figure (a rank-1 bar-shape stated in >= 8
distinct bars -- the vocabulary's own admission). Excluded: 6 `no admissible figure bars`, 69
`no invariant cell (through-composed)`. SOPRANO only, the 2026-08-16 ruling. "Second" = the second
most STATED bar-shape, counted in distinct bars.

The second figure is reported at three bar floors, because the answer must not be a floor's
artefact:

| | floor 1 (any runner-up) | floor 4 | floor 8 (it TILES too) |
|---|---|---|---|
| **n** | **21** | **17** | **7** |
| CONTOUR differs | **21/21** | **17/17** | **7/7** |
| RHYTHM differs | **14/21** | 11/17 | 3/7 |
| ... net of a period change | **9/21** | 6/17 | 2/7 |
| NOTE COUNT differs | **13/21** | 10/17 | 3/7 |
| contour ONLY | 7/21 | 6/17 | **4/7** |
| rhythm ONLY | **0/21** | **0/17** | **0/7** |
| both axes | 14/21 | 11/17 | 3/7 |
| modal note VALUE differs | 5/21 | 4/17 | 1/7 |

**Read the three axes as NESTED, not as alternatives.** Two bar-shapes that agree on both contour
and rhythm are ONE bucket, so every pair differs on at least one: the joint distribution has three
cells, never four, and the artefact asserts the partition rather than assuming it. And a note-count
difference IS a rhythm difference -- different-length duration sequences -- so `note_count_differs`
is a sub-count of `rhythm_differs`. Of the 14 rhythm changes at floor 1, 13 change the note count
and **one does not**: BWV 869, three notes against three, `[1/4, 1/4, 1/2]` against another
three-note rhythm.

**Five of the 14 rhythm changes are a PERIOD change, not a note-value change**, and must be read
out. BWV 807's first figure is a four-note quarter-bar cell of semiquavers and its second is the
twelve-note bar-long cell that is three of it: an unbroken stream of one note value, a longer
statement. `rhythm_is_a_tiling` marks those five (807, 810, 811, 872, 926), and netting them out is
what turns 14/21 into **9/21**.

### What this says to the RULED rhythm axis, and what it does not

1. **The rhythm axis is LICENSED, and it is a JOINT requirement, never a substitute.** Bach's
   second figure turns the contour over every single time. A design that changes the rhythm and
   leaves the contour alone has **no corpus support at all** -- `rhythm_only` is 0 of 21, 0 of 17
   and 0 of 7. The contour axis being CLOSED as a *sufficient* rule did not make it optional; the
   corpus says it is the necessary one. What is missing beside it is the rhythm, in about two cases
   in three.
2. **The live gate would refuse 4 of Bach's 21 real second figures.** `companion_admits` is
   `_contour(cell)[:n] != _contour(head)[:n]`, and the inventory runs that exact test:
   `contour_differs_over_overlap` is **17/21**, 13/17, 6/7. The four it refuses are BWV 807, 872,
   926 and 996 -- and three of those four are the PERIOD case, where the second figure opens with
   the first figure's own contour and then goes on. So the prefix test does not merely block
   subdivision by construction (triage, above): it also refuses the shape Bach reaches for when he
   states his figure over a longer span.
3. **THE FLOOR MATTERS AND IT CUTS AGAINST THE RHYTHM.** The more the second figure TILES -- the
   more it behaves like a second *running* figure rather than an episode -- the less often its
   rhythm differs: 14/21 at floor 1 falls to **3/7** at floor 8, and `contour_only` rises from
   7/21 to **4/7**. n = 7 is small and nothing should be built on that cell alone, but the
   direction is the opposite of the one a rhythm-first design would want, and it is stated here so
   it is not discovered later as a refutation.
4. **Where the note VALUE moves, it moves FASTER, 4 times in 5.** The five movements whose modal
   note value changes are BWV 862 (1/8 -> 1/16), 887 (1/8 -> 1/16), 893 (1/8 -> 1/16), 924a (1/16
   -> 1/32) and 996 (1/16 -> 1/8, the one slower). Three of the four are exactly one grade of
   diminution.
5. **This is NOT a licence for `subdivide_cell`, and must not be read as one.** None of the five is
   the first figure with one interval appended and its last note halved, which is what
   `subdivide_cell` builds (`cell_transforms.py:197`). They are different figures that happen to
   run at a finer grain. The corpus licenses *a second figure at a different rhythmic grain*; it
   says nothing in favour of the particular transform the triage section named.

### Two things that surprised me, stated as surprises

**(i) `rhythm_only` is categorically zero.** I predicted 0-2 of 21 and expected 1 or 2; it is 0 at
every floor, which makes "a second RHYTHM" -- the hypothesis the 2026-09-22 ruling named as the
live axis -- something Bach never does *on its own*. The hypothesis survives only in its joint
form.

**(ii) The live figure pool cannot even produce this finding's head cell any more.** Measured
read-only into a scratch file, not written: `build_prelude_cells.py --slice preludes` run against
today's 21-row vocabulary yields **8 cells**, against the 37 the live
`data/grammars/device_schedule/motion_preludes_cells.yaml` carries, and **BWV 922's `(-7, 7, -7)`
is not among them** -- 922 is absent from the current vocabulary entirely, because the soprano-only
ruling (2026-08-16) is what excluded that left-hand broken octave in the first place. So the cell
Bob refused is a survivor of the pre-soprano-only, pre-rebuild generation. **This is NOT new and is
NOT filed**: `workflow/todo.md` § *"THE PRELUDE FIGURE POOL IS 81% STALE"* already carries the
staleness and its unregistered red test
(`tests/prelude_cell_pool_test.py::check_every_pool_cell_is_a_row_of_the_staged_slice_vocabulary`,
red on master since `924f55268`, 2026-09-21, and confirmed red here on two files this branch does
not touch). What is new is the **8**, and that #0508's own head cell is one of the 29 the current
mine does not produce. Re-promoting is ear-gated and collides with the 2026-08-19 "a four-cell
narrow slice made every seed sound the same" ruling, so it is not done here.

### Prediction, and how it held

The bands were written before the run and are in the session log. Every number landed inside them
except one: `contour_differs_over_overlap` was predicted 18-21 and measured **17**, one below the
band -- in the direction that makes the live gate look WORSE, not better. Recorded rather than
smoothed.

### What is NOT answered, and what a build session must still settle

* The inventory is a bar-SHAPE ranking, not a contiguity claim. Nothing here says Bach's second
  figure occupies a block of its own rather than alternating bar by bar with the first, and our
  companion mechanism is block-scoped (`phase_figure_slots`). That is a different measurement.
* n = 21 is the whole population that HAS a first figure; 69 of 96 preludes are through-composed by
  this mine's own floor and contribute nothing. A movement states many shapes (BWV 1006 states 49
  distinct ones over 138 bars), so rank 2 is the second of a long tail.
* BWV 846 and 846a are the same music under two catalogue numbers and both are in the 21. Their
  second figure is a ONE-bar shape and drops out at floor 4, so they affect the floor-1 column
  only.
* The artefact is a MEASUREMENT, not a contract. It is committed under `data/mined/preludes/` with
  its corpus stamp, and no `src/` code reads it or should until a build item asks for one.

## Progress 2026-09-22 (the ruled widening) -- BUILT, and REVERTED under E011: it admits three more of Bach's second figures and moves ZERO notes

**The ruling** (2026-09-22, on the measurement in the section above): *"widen to admit the period
case"*, with the acceptance criterion *"narrow change to one prefix test, gated by re-running the
21 and requiring all 21 admitted."* It was built to that criterion, it reached 20 of 21, and it is
**reverted** -- E011 landed the same day and refutes it outright. `disposition` does not move.

### The screen, first, because E011 says it goes first

`tools/probe_notes_moved.py`, five preludes composed before and after in this worktree by the
patch recipe (C/1000, Am/1001, Bb/33, G/7, Dm/512):

```
  prelude_Am_1001    252 notes   0 moved   0.00%
  prelude_Bb_33      419 notes   0 moved   0.00%
  prelude_C_1000     245 notes   0 moved   0.00%
  prelude_Dm_512     481 notes   0 moved   0.00%
  prelude_G_7        523 notes   0 moved   0.00%
  TOTAL 0 of 1920 notes moved = 0.00%   pieces bit-identical: 5 of 5
```

**Zero. Not a small number -- zero, and provably so rather than by luck.** [Corrected
2026-09-23: this paragraph first said every verb in `derived_companions` preserves the head's
duration sequence note for note. That is false -- `retro` REVERSES the durations and `sub+`/`sub-`
append a note and halve the last -- and it is not why the count is zero.] The zero is
`is_tiling`'s LENGTH arithmetic: it is true only when the longer duration sequence is the shorter
stated k >= 2 times, so equal lengths are never a tiling, and every derivation but the
subdivisions keeps the head's length n (`inv`, `retro`, `run+`, `run-`, `lift`, `drop`), while a
subdivision has n + 1 notes, never a multiple of n for n >= 2. So no derivation the engine can
draw today can reach the new term at all, and the admissible set is identical for every
head in both committed pools -- measured, 0 newly admitted over `motion_preludes_cells.yaml`'s 37
cells and `preludes_cells.yaml`'s 21, every cell taken as a head against every derivation offered.

*"A fix which improves less than 2% of notes is not worth the bother"*, and nothing unmoved can
have improved. **Reverted.**

### The reproduction, which held exactly

The live gate `_contour(cell)[:n] != _contour(head)[:n]` run over the 21 pairs of
`data/mined/preludes/figure_inventory.yaml` reads FALSE for exactly **BWV 807, 872, 926, 996** --
17 admitted, 4 refused, the four the section above names. The premise is sound.

### The rule that was built, and how the data separated it from refutation 3

One new disjunct, on the RHYTHM axis, not a fourth contour rule:

```python
new_period: bool = is_tiling(cell.durations, head.durations)
return (turns_over or new_period) and cell_currency(cell) == currency and seats(cell)
```

`is_tiling` is `figure_inventory`'s own predicate -- the one the corpus count already uses to net
the period change out of its rhythm axis -- hoisted to `theory/rhythm_period.py` so the mine and
the gate could not drift (the `root_motion` pattern; #0195 is the standing lesson about two
sibling modules asking one question).

**It separates Bach's period case from the refuted head-plus-a-note case ON THE DATA, and the
separation is structural rather than a threshold.** Appending a note takes n durations to n + 1,
and n + 1 is never a multiple of n for n >= 2, so a subdivision NEVER tiles. Measured, not argued:
over both pools, every cell as a head against every derivation, the disjunct newly admits **ZERO**
of them -- `sub+`/`sub-` included, which is the point. The two recorded refuted cells stay refused
(`(-6, 7, -7)`, the nudge; `(-7, 7, -7, 1)`, the head with one note more), and so does the real
`subdivide_cell` output on a head whose last note legally halves.

**Before / after on the 21: 17 -> 20.** Non-emptiness needs no measurement -- a disjunction admits
a superset, so a gate that could not empty still cannot -- and it was measured anyway: 0 heads with
an empty admissible set in either pool, before and after.

### BWV 996 is the 21st and it was NOT forced, because forcing it rebuilds refutation 3

996 is not the period case: 5 notes against 3 over the SAME 3/8 span, modal note value moving
1/16 -> 1/8. Two rules would admit it, and both were measured and refused:

* **A modal-note-value disjunct.** Over the pools it newly admits exactly **six** derivations and
  every one of the six is `sub+`/`sub-` -- the head with one interval appended and its last note
  halved, which is refutation 3's own cell. On the data, 996's kind is not separable from the
  refuted case on this axis.
* **A note-count threshold** (`abs(len(cell) - len(head)) >= 2`). It does separate them: Bach's four
  are 8, 4, 3 and 2 notes apart and every subdivision is exactly 1. It was refused on sight --
  `subdivide_cell` appends exactly one note by construction, so this is the refuted rule with a band
  drawn round it, and *"widening the band to pass is the knob the method forbids."*

A cycled-contour comparison (fold the longer onto the shorter's period) was also tried on paper: it
admits 21 of 21 and then admits `(-7, 7, -7, 1)` too, and it is a fourth rule defined purely over
interval contour, which this module's third refutation forbids by kind.

So **20 of 21 was the honest ceiling**, and it is stated as a refusal the gate makes deliberately,
not as a gap to be closed later.

### Bob, blind, on `prelude C/1000` (22 bars, 245 notes, 0 errors, 0 warnings)

The piece is bit-identical to what master composes, so this read is of the EXISTING piece and the
widening cannot have moved it. **Verdict: "No. Not fit to be auditioned. Not close."**

His fault 1, verbatim:

> *"One figure, ~34 statements, and six of its eight time-units are a single decaying pitch -- the
> texture stops twice per bar"*, bars 1-17.

And directly on the question:

> *"The piece runs on one figure for seventeen of its twenty-two bars, and a second, genuinely
> different figure appears only at bar 18, when the piece is already over. ... the honest
> arithmetic: one figure for 77% of the piece, a genuine second figure for three bars, and those
> three bars arrive as a coda rather than as a counter-idea."*

He named the companion bars (3, 6, 10, 13, 15) exactly and called them *"decorations of Figure A's
held note ... the first one wearing a hat"*.

**"One figure, never varied" did NOT move -- it cannot have, at 0 notes moved -- and it is now his
WORST fault rather than his second worst.** His refusal is fault-scoped to faults this change does
not touch and does not claim to: the gait (a 1+1+6 cell that stops twice a bar), the bass losing
its floor at bars 16-21, seven bar-ends where both voices hold to the barline with no attack, the
B minor over the G pedal at bar 19, no clean root-position tonic anywhere, and a final bare C3+C6
on the last quarter of bar 22.

**His root-cause sentence is the one that matters here, and it re-points the finding:**

> *"That is the root cause and it is not a variety problem -- it is a continuity problem. ... Give
> the lower voice motion where the upper voice holds and half of this list disappears without
> another note being changed."*

### What this says about #0508's axis

Three refutations of the contour axis are recorded above. This adds a fourth fact of a different
kind: **the companion DRAW is not where the figure-variety fault lives at all.** The gate can be
made corpus-correct -- it now refuses one Bach second figure instead of four -- and not one note
changes, because the derivation VOCABULARY, not the admission test, is what bounds the companion.
Every verb preserves the head's rhythm, so no gate written over rhythm can bite until a
period-changing derivation exists. Any further work on `companion_admits` is work on a predicate
that cannot reach the music.

The exact three-line change is recorded above and is rebuildable in minutes if a period-changing
derivation ever lands; until then it would be a rule nobody can hear.

### Surprises, stated as surprises

**(i) The gate and the music are decoupled, and by construction rather than by accident.** I
predicted the widening would be inert before composing (from reading `cell_transforms`, where every
verb preserves `durations`), so the 0.00% confirmed a prediction rather than surprising me. What
did surprise me is the STRENGTH of it: not "few notes moved" but zero, on five pieces, provable
from the transform vocabulary without composing at all. A gate this far from the output should not
have been the shape of the ruled next step, and the measurement that would have shown it -- which
derivations the gate actually refuses -- is cheaper than the corpus mine that preceded it.

**(ii) The live gate refuses `lift` and `drop` on most heads, and that is CORRECT.** Measured:
`lift` is admitted for 7 of 37 and 8 of 21 heads, `drop` for 7 of 37 and 10 of 21. Both change only
`intervals[0]`, so they pass only when that interval's SIGN flips. `lift` of `(-7, 7, -7)` is
`(-6, 7, -7)` -- the exact nudge #0508 was filed on. So four of the eight verbs are largely
unreachable, the admissible set is mostly `inv` / `retro` / `run+` / `run-`, and Bob's *"the head
inverted ... that is the entire vocabulary"* is a fact about the VERB LIST, not about the gate. The
three composed here drew `run-`, `run+` and `inv`.

## 2026-09-23 -- HALF ONE REBUILT from the ruling, screened error-clean, REFUSED by blind Bob 3/3, REVERTED

Worked unattended under the orchestrating session's 2026-09-22 rulings on the two forks
`a2a4179b9` stopped on: **(A)** the snap declines a target that would make a statement a literal
repeat (the checker's `literal_repeat`, an ERROR); **(B)** consonance is with the bass that SOUNDS,
not the slot's chord tones. Rebuilt, not revived: `a2a4179b9` was read for its two stops, nothing
was cherry-picked. `disposition` does not move -- the orchestrator decides it.

**The build is preserved at `529ef8ffb` (rebased from `f7632c344`) and reverted by the commit after it** on `s/f0508-snap`,
so the measured change has a durable sha and the branch tip carries none of it.

### What was built (`529ef8ffb`)

* `realizer/spun_long_note.py` -- one pass over each chord window's ASSEMBLED figure (the re-fitted
  tail and the statements that start in it), elaborate path only, after both strong-beat snap sites
  and before the weave and the second voice. A note is LONG when it is longer than its statement's
  shortest value and at least the 1/16 vertical floor, so a uniform figure is byte-identical (the
  2026-07-13 ruling). A long note snaps, in the strong-beat snap's own order (hoisted as
  `spun_cell.SNAP_SEARCH`, never past a third), to the nearest chord tone CONSONANT with the bass
  under it -- the slot root when the figure runs above, every chord tone when the figure is the bass.
* (A): a target is declined when it adds a hard loop to the voice's span stream, judged by the
  checker's own `checker.repetition.find_loops(hard=True)`; with none left the note keeps its pitch.
* (B) ON THIS PATH: the spun snap never sees a pedal slot -- a pedal block is the `pedal` family,
  F.arpeggio over `realize_span`, and carries no spun cell. So the rule took the sounding-bass pitch
  class as its input (a pedal being a bass that is not the slot root, pinned in the tests) and the
  spun caller passed the planned root. **Seed 1001 bar 31 on today's master is not a pedal bar**: the
  slot is V of G minor and the moving peer holds its root, D2, for the bar.
* `spun_weave` took `held` and never wove an owed seventh or diminished fifth onto a long note --
  in 1001's 2/4 half-bar windows the held 3/16 was the ONLY weak onset, so the weave had been
  laying a sustained tritone there (base b2 F5 over vii0 of C minor, b4 D#5 over A-C-Eb).
* Reject fixtures: the third identical group refused (A), a slot chord tone a fourth over the
  sounding bass moved (B), the seventh a chord tone but no consonance, the uniform figure, the floor;
  and a weave fixture that fails if `held` is not read.

### The prediction, and how it held

Written before composing (`prediction.md` in the session scratch): the 14 uniform-head seeds
bit-identical, the six mixed-head seeds (1001 and 1010 on BWV 922, 1007 and 1020 on 872, 1012 on
863, 1018 on 924a) moving, and named bars. **Every one held**: 14 of 14 bit-identical; 1001 b2
`F5 -> D5`, b4 `D#5 -> C5`, b8 `G#4 -> F4`, b31 `F#4 G4 A4 A#4 -> F#4 A4 A4 A4`; 1018 b22
`A5 -> B5`, `F5 -> E5`, and b23 `C6 -> D6` with group 4's `A5 -> G5` -- (A) firing, because B5 made
the third identical `D5 F5 B5` group. No surprise, so no hard stop on that count.

### The screen (`prelude --affect klage` 1001-1020, `--workers 2`, `--no-pdf --no-annotate --mechanical`)

| tree | error-clean | errors |
|---|---|---|
| base (the clean tree, composed in this worktree before any edit) | **18 / 20** | 1007, 1015 `unwarranted_chromatic` |
| + half one | **18 / 20** | the same two, the same bars |

No seed went clean -> errored. `chord_not_stated` warnings **+12 / -2** (1001 13 -> 21, 1010 3 -> 6,
1012 8 -> 9; 1018 11 -> 10, 1020 1 -> 0): the quality tones the weave used to lay on the held note
had nowhere else to go. E011 screen (`tools/probe_notes_moved.py`): **202 of 6599 notes moved,
3.06%**, 14 of 20 pieces bit-identical, no note-count change. (E011's bar did not apply -- a listener
named the fault -- and was cleared anyway.)

### BOB, blind, three reads -- NO, NO, NO, each naming a fault this build CREATES

Fed only `bob.md` and a `.note` under a neutral name; told nothing of the change.

* **1001 (piece A): "the piece has a rhythm but no line."** *"In 49 of those beats the cell is one
  pitch dropped an octave. In 5 more it is one pitch struck twice."* He names bars 11-12 (*"each goal
  note stutters (F5 three times, then B-flat5 three times), re-struck a semiquaver apart, which is a
  hiccup rather than a figure"*) and 29-32 (*"the top is then pinned to A4, struck six times in three
  bars"*) -- both the snap's own output on the `run+` companion `(1, 1, 1)`, whose long notes are a
  step from the flicks either side. And *"whole bars come back unchanged: 2=5"*: bar 2 equals bar 5
  only because the build removed the woven F5.
* **1018 (piece B): "the note the ear follows keeps sounding against a 7th, a 9th or a bare 4th."**
  *"The treble spells one chord per beat, and its longest, highest note of each figure falls on the
  half-beat. The bass's passing eighths fall on that same half-beat."* Bar 23: *"a major 9th, a major
  7th and a major 9th"* above the bass -- the first of those is the build's own `D6` over the peer's
  `C3`, where the base's `C6` was an octave.
* **1020 (piece C): the held notes are the bass's pitch.** *"In 7 of the 8 half-bars in bars 13 and
  15-17, the top's held note is the bass's own pitch, two or three octaves up ... Each chord flashes
  past in two sixteenths and then fades to a bare octave."* Bars 13, 15-17 are bars the build moved.
  (His biggest fault, bars 18-23's locked sixths, is the `spun_parallel` texture, untouched here.)

Bob's refusal ends the change: **reverted.**

### Diagnosis -- why snapping the long note cannot deliver the ruling on this path

1. **"The bass that sounds" does not exist yet when the figure is snapped.** `render_spun_span`
   seats the second voice AFTER the figure and against it; the moving peer (`spun_dialogue`, 258 of
   the 20 pieces' 305 spun realisations in the base traces) ranks consonance only at its OWN attacks
   and admits stepwise passing tones on weak eighths -- which, for BWV 924a's `1/16 1/16 1/8` groups,
   is exactly where every long note starts. The root proxy (B) therefore made the long note
   consonant with a bass that was not sounding (1018 b23), and where the bass DID sound the root, it
   put the held note on the bass's own pitch class (1020's bare octaves). Consonance with what
   sounds is a property of the PAIR, and the pair is decided in two places in the wrong order.
2. **A per-note snap cannot make a line.** On 922's octave cell the long note IS the flick's octave,
   so making it consonant restores one pitch per beat -- Bob's answer to the finding's own
   question, *"find out whether there is a melody under the glitter"*: under this cell there is not.
   On the stepwise `run+` companion the nearest consonance is the neighbouring flick's pitch, so the
   snap re-strikes it.

**What a rebuild would have to settle, stated as analysis, not proposed as the next step:** the
long note and the second-voice note under it must be decided TOGETHER -- the second voice reading
the figure's long notes (not only its own strike onsets) or the two chosen as a pair -- and the
figure's long note must stay part of a line, which a nearest-consonance snap of an octave or
stepwise cell cannot give. The companion `run+` shows the second half: its long notes are
non-chord tones by construction, and re-anchoring the statement (flick on the passing tone, long on
the chord) is a different rule from snapping.

### Half-two residue: does Bach's second figure form its own BLOCK? -- measured, not built on

Read-only from `canonical.db` through the inventory's own readers (`slice_rows` ->
`movement_shapes` -> `ranked_figures`' key), no artefact written. For each of the 21 movements
with a first figure, the bars of figure 1 and figure 2, and the runs of figure 2 against figure 1:

| second figure in >= | n | ONE block | wholly bar-by-bar alternating | fewer runs than a random order | median runs / random-order expectation |
|---|---|---|---|---|---|
| 1 bar | 21 | 4/21 (three are a single bar; BWV 930's is three bars) | 3/21 | 12/21 | 0.69 |
| 4 bars | 17 | **0/17** | **3/17** (BWV 869, 872, 887) | 11/17 | 0.68 |
| 8 bars | 7 | **0/7** | **0/7** | 6/7 | **0.42** |

**Neither.** Bach's second figure never forms one block of its own and only rarely alternates bar
by bar: it comes in SEVERAL short clumps interleaved with the first (typically 2-4 runs of 2-5
bars, e.g. BWV 848 `[4, 4, 4]`, 810 `[3, 4, 5]`, 807 `[2, 2, 2]`), and the more it tiles the more it
clumps (0.42 of a random order's run count at floor 8). 71 of the 132 second-figure bars at floor 4
have a second-figure bar next to them. What our block-scoped companion (`phase_figure_slots`)
produces against this is NOT measured here.

### The pool, recorded only (not changed)

* 13 of 37 live `motion_preludes_cells.yaml` cells have mixed durations -- the population half one
  touches; 14 of this screen's 20 seeds draw a uniform head and are untouched by any long-note rule.
* The staged vocabulary's fall 46 -> 21 has a known cause, recorded in `workflow/todo.md`:
  `b5c6baace` (2026-09-19) took it 46 -> 22, `924f55268` 22 -> 21. Re-promotion needs no DB
  (`build_prelude_cells.py` reads the committed vocabulary). The pool and its red provenance test
  were not touched.

### What is left

* Half one is unbuilt at the branch tip. Any rebuild answers the diagnosis above first.
* Half two's residue (*"one figure, never varied"*) is unchanged; the contiguity measurement is the
  new corpus fact for it.


## Resolution 2026-09-23 -- WONTFIX: the ruled remedy is exhausted, and the one lever left is refused by ruling

Disposition set by the drain session under the operator's delegation of 2026-09-22 (*"make sensible decisions
yourself"*).

**What the 2026-09-21 ruling asked for, and where each half stands.**

- **Half two -- a second figure per piece -- LANDED** (`86d18826`, the derived companion; the split blessed
  2026-09-22). Its residue, Bob's *"one figure, never varied"*, is bounded by the derivation VOCABULARY and not
  the admission gate: the ruled period widening moved 0 of 1920 notes by length arithmetic (section of 2026-09-22),
  and Bob's own root for it is a continuity fault, *"give the lower voice motion where the upper voice holds"*.
  Measured last: Bach's second figure is neither one block nor bar-by-bar alternation -- it comes in several short
  clumps (run count 0.68 of a random order at a 4-bar threshold, 0.42 at 8).
- **Half one -- the note that sounds long takes the consonance -- BUILT TWICE and EAR-REFUSED TWICE**:
  `a2a4179b9` (stopped on two structural forks, 2026-09-21) and `529ef8ffb` (rebuilt from the ruling with both
  forks decided, 18/20 error-clean as master, 3.06% of notes moved; refused by blind Bob on all three reads,
  reverted by the next commit). Bob named faults the build CREATED: *"the piece has a rhythm but no line"*, *"the
  note the ear follows keeps sounding against a 7th, a 9th or a bare 4th"*, *"the top's held note is the bass's
  own pitch"*. **The root is structural:** the prelude's second voice is placed AFTER the figure, so the bass a
  long note will sound over does not exist when the figure snaps -- the moving bass's passing eighths land exactly
  under the long notes -- and snapping each long note on its own cannot turn an octave cell into a line.
- **The octave cell itself (BWV 922's `-7,7,-7`) stays in the pool by ruling.** Dropping it was refused 2026-09-21
  (*"Bach attests it"*); re-promoting the pool from today's soprano-only vocabulary gives 8 cells without it and
  collides with the 2026-08-19 thin-pool ruling. The pool's provenance test (`tests/prelude_cell_pool_test.py`)
  stays red on that account; `workflow/todo.md` carries it.

**Why wontfix and not open.** Every remedy on the record is either ear-refused (half one, twice) or refused by
ruling (dropping the cell), and the one untried direction -- placing the figure and the voice under it JOINTLY --
is an architecture change the n-voice prelude design does not make either (`prelude_voices.md` R9: the runner is
frozen and the principal fits under it).

**Reopen when** the prelude's voices are seated jointly (a figure that can see the bass it will sound over), or
the operator revisits the 2026-09-21 ruling on the octave figure. Do not re-propose: a per-note snap on the figure
(twice refused); a fourth contour rule for `companion_admits`; a modal-note-value or note-count disjunct; the
rhythm-gate widening (inert by construction).
