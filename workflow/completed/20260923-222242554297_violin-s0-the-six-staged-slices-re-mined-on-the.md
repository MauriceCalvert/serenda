## 2026-09-23 (22:22) — violin S0: the six staged slices re-mined on the committed-source corpus

The six staged pipeline slices -- canon2v 11, duetti 4, inventions 15, motion_preludes 20,
preludes 96->95, sinfonias 15 -- re-mined by tools\analyse.cmd phases 1-12 with each
provenance.json's own query, against the Stage-0 build of the previous commit, not rebuilt after
(stamp decorate/inputs@1.1.0/load/pin/quantise/select @2026-09-23T20:46:15; file sha256
36b7992a...). canon2v stops at phase 10b ("2 ground devices"), as staged. data/mined/_readme.md
records the re-mine, the id map and what stays behind.

Id map (read-only, both DBs, joined on (tFile.path, ordinal)): 1,902 of 1,976 old movements,
0 preferred flips, 0 work changes; monotone in six shifts -- old 1-367 +73, 410-750 +31, 759-762
+23, 768-769 +18, 776-958 +12, 972-1976 -1; the 74 unmatched are the superseded played BWV
1001-1012 files. Actuators: 8,031 mapped. Used to verify, never to repoint.

Predicted (written before the mine; the aggregates as exact files)
- canon2v, duetti, inventions, motion_preludes, sinfonias: every per-movement file is its old
  counterpart with only printed ids changed (header movement ids; actuator ids in piece/ STREAMS,
  LANDMARKS and the opening's track column; "n" in payload/feats). gesture_grammar.yaml,
  grammar.json and figure_recipes* byte-identical; grammars/<slice>.yaml and cell_vocabulary.yaml
  move by stamp and member ids only; run.json by timings, paths, stamps and layer counts.
- preludes: 1006/1 (old 770) leaves (Q7): 95 members, features.json 92->91 rows (num renumbers
  after it), grammars/preludes.yaml start D.solo 20->19 and seven transition counts -1 with
  span_bars unchanged, figure coverage 16,104->15,817 cells, cell_vocabulary 21->20, the args.json
  sample re-seats (1006/1 and BWV 810/1 out, BWV 833/1 and 924a/1 in); gesture_grammar.yaml
  unchanged (its region is two-actuator movements; 1006/1 had four).

Seen: all of it. Every per-movement file of the 100 kept movements equals its old counterpart
under the map (re-checked independently from both DBs and git HEAD); 1006/1's eight files are
gone; every predicted aggregate equals its predicted file byte for byte; no side file touched.
Seen, not predicted: in 9 piece/ files (duetti 1, inventions 2, sinfonias 6) a STREAMS line has
one pad space fewer where an actuator id gained a digit -- piece_digest._stream_lines pads the id
to a fixed width; whitespace only, no content moved.

Composition reads one re-mined file live, inventions/figure_recipes.yaml, byte-identical: no
composed note moves.

Left on their own stamps, deliberately (the readme lists them): every side file in the six
folders (the preludes ones still count 1006/1; interior_cadence.yaml and
preludes/prelude_journey.yaml are read at compose time), the live-read tables
(motion_preludes break_grammar and prelude_journey, _corpus chord_quality and half_bar_clock,
data/cadences/bach_finals.json), both register_frame.yaml (RQ14, never touched), cello_preludes/
with its promoted models and grammar, the nvoice/ provenance lists, the *_result.json and dossiers,
sinfonias/weave_grammar.yaml and data/grammars/ (preludes_cells.yaml still holds 1006/1's cell).
Until the swap (violin_prelude.md S5.7), main's corpus is the 2026-09-21 build and stamp-gated
slice readers there refuse these six stamps.

Decided under the operator's delegation (2026-09-23): the re-mine scope above (S5.6).

Tests (the ones that read the re-mined slices): prelude_cell_pool_test, dossier_citation_test,
gesture_compose_test -- 29 passed, 1 failed:
check_every_pool_cell_is_a_row_of_the_staged_slice_vocabulary, red on master before this commit
(workflow/todo.md; the promoted motion_preludes_cells.yaml dates from 2026-08-03 and 30 of its 37
cells are absent from the staged vocabulary). motion_preludes/cell_vocabulary.yaml moves here by
its stamp line only, so that failure is unchanged.
