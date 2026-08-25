---
id: 0307
slug: affect-density-never-reaches-a-mined-cell
severity: medium
disposition: wontfix
scope: src/composition_model, src/brief
rules: [L021, D003]
blocked_by: []
---

# On device_schedule the affect moves the tempo marking and nothing else: two affects, identical notes

Found while adding `--affect` (`e8290ee5`). Composing one genre and seed under two different
affects returns **the same notes**. The affect is not inert — mode and key set flow — but its
DENSITY half never reaches the surface, so the piece's character does not change where the
operator would most expect it to.

Narrower than #0306 and independent of it: this axis is half-connected, not disconnected.

## Repro

```bash
python tools/compose.py --genre prelude --home-key C --seed 1001 --out output/a
python tools/compose.py --genre prelude --home-key C --seed 1001 --affect Stolz --out output/b
```

| | affect | tempo term | bpm | bars | notes | smooth | mean_iv |
|---|---|---|---|---|---|---|---|
| a | Zaertlichkeit | Andante | 51 | 45 | 833 | 0.208 | 6.34 |
| b | Stolz | Allegro | 81 | 45 | 833 | 0.208 | 6.34 |

Every score identical; only the tempo marking moved. Both affects are MAJOR, which is what
isolates the effect — the parts of the affect that DO flow (mode, key set) had nothing to
change.

The control proving the axis is not wholly dead:

```bash
python tools/compose.py --genre prelude --seed 1001 --affect Klage --out output/c
```

Klage is minor: home `Cm`, Grave, 22 bpm, **868 notes**. Mode and key set flow and the notes
follow them.

## Root cause

An affect owns mode, key set, `notes_per_bar`, `rhythmic_archetype`, `contour` and the tempo
term. On a `device_schedule` genre with `cell_source: mined` the invariant cell is DRAWN from
the slice's mined vocabulary (`data/grammars/device_schedule/preludes_cells.yaml`), and that
draw is not conditioned on the brief's density band. So `notes_per_bar`, `rhythmic_archetype`
and `contour` are computed, carried on the resolved brief, printed in the header — and never
consulted.

D003 applies for the same reason as in #0306: the `.brief` and the header state a density and
an archetype the notes do not have.

## Impact

The operator asked for "the prelude, but proud". He gets the prelude at a different metronome
mark. Worse, the honest-looking evidence is against him: the resolved brief shows
`rhythmic_archetype: running` and a changed `notes_per_bar`, so the failure reads as taste
rather than as a disconnected wire.

This is also why the deleted `prelude_fortspinnung.yaml` looked like it carried more than it
did — its Stolz pairing bought a tempo term, not a character.

## Fix sketch

**Condition the mined cell draw on the affect's density band.** The cells carry their own
interval counts, and the vocabulary is wide enough to choose within: 46 cells for the preludes
slice, spanning 2 to 31 intervals. Filtering the draw to cells whose implied notes-per-bar
falls inside the affect's band gives the affect real purchase with **no authored numbers** —
the affect supplies the band, the mine supplies the candidates, and a piece can only ever
sound a cell the corpus attests.

This is the shape already ruled correct for the quality draw (`quality_layering.md`: draw from
a locally-complete palette rather than post-filtering), applied one layer over.

Two things it must not become:

- a fallback. If no mined cell falls inside the band, THROW naming the affect, the band and
  the slice (L021) — do not widen silently to the nearest cell, or the axis is inert again
  with extra steps.
- a hard-coded density. The band is the affect's own measured `notes_per_bar`; nothing new is
  authored.

**Interim, if the above is not taken soon:** stop printing what is not used. A header stating
`rhythmic_archetype: running` over a surface that ignored it is the D003 half, and it is
cheap to fix separately by marking the field inapplicable on this Form.

`contour` and `rhythmic_archetype` need the same question asked of them and may have different
answers; scope this to density first and measure before widening.

## Resolution

Triaged **wontfix** on 2026-08-25 in the findings-drain pass: deferred ear/design work the operator chose not to pursue now.
