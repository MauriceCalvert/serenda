---
id: 476
slug: toccata-prelude-3-8-exclusion-rests-on-a-beat-count-the-code-does-not-use
severity: low
disposition: implemented
scope: data/genres/toccata_prelude.yaml, theory.metre_beats, realizer.spun_leapbass
rules: [E007]
blocked_by: []
---

# The toccata-prelude's 3/8 exclusion rests on a beat count the code does not use

## Problem

`toccata_prelude.yaml` excludes 3/8 (prelude_break_plan.md B1a) on this reasoning: a 3/8 bar has ONE
beat, so a bass that strikes once per beat strikes once a bar -- a pedal, not a leaping bass; the little
3/8 preludes over a moving bass (BWV 935/938) move it in eighths, which is the interlocked engine's
territory (B1b).

The leaping bass does not count beats that way. `realizer.spun_leapbass._leaping_bass` strikes on
`theory.metre_beats.beat_onsets_in_range`, whose beat is one denominator unit for a SIMPLE metre and a
dotted group only for a compound one (`is_compound_metre`). 3/8 is not compound there, so a 3/8 bar has
THREE beats and the bass would strike three eighths a bar -- exactly the moving eighth bass the ruling
assigned to B1b (since retired by ear, 2026-09-16). A second beat authority disagrees again:
`output.rhythm_split.is_compound` counts 3/8 as compound.

## Repro

Read, no compose needed: `beat_onsets_in_range(start=Fraction(0), end=Fraction(3, 8), metre=(3, 8))`
walks `beat = Fraction(1, 8)` (not compound) and returns the onsets 0, 1/8 and 1/4.

## Impact

The exclusion holds, and nothing crashes; but the ruling's premise is false, so the operator decided on a
texture the code would not produce. Whether a 3/8 toccata with an eighth-note leaping bass is wanted is
an ear question, not a code one. The comment in `toccata_prelude.yaml` now states the disagreement
(2026-09-17) so it is not re-read as fact.

## Fix sketch

Ruling first: audition a 3/8 toccata-prelude (lift the exclusion on a branch, compose a few seeds) and
keep or retire 3/8 on what is heard. Separately, the two beat authorities should agree on 3/8 -- which
one is right is a notation question (`is_compound` feeds the beat split) against a bass-rhythm one.

## Operator ruling 2026-09-21

**KEEP 3/8 OUT OF THE TOCCATA-PRELUDE, AND CORRECT THE REASON BESIDE IT.**

The exclusion stands; the justification written next to it does not. The code disproves it -- a 3/8
bar is not compound there, so it has THREE beats and the bass would strike three eighths a bar,
which is the moving-eighth bass the ruling thought it was avoiding. Rewrite the comment to state
what actually happens, so it is not re-read as fact.

Composing 3/8 seeds to audition is REFUSED: the texture it produces is close to the line the
operator already retired by ear on 2026-09-16, and the entire prize is one extra metre. Dropping
the ban outright is refused for the same reason plus the worse one -- seeds would start appearing
in a metre nobody has judged.

SECOND HALF, and it is the part that outlives this finding: two beat authorities disagree about
3/8. `theory.metre_beats` treats it as simple (three beats); `output.rhythm_split.is_compound`
counts it as compound. One of them is wrong and they feed different things -- the beat split versus
the bass rhythm. Settle which is right as a notation question and make them agree. That is code,
needs no ear, and it is why this finding is worth a session rather than a comment edit.

**READY FOR CODE.** (Done — see the Resolution below.)

## Resolution — IMPLEMENTED, both halves, on `s/f0415-spun` (2026-09-21)

Closed as ruled. The first half is a comment; the second half is the one that outlives the
finding, and it turned out to reach one module further than the ruling named.

### First half — the reason beside the exclusion

`data/genres/toccata_prelude.yaml` keeps `metre_exclude: [[3, 8]]` and now states what the CODE
would do: 3/8 is simple triple, three eighth beats, so `realizer.spun_leapbass` would strike three
eighths a bar — the moving-eighth bass of the interlocked line (break plan B1b), retired by ear
2026-09-16. The exclusion stands because the metre produces a texture already refused, not because
the bass would pedal. B1a's refuted premise is recorded as refuted and is not restored. No 3/8
seeds were composed to re-decide it (REFUSED by the same ruling).

### Second half — one beat authority

`output.rhythm_split` carried a private `is_compound` reading "/8 with a numerator divisible by
three", which made a 3/8 bar ONE dotted-quarter beat. Settled on the notation convention: a
compound numerator is 6, 9 or 12, so 3 is simple triple and its beat is the denominator unit —
which is what `theory.metre.is_compound_metre` already said, and what `theory.metre_beats` and
`analysis.io.ornament_collapse` already read. `rhythm_split` was the only dissenter.

`rhythm_split.beat_length` now **delegates to `theory.metre.beat_length`** rather than restating
its formula (A007, L017): removing the private predicate but recomputing `Fraction(3 if compound
else 1, den)` locally would have left the same decision in two homes, which is the fault this
finding is about. The module keeps only its own A003 refusal for a metre with no split table.

3/8's split rows follow as 3/4's halved, the way 3/2's are already 3/4's doubled: a quarter kept
whole on beats 1–2, and — attacked only — the quarter syncopating from beat 2 to the barline.

### The corpus was asked first and cannot decide it

Over J. S. Bach's movements notated 3/8 in `canonical.db` (`vNoteStrict` joined to `vMovement`,
notes with a `Duration`): **116,406 of 127,047 last at most an eighth (0.916)**, against a true
compound 6/8's **71,668 of 79,320 (0.904)** — the same profile to within a percentage point over
67 and 53 movements. Note length does not separate 3/8 from a compound metre. The convention does,
and that is what the ruling asked for. (An earlier draft of this change printed 116,410 and two
"spans the whole bar or more" figures that do not reproduce against the DB; they are dropped.)

### What the ruling did NOT reach, deliberately

`theory.tempo_notation.metronome_unit` carries the *same* `den == 8 and num % 3 == 0` test and so
groups 3/8 with the compound metres — and that is **correct and must not be unified**. It answers
the FELT beat: 3/8 is conducted one-in-a-bar (the BWV 935/938 manner), a reading the operator's ear
set twice (Andante dotted-quarter 56 "brisk", 2026-08-25; the 6/8 / 9/8 "half speed" refusal that
re-anchored every compound metre on 3/8's pace, 2026-09-17). `planner.tempo` dispatches its density
span on it and two test modules pin 3/8 as that anchor. The two layers disagree about 3/8 because
they are not asking the same question, and `metronome_unit` now says so in its own docstring.

### Beaming moves, and the first draft of this change said it did not

`output.beam_units` takes its beat from `rhythm_split`, and `_joins` lets a beam bridge an internal
rest only *within one beat*. So the beat change narrows 3/8's rest-bridge from the whole bar to one
eighth. The beam TABLES are untouched — one primary group from the barline, no within-bar sixteenth
break — so a 3/8 bar still beams as one group. This is 3/4's behaviour halved; 3/4 has the same
single primary group and a quarter-beat bridge. `notation_output.md` §7 states it, and
`tests/notation_stems_beams_test.py::Check38BeamsAsSimpleTriple` pins both sides (the contiguous run
still beams across the bar; the rest crossing the eighth no longer beams — the reject fixture, which
passes under the retired compound reading).

### Cross-check — the notes do not move, only their spelling

`prelude --home-key Bb --seed 1` is a **3/8** piece, the one live-genre seed that exercises the
changed metre. Composed on this branch: 29 bars, 252 notes, **0 errors**, 2 warnings — and its
`.note` is **byte-identical** (md5) to the same seed composed on the merge-base engine, because
`rhythm_split` is imported only by `src/output/*`. With the sounding surface thus held fixed, the
engraved `.ly` changes exactly as predicted:

| 3/8 engraved value | before | after |
|---|---|---|
| dotted eighth (hides the 2nd/3rd eighth) | 5 | **0** |
| ties | 3 | **8** |
| quarter on beats 1–2 | 10 | 10 |
| whole-bar dotted quarter | 3 | 3 |

`toccata_prelude --seed 1` (the genre whose data file this edits) composes 4/4 — 3/8 still excluded
— 29 bars, 543 notes, 0 errors, 1 warning. No dance was composed. Bob was not consulted: the
sounding surface is unchanged, so there is nothing perceptual to judge.

### Also corrected, because they stated the refuted premise

`theory.metre.is_compound_metre`'s own docstring called 3/8 "a single beat" while returning False
for it, and `docs/Tier6_Reference/cadences.md` §7 listed 3/8 under "(compound)".
