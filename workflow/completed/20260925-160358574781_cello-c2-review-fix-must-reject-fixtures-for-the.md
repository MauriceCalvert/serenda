## 2026-09-25 (16:03) — cello C2 review fix: must-reject fixtures for the new loader invariants

Review fix on s/cello-c2 (after step 4). The reviewer measured four new C2 loader invariants with no must-reject
fixture (E007): a middle option naming a section that sounds in only some drawn timings; a non-home key stating a
stray mode; an option's value not a list of roles; an empty itinerary label. `tests/solo_line_frame_rules_test.py`
gains them per genre, each matched on its refusal text, plus the halves of those clauses the review did not name:
a nested option (`[[M2]]`), a numeric label, an empty `home` label, and a `keys` block written as a bare list
(which crashed with TypeError without `_keys`'s mapping check). 97 -> 113 cases, every addition a new id; no source
changed. A mutation screen on an exported tree killed all eight mutants (each clause deleted or weakened); the
unmutated file passes 113. Violin screen 24 of 24 0 bytes; set V green at its c4 counts except the added ids;
validate OK. Evidence: output/c2/build/build_log.md (Review fix), gate/fix1, screen_fix1.log.
