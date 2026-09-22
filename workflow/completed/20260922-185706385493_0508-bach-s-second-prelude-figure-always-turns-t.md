## 2026-09-22 (18:57) — #0508: Bach's second prelude figure ALWAYS turns the contour over, and changes the rhythm in 14 of 21

The ruled corpus question of #0508 (operator 2026-09-22) is answered over the staged `preludes`
slice, on the 2026-09-21 corpus. The disposition does NOT move.

ANSWER. Contour is the only axis Bach moves every time -- 21 of 21 -- and it is necessary, not
sufficient: he also changes the rhythm in 14 of 21, of which 9 of 21 are a real note-VALUE change
rather than the same values counted over a longer statement, and he NEVER changes the rhythm while
keeping the contour (0 of 21, at every floor).

n = 21 of the slice's 96 movements have a first figure (rank-1 bar-shape stated in >= 8 distinct
bars, the vocabulary's own admission). Second figure reported at three bar floors so the answer is
not a floor's artefact:

  floor 1 (n=21): contour 21, rhythm 14, net of period 9, note count 13, contour-only 7,
                  rhythm-only 0, modal value 5
  floor 4 (n=17): contour 17, rhythm 11, net 6, note count 10, contour-only 6, rhythm-only 0
  floor 8 (n=7):  contour  7, rhythm  3, net 2, note count  3, contour-only 4, rhythm-only 0

The axes are NESTED, not alternatives: two bar-shapes agreeing on both contour and rhythm are ONE
bucket, so the joint distribution has three cells and note_count is a sub-count of rhythm.

THE LIVE GATE WOULD REFUSE 4 OF BACH'S 21. `companion_admits`'s prefix test
(`_contour(cell)[:n] != _contour(head)[:n]`) reads FALSE for BWV 807, 872, 926 and 996 --
contour_differs_over_overlap is 17/21. Three of the four are the PERIOD case, where the second
figure opens with the first figure's own contour and continues.

THE FLOOR CUTS AGAINST THE RHYTHM. The more the second figure tiles, the less often its rhythm
differs: 14/21 at floor 1 falls to 3/7 at floor 8, and contour-only rises from 7/21 to 4/7. n=7 is
small; stated so it is not discovered later as a refutation.

INSTRUMENT. `cell_bar_shapes.py` (the bar-cell read, MOVED out of `extract_cell_vocab`, which fell
from 132 statements to 56 -- under the M008 cap for the first time), `figure_inventory.py` (the
ranking + the three axes), `tools/mine_figure_inventory.py`, and
`tests/analysis/figure_inventory_test.py` (10 checks, every one a reject fixture). Artefact:
`data/mined/preludes/figure_inventory.yaml`. Rank 1 is PROVED to be the committed cell: every run
re-emits the whole of `cell_vocabulary.yaml` from the rows it measured and refuses to write unless
the text is byte-identical. It is.

SURPRISES, stated as such. (i) rhythm-only is categorically zero, so "a second RHYTHM" survives
only in its joint form with a contour change. (ii) Re-promoting the figure pool from today's
vocabulary yields 8 cells against the live pool's 37, and BWV 922's `(-7, 7, -7)` -- this finding's
own head cell -- is not among them, because the soprano-only ruling is what admitted that left-hand
broken octave. Already carried in `workflow/todo.md` under "THE PRELUDE FIGURE POOL IS 81% STALE";
what is new is the 8 and the 922.

Prediction bands were written before the run. Every number landed inside them except
contour_differs_over_overlap, predicted 18-21 and measured 17 -- one below, in the direction that
makes the live gate look worse.

Gates: lawcheck by explicit path, EXIT 0. Targeted band 38 passed, 1 failed --
`tests/prelude_cell_pool_test.py::check_every_pool_cell_is_a_row_of_the_staged_slice_vocabulary`,
which is the UNREGISTERED red already recorded on master (red since 924f55268, 2026-09-21) and
reads two committed YAML files this branch does not touch. No compose: this is a corpus question.
