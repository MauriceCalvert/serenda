## 2026-09-15 (19:52) — Survey tranche A3: doc-status sweep applied (132 edits, 90 files)

Survey 2026-09-14, tranche A3 (the doc-status sweep), applied centrally from the read-only drafting run
wf_849b0bc6-78b (output/survey_a3/a3_drafts.json, 94 items). No behaviour change: comments, docstrings,
YAML comments and docs only, so no compose was run.

**Applied.** 132 of the 134 drafted edits. Every old_text matched exactly once at f7e3cfa3. 127 landed
verbatim; five were corrected by hand after a spot-check:
- data/exordia/_readme.md: the draft said inverted_answer / stretto_exposition are reachable "only through
  the seed knob". False: `_resolve_exordium` reads the merged genre+brief `exordium:`, so a brief can name
  either. The same list's "as above" would also have given inverted_answer the transported counter-subject;
  inverted_answer.yaml uses the plain `counter_subject`.
- data/genres/canon_third.yaml: same words, reflowed.
- docs/Tier4_Specs/episode_planner.md banner: now cross-references the v2 correction below.

**Dropped.**
- #48 src/composition_model/_readme.md ritornello row: duplicates #0375's readme item (the #0375 update
  also records the missing CanonEngineModel line).
- #92 data/counterpoint/subjects/_readme.md (two stale numbers): the paused subject-library-repair
  worktree owns that file with uncommitted edits. Left to that session.
- needs_ruling: laws.md L005/L025 name the nonexistent `music_math` -> tranche B.
- 7 skips as drafted: publisher readme and subjects-readme frame list already fixed; opening_result.json
  is regenerated, never hand-edited; the treatments readme's lab clause (lab ignored by ruling); two false
  positives; canon_contrary.yaml already correct.

**Spot-checked against code before applying** (drafters confirm far more than they refute):
recipe_driven_realizer.md, base.py, data/exordia, the device_schedule readme, genre_taxonomy.md and the
data/mined readme -- paths, line anchors, commits and counts. One refutation: the exordia clause above.

**Same-class extras fixed** (flagged by the drafters or found in the spot-check):
- data/canon/presets/contrary.yaml and third_accompanied.yaml carried the same parked-vs-dropped sentence
  as their drafted siblings; fixed the same way (comments only; canons are closed).
- realize_span.py:147, realize_broken_chord.py:42: rondo_perpetuo mentions, like the drafted
  realize_subject / domain_plan_figuration items.
- tests/composition_model_test.py: "both shipped models" -> "every registered model" (same docstring).
- src/checker/note_stream_reader.py: engine .note writer path (now exordium_buildmid._write_note and
  midi/subject_writer_midi.write_note).
- docs/Tier2_Architecture/design.md S14 and Tier4 musicxml_writer.md: the output_port / musicxml_writer
  paths, consistent with the new output_port.md banner.
- docs/Tier4_Specs/vm_implementation.md: T12 and T13 LANDED markers (22b92e0b, 2bf281de).
- docs/Tier4_Specs/episode_planner_v2.md S3.1 step 8 named arc_planner.register_target and
  entry_planner.assign_octaves, neither called; it now points at the live functions and v1 step 7.
- bwv1054_genre.md CUT banner, telemann_fantaisie_genre.md CULLED banner (presets culled at ca21c0b0;
  ritornello cut at 76c3e711).
- weaver_algorithm.md S12 note, carried from the resumed session: the BODY reproduces byte-identically on
  all three anchors; the two C-major finals changed with the cadence commits; anchors NOT regenerated.

**Routed, not fixed.**
- #0375 gains an update: more figuration / variation / culled-genre prose beside the A3 citation edits,
  two dead-code items (validate_variation_invariants, SolverResult.grid), and 18 live citations of
  prelude_probe.md / periodic_probe.md (pruned at 6d27e2b8).
- Tranche B (Tier 1, the operator's wording): L005/L025 music_math, L010's prelude_probe.md citation,
  definitions.md's exordium table (omits three_part_exposition); key_planner.md's music_math note follows
  that ruling.
- counterpoint_solver_legal_set.md S11/S16 "State:" lines: a header note says they are dated; the lines
  belong to the paused subject-library session.

**Gate.**
- py_compile 29 .py OK; lawcheck --new-only clean (comments and docstrings only, statement counts
  unchanged); validate.py OK (372); edited YAML parses and stays ASCII; added .py lines ASCII, <= 100 cols.
- Targeted tests: composition_model_test and publisher_bundle_test green. assembly_test: 4 FAILED on
  FileNotFoundError data/genres/allemande.yaml -- PRE-EXISTING. allemande.yaml is absent at HEAD while
  HEAD's suites.yaml names it, and this change touches only comments in both files. Owned by #0375 (the
  assemblies) and tranche B question 1.
- No compose: no behaviour changed.
