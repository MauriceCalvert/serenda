## 2026-08-14 (16:29) — quality_layering Phase A - draw restricted to locally-complete palette

Landed 0c4d6f20 on master + maurice. Implements quality_layering.md Phase A: the
chord-quality draw is restricted to the DERIVED locally-complete palette
(theory/locally_complete.py), so a neighbour-blind draw can no longer stamp modal
mixture or a secondary dominant on a diatonic slot. Fixes the reported fault:
prelude seed 1000 bar-2 tonic [0,3,7] (C minor in C major) -> [0,4,7].

LC x Q3 dead-end (found in implementation, ~23/30 seeds): a two-member palette
(IV/I = {major, major7}) emptied by Q3 back+forward on "...maj7 -> IV -> V(major)".
Ruled (operator): LC/Q2 hard, Q3 soft and yields; the draw drops the Q3 vetoes
when they would empty the row, and quality_invariants._is_lc_forced exempts the
LC-forced repeat from the plan-checker (mirror of the applied-dominant exemption).

Gates: LC-rejection fixtures green; chord_not_stated 18->17 seed 1000
(non-regression); no dead-ends over a 30-seed sweep; lawcheck + validate clean.
Operator ear-gate PASSED locally on seeds 1000, 1002. Phases B and C NOT started.

Operator ear identified the standing prelude weakness, orthogonal to this change:
rhythmic monotony -- the whole piece rides one fixed-rhythm cell, developed only
by transposition (rosalia) and carrier-swap, never by reshaping the cell's
durations. Next unit = rhythmic cell-variety.
