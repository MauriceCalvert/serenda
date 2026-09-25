## 2026-09-25 (16:32) — C2 review fix 2: the append law against an independent reference; degree must-rejects

C2 review fix 2 on s/cello-c2. Two reviewer defects, both confirmed by mutation and fixed at source.

(1) The append-law test could never fail. It compared the committed middle pool with a toggled one, and both sides
held 1 or 2 options. CPython 3.14's choice over 1 option and over 2 options uses up the stream alike, so a middle
drawn BEFORE the head still passed all of set V. The test now compares drawn_frame with an independent reference:
a fresh random.Random(seed + _FRAME_RNG_SALT) that draws only metre, timing and head, then the middle as its next
draw, on 200 seeds per mode per genre. A new must-reject checks that a stream drawing the middle before the head
fails. violin_prelude.md S11.16 had said the old test held the law; it is corrected, and cello_prelude_passage.md
S11 says the same.

(2) The lands clause of the loader's numerals assert had no must-reject, and neither did the anchor or keeps
clauses. Its refusal did not name the field or the value. solo_line_frame_rules._sections now names the section,
the field, the record and its value. tests/solo_line_frame_rules_test.py gains
check_a_degree_not_a_numeral_refuses per genre x {anchor, lands, keeps}: an added anchors record VIII that only
the field under test names.

Mutation screen: the reviewer's swap, an inserted draw, the numeral check dropped, and each of its three clauses
dropped. Every mutant was killed. Gate fix2 vs fix1: 0 ids gone or changed; frame rules 113 -> 119, frame
43 -> 45. Violin screen: compared 24 files, 0 differ/missing. M008: solo_line_frame_rules 68. lawcheck clean,
validate OK. Details: output/c2/build/build_log.md, "Review fix 2".
