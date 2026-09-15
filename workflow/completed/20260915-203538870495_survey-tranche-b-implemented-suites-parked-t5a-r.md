## 2026-09-15 (20:35) — Survey tranche B implemented: suites parked, T5a retired, Tier-1 wording, spec archive, 3 findings

Operator: "implement tranche b as recommended" (2026-09-15). Two recommendations did not survive the
evidence and were not implemented as worded; both are recorded below.

**B1 suites -- PARKED.** New `assembly/assembly_presets.assert_movements_composable`: `compose_suite`
refuses a suite naming a missing preset before any movement composes, naming the missing presets, and
refuses a path-shaped movement name. `assembly_test` pins the refusal on all three shipped suites plus
accept / missing / path-shaped fixtures; the key-unity, order, fault-clean and contrast checks return
when a suite is rebuilt on live presets. suites.yaml, data/taxonomy readme, genre_taxonomy Phase 5
and #0375 record the ruling.

**B2 unknown keys -- finding #0380** (the ruling: one allowlist per file kind, owned by its reader;
tension_curve on the genre list; gm_program 0-127 and tessitura_* checked at load).

**B3 wire / keep / retire.**
- `trace_realized_register` WIRED: `attach_register_plan` carries the solved script on
  `FormalPlan.register_script`; `driver_pipeline._gate_and_score` stamps R3 rows on the final stream.
  Predicted and confirmed at C/1000 against a pre-change baseline: .note/.mid/.human.mid
  byte-identical for prelude, invention, canon_third; traces gain only R3 rows (prelude +44,
  invention +72); canon_third unchanged (the canon path carries no script). Two fixtures added.
- `assert_body_lands_on_tonic` NOT wired: unified_close.md S3.3 says it must stay dormant under the
  retrieved close (the body ends on the dominant preparation), so it would refuse every piece. Its
  docstring now says so and names the lead-in engine it waits for.
- `plan_root_pins` NOT wired here: register_authority_specs S13.14 makes arrival pins S6 core work of
  the register campaign, and swapping the realizer's inline state_root for the pin moves the surface
  (ear-gated) -> finding #0381.
- Kept: close_context and rhythm_plan_context get "unwired, kept for planner_authority step 5"
  notes (axis_artefact_load already had one).
- Retired T5a's round-trip: analysis/proof/roundtrip_vm.py, analysis/device/prescribe.py,
  analysis/device/detect_eval.py, realizer/realize_prescribe.py, tests/roundtrip_vm_test.py,
  tests/detect_eval_test.py. The A009 boundary fixture from roundtrip_vm_test moved verbatim to
  tests/analysis_imports_no_engine_test.py. Docs: vm_implementation T5a + S6, recipe_driven_realizer
  S8 table + S10, both analysis readmes, detect_pass, device_attest, bicinium_genre, piece_boredom,
  piece_harmony_stasis; `detect_eval` mentions meaning the workset tool now name detect_eval_workset.

**B4 Tier-1 wording.** L005 names theory.metre + common.constants_duration; L025 states the rule
with degrees_to_midi_with_octave as the live implementation; L010 drops the pruned prelude_probe.md
citation; definitions.md gains the three_part_exposition row. Followers: key_planner.md note,
music_math.md banner, recipe_driven_realizer / arioso_prelude status lines, #0375.

**B5 weaver anchors.** Re-composed prize_C_1010_13 and prize_C_1022_24 at 51243fa9: bars 1-26
byte-identical, final (27-28) differs, as measured before. The FLAC A/B could not be made: the
tempered render refuses both old and new .human.mid (legato humanisation overlaps a voice on its own
channel, and one pitch wheel cannot tune both) -> finding #0382, which also blocks canon_third on
violin_cello and the sinfonia through its own consort. Delivered instead as blind .mid pairs with
harpsichord programs: d:\downloads\serenda\weaver_anchor_finals\anchor_C_{1010_13,1022_24}_{A,B}.mid;
the key is output/weaver_ab/KEY.txt in this worktree. Anchors NOT regenerated; the operator picks.

**B6 archive.** utils, log_setup, cross_key_checker, episode_demo, episode_renderer (v1),
midi_writer, note_writer, output_port moved to docs/archive/ with ARCHIVED titles; design.md S14 and
episode_renderer_v2 repointed. Kept: renderer, music_math, episode_planner (v1), pedal_renderer.

**Gate.** py_compile (18 .py) OK; lawcheck --new-only clean; M008 measured directly (suite_composer
70, driver_pipeline 61, register_driver_step 74, register_trace 31, assembly_presets 7 -- all under
80); validate.py OK (375); targeted tests 45 passed (assembly, analysis_imports_no_engine,
register_trace, body_length, close_engine, register_wiring). One defect of my own caught by the gate
and fixed before logging: suite_composer lacked the two new imports (NameError in the parked check).
Confirming compose as above, run once.
