---
id: 0245
slug: one-spun-cell-in-208-does-not-return-to-its-axis
severity: medium
disposition: implemented
scope: src/figuration/figuration_spun_cell.py, src/figuration/figuration_spun_bar.py, src/figuration/figuration_spun_seat.py
rules: [D006, R015]
blocked_by: []
---

# Exactly one spun cell in 208 is malformed, in the FIRST generated bar, and it makes a cross-relation

## Repro

```
python tools/analysis/pin_prelude_cli.py --corpus <canonical.db> --movement 1564 \
    --key Cm --seed 42 --bars 32 --family spun_dialogue --out out.note
```

The pinned cell is a neighbour figure: leave a pitch, step away, return to **the same
pitch**. Every four-semiquaver group in the piece realises that shape `[X, Y, Y-1, Y]` --
except two, and they are adjacent, in bar 3, the first bar the engine generates after the
pinned material stops:

```
bar 3 beat 1   D5   F4   D#4  F4     correct -- returns to F4
bar 3 beat 2   D4   F4   D#4  F4     correct
bar 3 beat 3   G5   A#4  A4   B4     WRONG -- departs A#4, returns to B4
bar 3 beat 4   G4   A#4  A4   B4     WRONG -- same malformation
```

The return note is a semitone **above** its departure instead of equal to it. A♯4 and B♮4
therefore sound inside one four-note group over an E♭ bass, and the B♮ resolves nowhere:
bar 4 opens on G5.

Independently found, blind, by all three evaluators reading only the notes. One counted
it: *"three distinct pitches, not the [X, X-1, X] neighbour shape used in the other 207
cells... the only malformed cell in the file"*. Another named the harmonic consequence:
*"a cross-relation between the raised and lowered sixth/seventh inside one hand"*.

## Why it matters more than one bar

D006 says motifs must be asymmetric, but the identity of a neighbour figure is that it
comes back. A cell that departs and does not return is not a variant of the figure -- it
is a different figure, stated once, at the exact moment the listener is deciding what the
piece's material is. Bar 3 is the worst possible bar for it.

Under R015 the B♮ is also a dissonance left by leap: approached by step from A4, quit by a
descending fourth into G4 at beat 4, and by a fifth into G5 across the barline.

## What is NOT the cause

Not the pin: the pinned cell is diatonic and well-formed
(`(-5, -1, +1, -2, +2, -1, +1)`, verified in the tool's own output line), and the 206
correct realisations come from the same cell. The malformation is introduced when the cell
is seated, so it is a realisation fault, not a material one.

Not the mode: C natural minor holds neither A♮ nor B♮, so both notes in the malformed group
are chromatic. A raised 6/7 is licit under L007 only where the grid declares a functioning
dominant, and the bass here is E♭ -- the mediant, not a dominant.

## Open question the fix must answer

Whether the cell is being seated against a chord whose tones cannot carry the neighbour
shape (in which case fix upstream by co-selecting cell and harmony, D004), or whether the
seat is snapping individual notes to chord tones (which vocabulary.md S7 forbids outright:
"**Never** reshape or snap individual notes to chord tones -- that destroys the theme").
The second would be the more serious answer and is the one to rule out first.

## Diagnosed 2026-08-01 -- it is the SPELLER, and the answer is neither option this finding offers

Reproduced on the rebuilt corpus. The malformed groups are in bar 3 of voice 0, exactly as
filed, and the mechanism is now traced rather than guessed.

### The cell is well-formed in diatonic positions; the damage happens after

The pinned cell is `(-5, -1, +1, -2, +2, -1, +1)`, so one 8-note statement walks the positions

    p1 = a      p2 = a-5    p3 = a-6    p4 = a-5
    p5 = a-7    p6 = a-5    p7 = a-6    p8 = a-5

**p2, p4, p6 and p8 are the SAME diatonic position.** The neighbour figure returns by
construction; `spin_bar_figure` tiles it faithfully, and its chord-tone snap is not implicated
-- `snap_strong` touches only notes at least an eighth long on a strong beat, and these are
running sixteenths.

Measured on the emitted file, bar 3, voice 0:

    beat 1   74  65  63  65      p2 == p4  (both 65)      correct
    beat 3   79  70  69  71      p2 = 70, p4 = 71         WRONG
    beat 4   67  70  69  71      p6 = 70, p8 = 71         WRONG

One diatonic position, two pitches, inside one statement. Nothing in the cell path can do that.

### The mechanism: `grid_harmony_spelling.spell_line`, doing exactly what it is written to do

Its docstring states both passes:

> Pass 1, chord raises: a natural pc listed in the slot's `raised_natural_pcs` is raised one
> semitone, EXCEPT when the line falls away from it by step.
> Pass 2, ascending submediant: a natural 6th stepping up into a raised leading tone is raised
> too, removing the augmented second pass 1 would otherwise create.

In C minor the position a-5 is degree 7. At p2 the line falls away by step (B-flat to A-flat),
so pass 1 spares it: 70. At p4 it does not, so pass 1 raises it: 71. Pass 2 then raises the
6th between them to avoid the augmented second it just created: A-flat 68 becomes A-natural 69.

So both "chromatic" notes the finding names are produced by a rule working correctly, and the
raised 6/7 is licit by its own lights -- the slot does carry a raised natural pc. The finding's
observation that the bass is E-flat and not a dominant is about the CHORD; the raise comes from
the slot's `raised_natural_pcs`, not from the bass.

### Why it is a defect anyway: a layer conflict, not a bad rule

`spell_line` is a melodic convention applied at LINE scope, and it says so: "the melodic-minor
convention needs neighbours". A spun cell is not a line. Its identity is that it LEAVES a pitch
and COMES BACK to it, and a rule that inflects individual notes by their local contour cannot
see that the note it is raising is the axis the figure must return to.

This is the same principle vocabulary.md S7 states for seating, one layer over:

> **Never** reshape or snap individual notes to chord tones -- that destroys the theme.

S7 names snapping because the speller was not in view when it was written. Chromatic
re-spelling of individual cell notes destroys the theme by the identical mechanism, and the
measurement above is the proof: 207 of 208 cells return, and the one that does not was
re-spelled rather than re-shaped.

### So the finding's open question is answered, and both its candidates are wrong

* NOT the seat snapping notes to chord tones (`snap_strong` cannot reach a sixteenth);
* NOT the cell seated against a chord whose tones cannot carry it (the cell seats fine and the
  positions are exactly right).

It is the speller inflecting two notes of an invariant motif independently of each other.

### A second, narrower defect the same trace exposes

Pass 1's exception is "the line falls away from it by step". At p4 the line leaves the raised
leading tone by a DESCENDING FOURTH into p5, and at p8 by a fifth across the bar line. A
leading tone quit by leap resolves nowhere -- which is precisely the R015 fault this finding
reports -- so the exception's shape ("does not descend by step") admits exactly the case that
is hardest to defend. The principled form is "is not resolved UP by step", which is narrower
and strictly more conservative.

### What it needs, and why it is not landed here

Two candidate fixes, and both move notes:

1. **Spell the cell as a unit.** Every occurrence of one diatonic position within a statement
   takes one spelling. Faithful to the motif; it can leave an augmented second or a false
   relation that pass 2 and `spell_lines`' cross-voice suppression exist to prevent.
2. **Tighten pass 1's exception** to "not resolved up by step", which removes this instance
   and every leading tone quit by leap.

Both are generation changes and neither can be judged by the checker -- an unraised B-flat
here is as legal as a raised B-natural, so the fault count does not move and only the ear can
say which is music. Left OPEN for that ruling, with the mechanism now settled so the decision
is between two named rules rather than an investigation.

## Resolution


The malformed cell is gone: 108 four-semiquaver groups across the pin repro's
spun region, 0 that fail to return to their axis. The finding reported 2 of 208,
and bar 3 -- the bar it names, the first the engine generates -- now reads
[79, 70, 69, 70] and [67, 70, 69, 70], exactly the [X, Y, Y-1, Y] neighbour shape
it says the other 206 realise.

ROOT CAUSE, and it is neither of the two candidates the finding offers. Not the
seat snapping to chord tones (snap_strong reaches only notes an eighth or longer
on a strong beat; these are sixteenths), and not a cell seated against an
incompatible chord -- the diatonic positions are exactly right, and p2, p4, p6 and
p8 of a statement are the SAME position by construction.

It is grid_harmony_spelling. spell_line spares the raise where the line falls away
by step and applies it where it does not, so two occurrences of ONE diatonic
position came out a semitone apart -- and spell_lines, whose whole job is "one
mode per slot, no simultaneous or near false relations", was skipping the line
being spelled:

    for lj, (mj, _oj) in enumerate(lines):
        if lj == li:
            continue          # <- the defect

So a false relation was suppressed between two hands and PERMITTED inside one.
That is the wrong way round: a raised and a lowered form of one degree a
semiquaver apart in the same hand is the harder clash to hear away, not the
easier one. The finding's own evaluators heard it as "a cross-relation between the
raised and lowered sixth/seventh inside one hand" -- inside one hand, which is
precisely the case the skip exempted.

Removing the skip is the whole fix. It is safe by the existing predicate rather
than by a new one: the match requires the other note to be UNRAISED, so a note
can never suppress itself, and an arpeggiated dominant is untouched because there
the leading tone appears only in its raised form and there is no natural beside it
to stand.

Predicted before running, per way_of_working: bar 3's group would return to its
axis. It does. (The prediction also guessed p3 would revert to 68; it stayed at
69, correctly -- with p4 back at 70 the interval is a semitone, not an augmented
second, so _revert_augmented_seconds rightly leaves it alone. The shape [X, Y,
Y-1, Y] the finding documents is a SEMITONE neighbour, so 69 is the right answer
and the guess was wrong about the cell, not the mechanism.)

178 spelling/harmony/grid checks and 254 prelude/spun/elaboration checks green.

NOT AUDITIONED. This moves notes wherever a line previously emitted both forms of
a degree in one slot. Bob's correctness floor is met -- no new faults, and the
R015 dissonance-left-by-leap the finding reports is gone with the raise that
caused it -- but the ear has not heard it.

Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>
