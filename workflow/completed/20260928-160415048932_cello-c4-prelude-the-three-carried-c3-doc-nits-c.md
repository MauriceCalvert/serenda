## 2026-09-28 (16:04) — Cello C4 prelude: the three carried C3 doc nits cleared

Cleared the three documentation nits cello_prelude_passage.md S12.5 carried from the C3 build review, on s/cello-c4, before any C4 stage work:
- solo_line_passage_engine.py (build_spans) and solo_line_frame_walk.py (module head) now name the walk's four conditioning inputs, unheld included; frame_walk says walk_guards (solo_line_frame_keys) defines unheld over its guarded_bars.
- tests/solo_line_passage_fixtures.py: the census-law name PEDAL_HOLDS is now HOLDS (beside FRESH, CLOSE); solo_line_frame_keys.PEDAL_HOLDS, the hold rules, keeps its name (the one S12.2 cites).
- violin_prelude.md's R3 record no longer states RISE as built: no ref carries the V1.1b tree's frame_laws_bars.py, and V1.1 is paused.
No note moves. Violin screen 24 of 24 files, 0 bytes, against master 36ff486d5 (git-archive export, common.constants asserted under it; evidence output/c4/screens/nits). Targeted tests: 345 collected across the four fixture importers; the pedal_holds law check and the copy-law declaration checks 3 passed.
Owed from the operator before C4: his ruling on the next stage (R3's register-plan class for the cello, or pin stasis, or stop) and on the gate.
