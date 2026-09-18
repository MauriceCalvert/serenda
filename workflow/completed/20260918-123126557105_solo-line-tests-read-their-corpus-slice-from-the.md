## 2026-09-18 (12:31) — Solo-line tests read their corpus slice from the genre roster (M010)

The solo-line stage tests named the slice `cello_prelude` literally (tests/solo_line_test.py, solo_line_plan_test.py, the S3d fixtures, and the walk/bass rules tests) -- the same string as the genre, which M010 forbids in code and tests. tests/genre_fixture.py gains `plan_slice(form=...)`: the one `plan_models:` the roster's genres on a Form name, refusing when a Form has two (the test must then be parameterised). tests/solo_line_fixtures.MODELS reads it and every engine-facing solo-line test imports MODELS; the path-refusal fixture builds its invalid path from it. The S0 analysis tests (grammar/model re-derivation) keep their corpus-slice path: they test the promoted data directory itself, not the engine.

112 targeted tests green; lawcheck clean. No engine or data change.
