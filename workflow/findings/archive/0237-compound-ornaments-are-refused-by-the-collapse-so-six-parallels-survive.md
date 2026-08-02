---
id: 0237
slug: compound-ornaments-are-refused-by-the-collapse-so-six-parallels-survive
severity: medium
disposition: implemented
scope: src/analysis/io/ornament_collapse.py
rules: [E007, S001]
blocked_by: []
---

# The collapse cannot name a COMPOUND ornament, so six parallels over real Bach survive

#0235's pass reduces a sub-floor group to the note it decorates. It anchors on the pitch the
group BEGINS on, which is right for every simple ornament measured -- BWV 772's `72 71 72 71`
resolving to 72, BWV 783's `69 68` mordent, BWV 778's `47 48 ...` beginning and ending on 47.

The corpus also holds COMPOUND ornaments: an approach figure (a slide / Anschlag) running into
an alternation. There the main note is one the group ARRIVES at, not one it starts from, so
the anchor is wrong and the group is refused rather than guessed at:

```
BWV 774 actuator 6615 @ 25/6   [73, 71, 69, 71, 73, 71, 73, 71, 73]   reaches 4 semitones
BWV 780 actuator 29   @ 23/2   [72, 74, 75, 74, 75, 74, 75, 74, 75, 74, 75, 74]
BWV 783 actuator 6633 @ 9/4    [69, 71, 73, 71, 73, 71, 73, ... ]     33 notes
BWV 786 actuator 6631 @ 43/4   [74, 76, 77, 76, 77]
```

Each is an approach of one or two notes followed by a two-pitch alternation. The pass leaves
them whole and reports each one (`UNCOLLAPSED ...` in the R6 driver), so the movement is never
silently half-spoken-for.

## Cost, measured

Six `parallel_perfect` errors survive that a correct naming would clear, because the trilling
voice never becomes oblique:

```
BWV 773 @ 7/2, 47/2, 51/2      BWV 780 @ 93/8      BWV 786 @ 11/4, 15
```

R6 therefore reads 10 errors over the 15 Inventions rather than the 4 that are genuinely
about the checker (#0236).

## Why it was refused rather than solved

Two candidate rules were rejected as guesses:

* **widen the reach** from a step to a third. A third is arpeggio distance -- BWV 783's
  `76 80 76 73` figure sits inside it -- so this trades six false negatives for an unknown
  number of destroyed figures, which is the over-collapse failure #0235 is built to avoid;
* **anchor on the alternating pair instead of the first pitch**, treating the leading notes as
  approach. This needs a rule for WHICH of the two alternating pitches is the written note,
  and the measured groups do not settle it: `[72, 74, 75, 74, 75 ...]` ends on 74 while
  `[69, 71, 73, 71, 73 ...]` ends on 73.

Both were reached for immediately after a failed prediction (the pass was predicted to leave
4 errors and left 10), which is exactly when `way_of_working.md` says to stop and re-analyse
rather than turn a knob.

## Resolution path (D014)

The question is musicological before it is mechanical: what does a Baroque source write over
an approach-plus-trill, and which note carries the sign? Settle that against the repertoire
-- not against the surviving error count -- then extend `ornament_collapse` with the fixtures
that pin it, including a reject fixture holding an arpeggio the widened rule must still spare.

## Resolution

All four measured compound ornaments now collapse, and the arpeggio the widened rule had to
spare is spared. 19 checks in `ornament_collapse_test.py`; 703 analysis + corpus checks green.

### The musicological question, settled

A trill or mordent is an ALTERNATION, and the sign belongs on the note the alternation is ON.
Where the whole group alternates, that is its first note -- which is the rule this pass already
applied, and every SIMPLE ornament the corpus holds is that case (BWV 772's `72 71 72 71`, BWV
783's `69 68`, BWV 778's `47 48 ...`, a lone grace note).

A compound ornament is an approach figure -- a slide, an Anschlag -- running INTO that
alternation, so its main note is one the group arrives at. Anchoring on the first pitch put the
anchor a third or a fourth away and refused the whole group. Anchoring on where the alternation
BEGINS names all four measured groups, and the answer agrees with the sources in each:

| group | alternation | written note |
|---|---|---|
| `73 71 69 71 73 71 73 71 73` | 71/73 | **71** |
| `72 74 75 74 75 74 75 ...`   | 74/75 | **74** |
| `69 71 73 71 73 71 73 ...`   | 71/73 | **71** |
| `74 76 77 76 77`             | 76/77 | **76** |

This finding rejected "anchor on the alternating pair" because the measured groups do not agree
about which pitch they END on. That is true and is the wrong question: the rule keys on which
pitch the alternation BEGINS on, which is defined for all four and reduces to today's answer
when the approach is empty.

### Why the other rejected candidate stayed rejected

Widening the reach from a step to a third was refused here for the reason this finding gives:
a third is arpeggio distance, and BWV 783's `76 80 76 73` sits inside it. `_REACH` is unchanged
at a step; what changed is the note the reach is measured FROM.
`check_a_sub_floor_arpeggio_is_still_spared` is that reject fixture.

### Strictly additive, which is what makes it safe

The alternation is consulted ONLY after the first-pitch anchor has failed, so no run this pass
used to collapse can change its answer -- the widening can only turn a refusal into a naming.
The first cut did not have that property (it keyed on the alternation unconditionally) and it
immediately regressed lone grace notes and 3-note turns into refusals: `[43]`, `[48]`,
`[66, 64]`, `[67, 69, 67]` all stopped collapsing. Caught by running the pass over the live
Inventions rather than by the unit tests, which is why that run happened before the write-up.
`check_the_first_pitch_anchor_still_wins_where_it_works` pins the guarantee.

The alternation must run at least two full cycles. Categorical rather than tuned: a figure that
does not repeat is not an alternation. `check_one_cycle_is_not_an_alternation` reaches that path
deliberately (via an out-of-reach approach) so it tests the floor rather than the anchor.

### The predicted cost was WRONG, and by a lot

This finding says six `parallel_perfect` errors survive "that a correct naming would clear".
Measured after the change: **one** did. R6 over the 15 Inventions goes 10 errors to 9.

The other five were never ornament-caused, and saying so is more useful than the number:

* **BWV 773 @ 5/2, 45/2, 49/2** -- parallel OCTAVES (79/55 to 80/56, and two more of the same
  shape). Two voices moving up a semitone in parallel octaves; no trill is involved and no
  naming could make either voice oblique.
* **BWV 786 @ 7/4, 14** -- parallel FIFTHS between structural notes.

So five of the six are findings about the notes Bach wrote, not about the reader. Whether they
are real parallels or an artefact of reading two ACTUATORS as two voices is a separate question
and belongs to a separate finding; it is not this pass's to answer.

### What is still refused, honestly

Six groups remain uncollapsed over the Inventions, and each is a shape the pass genuinely
cannot name: 2- and 3-note turns (`64 67`, `71 69 67`, `74 73 71`, `76 74 73`, `72 71 69`) with
no alternation at all, and one 34-note group whose alternation is broken at the end
(`... 52 50 49 50`). Naming any of them would be the guess this pass exists not to make.
