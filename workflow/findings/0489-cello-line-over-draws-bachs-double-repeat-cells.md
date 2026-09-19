---
id: 489
slug: cello-line-over-draws-bachs-double-repeat-cells
severity: medium
disposition: open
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
