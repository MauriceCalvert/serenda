## 2026-09-25 (03:43) — cello C0 step 2: the passage-engine test harness, per genre

The passage engine's eight test files (solo_line_frame_{census,_,rules,swap}_test, solo_line_passage_{_,rules,census,
reach}_test) and both fixture modules now run once per roster genre on the engine. tests/genre_fixture.engine_genres
lists those genres (engine_field refused the moment two genres on one engine differed, so the cello's flip at commit
6 would have broken every importer at collection); each is a PassageGenre(stem, slice, walk_grammar, subdivision,
instrument, compass, open_strings, expected). Every exact number, key, pitch, seed, combination and text the tests
asserted or built a fixture from moved out of Python dicts into tests/fixtures/passage/violin_prelude.yaml, found
through the slice the genre names (M010; the stem is a pytest id only). COMBINATIONS are derived from the loaded
pools and a check asserts they equal the file's keys (a grown pool, or a dropped combination, must refuse). The
must-rejects built from one genre's values are declared kinds (fixture_a, fixture_b, minor_late, records, cycles,
fill, opening_head, pedal), each run under its declarers and each declared by at least one genre; the file's shape,
the genre-file pairing and the declarations ship their own must-rejects. Each placement row states its candidate
(the cello's gate is not all #1, S7.12). The swap twin's key a fifth lower is computed (key_planner.subdominant),
one definition for the swap and the surface census. Reach runs the union over genres. No src change. Docs:
cello_prelude_passage.md S7.10's commit-5 edit list restated by function and expectation key (the harness moved its
line-numbered sites, and adds the G3 sites that read rules.heads); violin_prelude.md S11.7 and S11.10 point at the
expectation file; tests/fixtures/passage/_readme.md.

Prediction (written before any edit, cello_prelude_passage.md S7.11 row 2) against measurement:
- screen: 10 pieces 0 bytes of .note/.mid/.trace -- measured "differing files: 0" (tree = the worktree's src); each
  .brief differs from the branch-point baseline only in walk_grammar, commit 1's residue -- measured, all ten.
- node ids: every one of set V's 447 ids exists after, modulo the genre prefix -- measured 0 lost, 246 now carry
  the violin_prelude prefix, 201 verbatim, 7 new (the harness's own checks).
- same numbers: every moved literal equals the pre-edit tests', read by ast from HEAD -- measured 64 of 64; the
  Bach opening table evaluated equal.
- set V green but the known stamp red -- measured: frame_census 95, frame 18 (11 + 7), frame_rules 18, frame_swap
  15, passage 64, passage_rules 15, passage_reach 2, passage_census 29, engines 20, walk 14, walk_inputs 13,
  repetition_pedal 28, brief_keys 12 passed; piece-free valve 29 passed 8 skipped; promotion test 73 passed, 1
  failed (check_every_cited_mine_carries_the_promoted_corpus_stamp, the known red that leaves at commit 6).
