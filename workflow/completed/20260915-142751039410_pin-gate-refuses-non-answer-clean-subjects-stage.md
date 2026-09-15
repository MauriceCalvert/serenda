## 2026-09-15 (14:27) — Pin gate refuses non-answer-clean subjects; stage-D 1-bar library promoted

Crash: `compose --genre invention --seed 1 --subject prize_Am_24_01` threw deep in exordium_recipe_material
("pair is NOT answer_clean ... re-sweep the frame"). Root: subject_source_dcp_select._select_row returned a
PINNED row before the answer-clean gate that the seeded draw applies, and every committed frame predates
stage D (no answer_clean stamp; 287/982 non-clean rows on the old 1-bar frame). The recipe message blamed
the sweep, which was not the cause.

Fix (worktree s/stage-d-library): _select_row now applies answer-cleanliness to a pinned row when the
exposition uses counter_subject_with_answer -- refused AT SELECTION with the cause and the fix named. The
other pool filters stay pin-bypassed (register arch ruling). Recipe message + comment, both source
docstrings, the second-entry test docstring and the compose --subject help corrected. Tests: 2 new
(pinned non-clean row refused under standard_exposition; same pin deploys under stretto_exposition);
39 targeted green; validate OK; M008 module 49/80, _select_row 28/30.

Library: the operator's 500-seed 4/4 1-bar sweep promoted into the branch (398,600 pairs, 2,216 grail;
all 2,716 manifest rows answer_clean True, 0 False). Every stem renamed (prize_Am_24_01 is gone); 3,920
old demo files replaced. data/counterpoint/subjects/_readme.md table + subject_dcp_layered docstrings updated.

Confirm (one pass, as predicted): the old pin is refused "not in committed frame"; invention G/1 34 bars
0 errors 1 warning; duetto G/1 47 bars 0 errors 2 warnings; all three weaver anchors compose 0 errors on
current code, and prize_C_1010_13 (tonal, unstamped -> recomputed by the pin gate) is byte-identical
.note/.mid main vs worktree.

Bob (blind, invention G/1): NOT fit -- no cadence bars 1-32, the inversion entries (bars 9/18/21/27) rub
by step against the countersubject, unprepared major 7ths (bars 11, 22), the bar-33 close lands on a weak
quaver. Chaz: the OLD-library invention seed 1 has the identical plan (same journey, 12 entries, same
treatments at the same bars, 1 cadence) and 8 warnings at the same inversion entries, so none of it
traces to this change. No interior cadence = planner.harmonic_planner_seam elided pivots (operator rulings
2026-07-08 / 2026-08-14). Inversion clash = entry_renderer_treatments._emit_inversion plays cs1, certified
only against the UPRIGHT subject, under the melodically inverted subject; the realisation gate keeps the
least-faulty anchor and E010 counts errors only. Filed #0368.

HELD for the operator: re-layering the 3-voice sinfonia frame. None of the three weaver anchor subjects
(prize_Am_1013_08, prize_C_1010_13, prize_C_1022_24) exists in the new 1-bar library, so a re-layer
DELETES the approved anchors rather than renaming them.
