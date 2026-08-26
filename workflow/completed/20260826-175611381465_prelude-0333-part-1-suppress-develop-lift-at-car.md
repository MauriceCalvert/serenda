## 2026-08-26 (17:56) — prelude: #0333 Part 1 -- suppress develop lift at carrier-swap openings

#0333 marching-at-swap, Part 1 (plan side), ear-approved.

plan_figure_register now classifies a develop span that OPENS at a carrier swap and suppresses
_DEVELOP_HOME_LIFT for the WHOLE span (seats at the plain fig_target); its entry bar takes the
#0331 joint cost off the voice's own last-carry thread (prev_by_voice, unchanged), its
continuation bars keep the marching rule at the plain home. The lift is a within-hand register
statement and yields to continuity at a hand change -- corpus-licensed both directions
(data/mined + canonical: descend-at-swap median 0/+1, ascend -2/-3, never at the +-12 lift).

Result: Bb/15 b9->10 81->69 (+19 -> +7), whole-span suppression holds (no +12 re-seam at bar 2).
Error/warn table byte-identical across Bb 1-24; seed 4 byte-identical; state-swap path untouched
(Bb/15 b6->7 holds C5). Modest alone on the population (swap-seam vs peer close |median| 7->6);
Part 2 (peer close approaches the planned entry, realize side) is what reaches Bach's compactness.

Side-effect, operator-auditioned to .mid and ACCEPTED: the ascend suppression opens a bass-led
swap at its home instead of an octave below, raising the bass mean 1-3 st on ~6 seeds (seed 10 +3.0).

Test: figure_register_seam_test.py::check_swap_opening_develop_span_suppresses_the_lift_whole_span
(must-reject: the old lifted (76, True) at the entry). Finding 0333 stays OPEN for Part 2.
