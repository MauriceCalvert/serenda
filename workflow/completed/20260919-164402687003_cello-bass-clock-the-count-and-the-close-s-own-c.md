## 2026-09-19 (16:44) — Cello bass clock: the count, and the close's own contradiction (#0487)

#0487 said the 1009 cello-prelude model does not compose and that the carrying rate was the wrong
quantity, and recorded that four attempts to replace the rate all refused in the CLOSE. Both were true
and they were TWO faults, which is why fixing one never worked.

**1. The close refusal was never the rate.** `solo_line_cell_chain._final` requires the piece's last
cell to END on its bar's anchor (S8.13: the tonic at its lowest seat, 3 of 3 of the family; the
operator's "fixed sounds right"), and the clock is EXCLUSIVE, so a piece whose last figure window fell
off the clock forbade its own final note and the backward pass died one cell earlier with every state
zero. Read off seed 1001's own offers: windows 262 and 263 carried no realisation that sounds the floor,
and `_final` asks for (seat 0, floor|roof). 1009 draws two windows a bar at 0.617, so its last window
stayed off the clock 38% of the time. `clock()` now carries the piece's last figure window
unconditionally, as it carries a bar's first -- the piece's last note IS a strike. Every earlier attempt
to LOWER the rate made this likelier, which is exactly why they all died in the close.

**2. Two mined tables that appear to contradict each other.** `strands.yaml`
`figure_level.bass.strikes_per_window` says a bass sounds in 0.947-1.000 of every figure window across
all five mined preludes. `census.yaml` `bass_anchors.strikes_per_bar` says 1009 strikes its anchor ONCE
in 33 of 52 free bars, which cannot be 0.99 of three windows. They measure different pitches: the first
counts each window's OWN bass, which MOVES inside a free bar, so all three windows sound a bass and they
sound three different notes; the second counts the bar's one planned ANCHOR. This model plans one anchor
per bar, so `strikes_per_bar` is its quantity and `restated` never could be -- one share, no context
split, denominated in the figure windows inside longer chord windows.

So a free bar's carrying count is now drawn from the model's own `strikes_free`, clamped to the bar's
window count, carrying the bar's FIRST windows (the bass front-loads; the top arrives later 0.70-0.79 of
the time). The PEDAL branch is untouched -- exact, pinned open, as the operator approved it -- and
`strikes_pedal` is now READ as the assertion that exactness is its measured mode (2 of 2 on 1007, 3 of 3
on 1009). `PlanClock.restated` is gone; the YAML keeps the number as gated data.

Measured on the composed .note against the trace's own anchors:

| | 1007 seed 1002 | 1009 seed 1001 | Bach |
|---|---|---|---|
| strikes per bar, free | 2.06 -> 1.78 | 2.62 -> 1.75 | 2.0 / 1.538 |
| strikes on the grid | 66% -> 69% | 77% -> 81% | -- |
| commonest gap | the half bar | the beat | -- |

The period did not loosen: the grid share ROSE on both models and the commonest gap is still exactly the
figure window. Over seeds 1000-1014 refusals fall 5 -> 1 (1010, a pre-existing BASS-layer refusal) and
error-clean seeds rise 6 -> 8. **Seed 1013 is the first error-clean piece the 1009 model has produced.**

**Two latent holes surfaced and fixed.** The barred literal repeat was subtracted in two different
scalings -- `shape_mass - path_weight` (each already divided by the shape's total) against the realiser's
`reaching - barred` (unscaled) -- so a three-step shape, which joins two positions exactly ONE way, could
be drawn and then refused ("the chain offered an unreachable pair"). One function,
`solo_line_cell_realise.surviving`, now does the subtraction once and both sides read it. And a MOVE was
gated on raw mass rather than on what the bar left it, so a move whose every cell was the forbidden one
could be drawn and found empty; `cell_seats` now builds the list once, gates the move and feeds the draw.

**The gate: 5 red before, 5 red after, a different five.**
`check_the_moves_sit_inside_the_drawn_habits_bands[1009]` is green. `no_line_joins[1009-F]` is halved,
182 of 200 seeds -> 95, refusing where S14.7.2 says it would (the close, never the last bar). And
`check_every_bar_sounds_the_bass_it_stands_on[1009-F]` turned RED: a cell that does not sound the anchor
opens 0 steps above its root 0.183 of the time against the family's [0.236, 0.309]. That is the EXCLUSIVE
clock, not the count -- a floor-excluded cell cannot open on the root when the anchor IS the root, and
Bach's non-anchor cells do it 0.24-0.31 of the time because his bass is not exclusive. Third check to
convict the same thing S13.7 named; the same owed ruling.

**Bob, blind, one reader per piece: NOT FIT on both**, converging on the unbuilt CLOSE (S6) as fault one
on both pieces. One of his faults is ours and measured: runs of three identical adjacent semiquavers
(1002 bars 17, 22; 1013 bars 42, 72). The cells are the family's three double-repeat shapes, which Bach
wrote once each -- 3 cells in 598 -- and we draw at 1.2-1.9%. Filed #0491: `shape_matrices` normalises
each shape to its own total, so a shape whose tokens have no freedom keeps its whole mass where a leap
shape loses most of its realisations to the band. His "dropped stitch" at 1002 bar 7 is refuted: the
trace reports 0 rests and that cell drew the family's own `1.2.3|-1 -1`, whose onset grid starts at slot 1.

NOT built, deliberately: the tessitura invariant (`register.yaml` `median_midi` 53-54; nine of the
fourteen composing seeds now sit at 52-53 but 1002, 1003 and 1014 sit at 50). It moves where the whole
piece sits and would confound the A/B this change needs.

Design: `docs/Tier3_Design/cello_prelude.md` S14.7. Audition delivered to
`d:\downloads\serenda\cello_clock3` -- seed 1002 before and after (the 1007 model, his own comparison)
and seed 1013 (the 1009 model, first ever error-clean), all at --tempo 59 --target vpo.
