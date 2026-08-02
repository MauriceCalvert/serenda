## 2026-08-02 (11:31) — Close-out: 847 tree refused, null + metre decoder kept

CLOSE-OUT: the BWV 847 subdivision-tree thread was refused; two by-products kept.

Operator verdict 2026-08-02 on the preceding entry: the line of reasoning is
SHOE-HORNED to one piece. Recorded as finding 0251 (wontfix) with the three faults,
so the trap is not re-entered:

1. A tautology reported as a measurement -- a digest that asks "is a pitch held at
   bar rate" and a figure DEFINED as "hold a pitch at bar rate"; its good score was
   definitional, not evidence.
2. The generality test failed and the hypothesis was kept anyway -- 1 of 30
   movements, median tree depth 1.0. Three sibling claims that failed the same way
   WERE retired; this one was not, because a build already rested on it.
3. The only non-circular judge rejected it -- Bob, blind: "not music, a
   transposition schedule".

SALVAGED (committed at 179fc274, 24 tests):
* src/analysis/series_null.py -- the difference-shuffle null. Applies directly to
  the per-bar register trajectory #0207/#0229/#0244/#0246 wait on, where a route
  already "measured clean" and was then rejected by Bob. A FLOOR, not an oracle.
* src/analysis/io/note_metre.py + note_reader.py -- the headerless .note metre,
  recovered by inverting the writer's own bar formula and verified on every row.

BINNED: rate_bands, rate_digest, band_reduce, band_stats, band_shape, their CLI,
figuration_axis_cell and their tests. The analysis_harness.md section and the
piece/_readme.md edits were reverted.

THE ONE DURABLE RESULT, no Bach story attached: our wtc_prelude bar-head line
scores turns z +2.69 against the difference shuffle -- MORE reversing than a random
walk with its own step sizes. The weak null sees nothing (+0.46), which is the
lesson. Repro in 0251. That defect is deliberately NOT tracked by the closed
finding and needs its own if it is to be worked.

INTEGRATION NOTE: master advanced from 1d47a385 to d9835015 while this branch was
open (another session). The branch was ff'd onto it before committing, the salvaged
tests re-run green against the new base, and the finding renumbered 0248 -> 0251
because master had gained 0248-0250.

Reopening condition: an A/B audition (same piece, same seed, depth-1 against
depth-3, ranked by ear), never another measurement.
