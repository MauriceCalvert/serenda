## 2026-09-20 (19:22) — 0507 measured -- a figure cell is drawn without ever consulting the metre it was written in

Bob refused a 3/4 prelude this morning with a specific claim: the twelve-semiquaver cell is built
in two mirrored halves of six, so the ear hears compound duple while the barline insists on three,
and beat 2 is unarticulated in fourteen of twenty-three bars. I filed it as #0507 on two pieces.
It is a four-line mechanism, and the number is worse than 3/4.

`_draw_mined_cell` admits the first shuffled cell that passes `_fits_metre(cell,
bar_length(brief.metre))` and `_interesting`. Every pool row RECORDS its `source.metre` -- the
palette asserts the key is present -- and the draw never consults it. `_fits_metre` asks only that
the cell DIVIDE the bar, so a cell whose span is half the bar tiles TWICE and the piece's real
period becomes the cell's, not the metre's.

Over the 37 cells of motion_preludes, the cells each metre can draw, by the metre they were MINED in:

  3/8  6 drawable, 6 its own
  4/4  15 drawable, 12 its own (2/2 x2, 2/4 x1)
  3/4  17 drawable, 9 its own  -- 3/8 x6, 6/8 x2
  2/2  15 drawable, 2 its own  -- 4/4 x12
  2/4  5 drawable, 1 its own   -- 4/4 x4
  6/8  17 drawable, 2 its own  -- 3/4 x9, 3/8 x6
  9/8  7 drawable, 1 its own   -- 3/8 x6

A 3/8 cell laid twice into a 3/4 bar IS Bob's 6+6: a compound-duple cell in a simple-triple
container, with its own boundary at the half-bar where 3/4 has no beat. That is his "beat 2 receives
no articulation of any kind" stated mechanically.

And 3/4 is not the worst case, which is why I raised the finding to high: 6/8 draws 15 of its 17
cells from a metre it was not written in, and 9/8 draws 6 of 7 from 3/8. Only 3/8 and 4/4 are mostly
served by their own material.

`device_schedule_metre_palette.mined_metres` has the same hole one level up -- `drawable = {m for m
in attested if any(_fits_metre(c, bar_length(m)) and _interesting(c) for _m, c in pool)}` iterates
the whole pool and DISCARDS each cell's source metre `_m`. A metre is offered because some cell fits
its bar length, not because Bach wrote a figure in it.

I did not fix it: every route changes what the genres can compose. Drawing only same-metre cells is
honest and guts the palette (6/8 down to 2 cells, 9/8 to one); admitting a shorter cell only where
its tiling AGREES with the beat grouping is the musically right rule and needs the grouping stated
per metre; re-mining the thin metres is the third. That is a ruling of the same kind #0476 made for
toccata_prelude's 3/8, and it is yours.

One correction to my own first reading, recorded so it is not repeated: `data/mined/motion_preludes/
cell_vocabulary.yaml` holds only 4 cells, all 4/4, and is NOT the pool the draw reads. The draw reads
`data/grammars/device_schedule/motion_preludes_cells.yaml`, 37 cells over 7 metres. I nearly filed
"3/4 is offered with no 3/4 cell", which is false.
