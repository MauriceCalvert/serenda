---
id: 487
slug: cello-1009-model-refuses-under-the-bass-clock
severity: high
disposition: implemented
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

## Resolution (2026-09-19)

Two faults, not one, which is why the four earlier attempts all died in the same place. Design and
measurement: `docs/Tier3_Design/cello_prelude.md` S14.7.

**1. The close refusal was not the rate.** `solo_line_cell_chain._final` requires the piece's last cell
to END on its bar's anchor, and the clock is exclusive, so a piece whose last figure window fell off the
clock forbade its own final note and the backward pass died one cell earlier. 1009 draws two windows a
bar at 0.617, so its last window stayed off the clock 38% of the time. `solo_line_line.clock` now carries
the piece's last figure window unconditionally, exactly as it carries a bar's first -- the piece's last
note IS a strike. It is not additionally pinned open. **Every earlier attempt to lower the rate made this
likelier, which is why they all refused in the close: the contradiction had to go first.**

**2. The count, once the close was fixed.** `restated` was replaced by the model's own
`clock.strikes_free`, clamped to the bar's window count, carrying the bar's FIRST windows. The pedal
branch is untouched (exact, pinned open) and `clock.strikes_pedal` is now READ as the assertion that
exactness is the measured mode -- 2 of 2 windows on 1007, 3 of 3 on 1009.

`strands.yaml`'s `figure_level.bass.strikes_per_window` says a bass sounds in 0.95-1.00 of every figure
window, which appears to contradict `strikes_per_bar`. It does not: that table counts each window's OWN
bass, which MOVES inside a free bar, while `strikes_per_bar` counts the bar's one planned ANCHOR. This
model plans one anchor per bar, so `strikes_per_bar` is its quantity and `restated` never could be.

Measured (composed `.note` against the trace's own anchors):

| | 1007, seed 1002 | 1009, seed 1001 | Bach |
|---|---|---|---|
| strikes per bar, free | 2.06 -> **1.78** | 2.62 -> **1.75** | 2.0 / 1.538 |
| strikes on the grid | 66% -> **69%** | 77% -> **81%** | -- |
| commonest gap | the half bar, both | the beat, both | -- |

Over seeds 1000-1014 the refusals fall from 5 to 1 (1010, a pre-existing BASS-layer refusal) and the
error-clean seeds rise from 6 to 8. **Seed 1013 is the first error-clean piece the 1009 model has
produced.**

Two latent holes were surfaced and fixed (S14.7.7): the barred literal repeat was subtracted in two
different scalings, so a shape with exactly one realisation between two seats could be drawn and then
refused (`solo_line_cell_realise.surviving` is now the single source); and a MOVE was gated on raw mass
rather than on what the bar left it (`cell_seats` now builds the list once, gates the move and feeds the
draw).

**Still open, recorded in S14.7.8, not re-filed:** the exact pedal clock over-strikes on the 1009 model
(3.14 against Bach's 2.194) because it is pinned to the window count; drawing it too would also pull
1007's pedal below his 2.42, where exactness is the closest this clock reaches. That is an operator
ruling and an A/B of its own. The tessitura invariant (`register.yaml` `median_midi` 53-54) is still
unread: nine of the fourteen composing seeds now sit at 52-53, but 1002, 1003 and 1014 sit at 50.
