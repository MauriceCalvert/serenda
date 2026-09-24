## 2026-09-24 (04:27) — S1.0 C25: seven pitch tables re-typed in tools read their one home (pre-existing L002 failure)

S1.0 C25 -- a pre-existing failure surfaced at the C24 gate, fixed: seven pitch tables re-typed in tools now read their one home. No src change; nothing composes differently.

WHAT: `tests/pitch_table_single_home_test` (L002: each pitch-name / note-letter table is written once, in common/constants_notation.py) failed on master. Seven literal copies in tools written since the table's consolidation -- tools/corpus/solo_strings_audit.py (NATURAL_PC), tools/corpus/solo_strings_audit_names.py (PITCH_CLASS_NAMES), tools/mine_cello_prelude_register.py (NATURAL_PC and PITCH_CLASS_NAMES), tools/probe_bar_repeats.py and tools/probe_sequence_joint_register.py (NATURAL_PC), tools/probe_pivot_slot.py (PITCH_CLASS_NAMES), tools/probe_sequence_line_step.py (NOTE_LETTERS, the joined string) -- each now imports the table from common.constants, keeping its module-private name as an alias (a derivation, not a literal, which is the single-home pattern). Root cause: code drift in tools, not a stale test.

Surfaced because C22's import-based test selection missed a source-scanning test (register_wiring_test), so C24's gate ran every source-scanning test over the tree. The other pre-existing failure it found -- tests/prelude_cell_pool_test: the LIVE prelude figure pool (motion_preludes_cells.yaml, 37 cells promoted 2026-09-16 from a 46-cell preludes vocabulary) no longer matches its re-mined source (20 cells; 30 of the pool's 37 are not rows of it) -- is left on the outstanding list: re-promoting the pool changes every prelude's figure draw, against the 2026-08-19 pool-size ruling, an ear-gated decision for the operator.

A correction to C24's log: its Tests line says the pooled R3 line read +10; the fixture's pooled median is 56, delta +4 (the test's own docstring and the review note in that entry say so).

Tests: pitch_table_single_home_test (4) green; the tools' own tests (corpus_solo_strings_audit, corpus_solo_strings_commit, episode_transposition, probe_pivot_slot): 49 passed, 6 skipped. Every edited tool imports cleanly.
