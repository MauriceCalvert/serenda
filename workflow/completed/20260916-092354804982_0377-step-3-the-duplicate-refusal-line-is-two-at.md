## 2026-09-16 (09:23) — #0377 step 3: the duplicate refusal line is two attempts sharing a label, and the reach of the three fixes is measured

Confirmation step for #0377 under the 2026-09-15 ruling (confirm the cause, no generation fix).
Task 1 had already landed on master (93be9b3d, 739a8987): the trace names which path realised each
episode rep, 1015 and 1025 were composed, and every kadenz rep of both was realised by the COMPOUND
CARRIER -- so the re-strike is never put to the solver in a composing seed, and (v) is confirmed as
the account of the last step only.

Two things added here, neither touching generation.

1. The duplicate refusal entry, answered. `_build_rep_slice` fixes exactly two transform pairs --
the pair the planner SCHEDULED, then original/original. At 1002's refusing rep the schedule IS
original/original, so the two pairs are the same pair: both attempts ran, both declined, both
printed the same label, knots and veto text. Two attempts sharing a label, not one entry written
twice. Not deduplicated (the second run is not dead: `_leader_line` mutates the Rule-of-Three
figure history, so removing it would be a generation change). Each attempt now names its position,
via `render_refusal.transform_attempt_label`.

2. The reach of the three candidate fixes, measured off the committed 1-bar frame with the
planner's own functions. Of every re-strike on a note shorter than an eighth, ZERO are separable by
any transform -- every diminish's min_input_duration is 1/8 or 1/4, so (iv)'s duration test and
(v)'s separability test are the same set below an eighth. 136 of 500 rows carry such a re-strike
(213 re-strike at all). (a) skipping the zone and (b) folding the note both touch those 136 rows,
i.e. ~1 invention/sinfonia piece in 4 that composes today; (b) additionally breaks on 43 rows where
the fold leaves under two structural notes -- including three of the five seeds it exists to fix.
(c), exempting a re-strike the SUBJECT pins, is provably confined to pieces refused today: a leader
knot has one candidate and never a soft window, so a pinned re-strike always empties the column.
Recommended, with the R015 resolution veto in scope -- exempting HC1 alone still refuses seed 1018,
whose subject pins three equal notes.

Confirmation: duetto C 1015/1025/1002 against the same compose at the branch base. 1015 and 1025
byte-identical in .note and .mid; 1015's trace 0 changed lines, 1025's exactly the 2 loop-realised
reps, 1002's exactly the 2 decline headings. 153 targeted checks pass, validate OK, lawcheck
--new-only clean, M008 measured directly.

#0377 stays OPEN: the fix changes notes and is ear-gated.
