---
id: 0245
slug: one-spun-cell-in-208-does-not-return-to-its-axis
severity: medium
disposition: open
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
