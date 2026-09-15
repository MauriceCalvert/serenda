## 2026-09-15 (23:33) — drain cleanup: doc drift and five findings

Verdict: the drain's outstanding list is clear. Part A items 1-7 are done (none was already fixed), item 8 is recorded as notes for #0377/#0346, and five findings are filed as #0395-#0399. No notes change and nothing is committed (branch s/drain-cleanup-0915).

Part A:
1. The gitdate "fails open on uncommitted files" claim now reads as in CLAUDE.md after #0369: absent from HEAD = NEW since #0279, and only unknown provenance fails open. Fixed in check_m009.py (also dropped its wrong "grandfathered until edited or renamed": the add-date follows renames), canon_engine.md and register_authority_specs.md §10.
2. annotation_build._artefact_labels docstring: theory.artefact_detect.
3. annotation.md gains §5b (the artefact channel): the shape, observed-not-planned, one label per note of a voice's LINE (#0378), and the three sinks (LilyPond onset-precise, MusicXML per bar, the .artefacts sheet). §2 notes the fourth shape.
4. playability.md §4.4/§7/§9/§10: src/forces paths now point at src/playability (the facade plus its siblings), and the test is tests/instrumentation_playability_test.py.
5. MIDI_DATA_MIN replaces the bare 0 in exordium_ccrender.py (2 sites) and instrument_mix.py (2 asserts and their messages).
6. The --intricacy help names all five rungs. --intricacy beside a brief file is now refused (added to INLINE_ONLY_FLAGS), the contract of its loop-mates --realizer/--subject/--title/--consort. New tests/compose_intricacy_flag_test.py: 5 checks, including the must-reject.
7. The genre-file examples with name: are fixed in subject_architecture.md §19 (plus a note on its other stale keys) and bicinium_genre.md §1.2. docs/archive was left as history.

Findings (every repro re-verified on 33f7155e):
- #0395: duetto G/1005 still aborts in the exordium octave dodge, which prices an off-MIDI line with the strict converter.
- #0396: D012/E010 contradict the calibrated warning tiers (a ruling for #0368).
- #0397: nested duetto:/surface: blocks and affect files accept unknown keys (blocked by #0375).
- #0398: the gait seam rules are stricter than Bach.
- #0399: the checker has no final-sonority check. Repro: a D5-over-A2 mutant of sarabande Am/1022 gives 0 faults.

Gate: 110 targeted tests passed (compose flag tests, instrument_mix, render_mix_resolve, midi_writer_port, consort_mix, artefact_detect). lawcheck --new-only is clean on the 7 changed .py files. validate OK.

Notes for other branches:
- #0346: planner_authority_specs.md lines 337 and 4457 carry the stale fails-open claim; driver.py's comment above the _render_body_stages call still names "the #0150 cadence reseat".
- #0377: publish.py's docstring says 0.35 humanisation while _PUBLISH_HUMANISATION is 0.4.
