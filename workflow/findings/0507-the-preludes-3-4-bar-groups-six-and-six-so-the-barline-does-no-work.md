---
id: 507
slug: the-preludes-3-4-bar-groups-six-and-six-so-the-barline-does-no-work
severity: medium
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
