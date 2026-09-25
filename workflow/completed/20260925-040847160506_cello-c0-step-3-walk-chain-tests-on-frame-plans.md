## 2026-09-25 (04:08) — Cello C0 step 3: walk-chain tests on frame plans, walk_free downbeats stripped

The walk chain's own tests (tests/solo_line_walk_test.py, solo_line_quality_test.py, solo_line_walk_inputs_test.py)
now walk the passage engine's FRAME plans -- every gate placement of every passage-engine genre, through the harness
(tests/solo_line_frame_fixtures.py gains a cached gate_plans and DRAWS) -- instead of the model-file plans of
tests/solo_line_fixtures.py (1007 in C, 1009 in F), which the flip deletes. The chain is shared, so the frame's plans
exercise it (cello_prelude_passage.md S7.10, S7.11 row 3, A's D-A6). Draws run under the frame's own conditioning
(admits, guarded, plain); the refusals are built on a gate plan's own architecture with nothing conditioned (its
arrival or its dominant block made a static pedal, a device laid over it, a grammar that cannot close the home mode's
region). Retired with the model plans: the S3a per-model gate, the two device-at-bar checks, and
tests/analysis/cello_prelude_walk_rules_test.py's two Bach-grid checks (the file is deleted); its degree-numbering
check moved into the walk test. The S3b gate now pools a genre's gate plans and counts only non-plain bars.
data/grammars/bowed_prelude/walk_free.yaml: the downbeats: block and models_built_first stripped (nothing on the
compose path read them: grep before and after), the header corrected; the piece-free valve's _PER_PIECE_STILL 8 -> 7,
walk_free.yaml now held like any rule file. src: two module docstrings only (AST identical below the docstring; M008
counts unchanged, walk_rules 42, walk_anchors 61). Docs: bowed_prelude and cello_prelude readmes, cello_prelude.md
S8.11 (gate retired), cello_prelude_rules_layer.md (eight -> seven), data/genres/_readme.md (commit 1's stale
walk_grammar sentence, surfaced and fixed), the promotion test's entry count (11 -> 4; it was 12).

Prediction (written before any edit or run) against measurement:
- screen: 10 pieces 0 bytes -- measured "differing files: 0"; each .brief differs from the branch-point baseline only
  in walk_grammar (commit 1's residue) -- measured, all ten, nothing else.
- walk_free's read blocks unchanged -- measured: schema_version, reads, corpus, free_grammar, applied parse equal;
  promoted entries 12 -> 4.
- tests: walk 34 passed (predicted 34), quality 22 (22), walk_inputs 13 (13), valve 29 passed 7 skipped (29/7),
  promotion 1 failed 73 passed (the known stamp red only); the rest of set V as at commit 2: frame_census 95, frame
  18, frame_rules 18, frame_swap 15, passage 64, passage_rules 15, passage_reach 2, passage_census 29, engines 20,
  repetition_pedal 28, brief_keys 12.
- draws vary: predicted ~190-200 distinct of 200 per placement -- measured 191-198.
- S3b gate: predicted the only eligible cell major II near 0.33 -- measured 46 of 166 = 0.277, band [0.136, 0.614].
- node ids: only walk_test's parametrised ids change, the retired checks leave, the degree check arrives, and the valve
  loses check_the_per_piece_list_only_shrinks[walk_free.yaml] -- measured exactly that; walk_inputs ids unchanged.
- walk-chain functions (coverage, old four files vs new three): every one still reached -- pick; plan_spans,
  walk_grid; the five of solo_line_quality; the thirteen of solo_line_walk; ten of solo_line_walk_anchors
  (pinned_bars was never reached); the three of solo_line_walk_grammar; bar_rules, _links, _links.force. One line
  lost, as predicted: solo_line_walk_rules.py:94, the hold between a device's non-adjacent chords, which only the
  retired device-at-bar checks reached. The model readers (solo_line_plan model_*, solo_line_plan_parts) are no
  longer reached by these files; the weave's tests reach them until the flip deletes them.
