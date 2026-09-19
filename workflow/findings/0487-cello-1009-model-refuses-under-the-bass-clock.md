---
id: 487
slug: cello-1009-model-refuses-under-the-bass-clock
severity: high
disposition: open
scope: composition_model/solo_line
rules: []
blocked_by: []
---

# The 1009 cello-prelude model does not compose under the bass clock

S3f (`docs/Tier3_Design/cello_prelude.md` S14) gave the bass anchor a CLOCK: it sounds at the head of a
figure window and nowhere else. The 1007 model composes clean under it and the operator approved the
result by ear. **The 1009 model refuses outright** -- `compose --genre cello_prelude --seed 1001` dies in
its last bar with *"no line leaves window 262 (bar 88) for the one after it"*.

## Root

The number of figure windows that carry the anchor is drawn from the model's `clock.restated`, and that is
the wrong quantity. `restated` is `strands.yaml`'s `same_bass_pitch_share`, whose denominator is the figure
windows inside LONGER chord windows -- not "every window after the first", which is how the draw reads it.
It yields 1.79 strikes a bar on 1007 where Bach makes 2.17, and **2.23 on 1009 where he makes 1.86**.

1009's figure window is ONE CELL wide (its beat), so 2.23 puts the bass in more than two of every three
cells and leaves the upper strand no cell of its own -- and with the clock exclusive, the cells that must
stay off the anchor cannot also carry the roof.

## The measurement that fixes it, already promoted and unread

`census.yaml` `preludes.<part>.bass_anchors.strikes_per_bar`, mined at S3f and split by context because a
pedal bar and a free bar are different habits:

| | free | pedal |
|---|---|---|
| BWV 1007 | 1x10, 2x6, 4x1, 10x1 | 2x14, 1x6, 3x1, 6x1, 7x1, 8x1 |
| BWV 1009 | **1x33**, 2x10, 3x9 | **3x18**, 1x11, 2x7 |

1009 strikes its anchor ONCE in 33 of its 52 free bars. Both histograms are promoted into the model files
as `clock.strikes_free` / `clock.strikes_pedal`, verbatim and gated by `cello_prelude_model_test.py`, and
nothing reads them.

## What was tried and did not work

Four attempts to draw the count from that histogram all refused in the CLOSE region -- first on every seed
of both models, then still on every seed after pedal bars were exempted, and again after the final window
was forced to carry (the piece ends ON its anchor, so a clock that forbids the floor there contradicts the
close). The cause was not isolated. The wrong rate is kept knowingly because it is what the operator's
approved audio was drawn with.

## Where to start

The close region is where every attempt died, so read `solo_line_line._floors` against the close's own
bars first -- not the draw. The interaction to understand is the exclusive floor (a cell outside a carrying
window may not sound the anchor) against `solo_line_cell_chain._final` (the piece's last cell must END on
the anchor) and against the roof requirement at the bar line.
