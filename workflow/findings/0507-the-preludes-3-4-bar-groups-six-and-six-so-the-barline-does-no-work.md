---
id: 507
slug: the-preludes-3-4-bar-groups-six-and-six-so-the-barline-does-no-work
severity: high
disposition: open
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
