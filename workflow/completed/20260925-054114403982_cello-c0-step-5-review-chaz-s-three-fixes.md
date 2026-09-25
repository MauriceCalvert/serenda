## 2026-09-25 (05:41) — cello C0 step 5 review: Chaz's three fixes

Chaz reviewed commit 5 (sound with fixes) and all three are applied, no note moved:
- solo_line_passage_test's opening-class check no longer passes vacuously for a metre a genre does not draw: the
  must-rejects (1007/1 bar 1, 1010/1 bar 1) must fail on more than condition 5, the length (_LENGTH).
- solo_line_frame_rules_test gains the must-reject for G3's per-metre head-figure agreement (a drawn head length with
  no figure refuses with "a head figure for every drawn head length of every metre").
- cello_prelude_passage.md's gate set V names _quality_test and _frame_values_test.
