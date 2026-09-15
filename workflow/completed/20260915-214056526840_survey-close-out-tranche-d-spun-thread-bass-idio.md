## 2026-09-15 (21:40) — Survey close-out tranche D: spun_thread, bass_idiom, plagiarism gate, opening_cell_pin, Alloy model retired; #0384-#0386 filed

Operator rulings (2026-09-15): "land it, implement as recommended, except: 4. retire plagiarism; 13. skip audition; 14. artefacts are fine".

RETIRED
- The spun_thread figure family (src/realizer/spun_thread{,_bass,_figure,_seat}.py, five tests) and bass_idiom end to end: ResolvedBrief, FigurationSpec (with spin_model), constants, resolver. bass_idiom joins brief_resolver_genre._RETIRED_KNOBS; brief_retired_knob_test rejects it. theory.harmony_scale's chord_pcs/triad/step_below/snap_to_scale/local_degree were read only by spun_thread and went with it, along with their unit checks. scale_pcs/degree_pc stay (planner.journey_goal_resolve).
- The plagiarism gate: tools/plagiarism_scan.py, checker/interval_ngram.py, checker/figuration_whitelist.py, interval_ngram_test, tests/fixtures/plagiarism/. axis_quote and planner_authority_specs S6.7 keep the witness-group reasoning, marked as history.
- src/analysis/proof/opening_cell_pin.py.
- The Alloy model: validation/formal_plan.als -> docs/archive/ (ARCHIVED header). plan_invariants* are the authority. Their error strings now read "invariant <Name>"; the names are kept because duetto_devices_test matches them. Citations updated in laws.md D017, planner.md, cadence_planner.md, compose_pipeline.md, bicinium_genre.md and design_validations.md.
- Tier-2 planner_architecture.md -> docs/archive/.
- TREATMENT_VOCABULARY narrowed to statement/stretto/inversion/fragmentation/mirror_stretto; the POC rows are pruned from treatments.yaml.

FILED
- #0384: the chord-quality draw reaches only the prelude. Ruling 7: extend it genre by genre, the invention in a minor key first, as an ear A/B; canons excluded. Decision in planner_authority.md 11.7e.
- #0385: the prelude length window (16/32) is provisional. The S6 mine comes first, then S4 wiring item 3.
- #0386: CLOSE_LEAD_IN_BARS is a fixed number. CONTINUO_SHARE stays named debt.
- #0375: its bass_idiom item marked resolved.
- #0377: duetto G/1002 fails like C/1002. The draw ignores the key (seed 1000 drew prize_C_67_16 in G, D and F), so the refusal follows the row. G/1000 failed on the previous library and composes on 5bf772b7.

CLOSED / DEFERRED
- Episode follower transforms mirror the leader: left as they are (comment in episode_planner_build).
- quality_layering Phase A and the bar-23 register A/B: closed as overtaken. The bar-23 residual, 10 run-internal octave hops in invention C/1000, was the old row prize_C_80_78's own pitch levels (-3 -> +4 on a repeated degree): subject-intrinsic. On 5bf772b7's library (prize_C_98_39) the same scan finds 0. Not filed.
- The unified-close block-genre gate and the hemiola tell: deferred to the dance unshelving (unified_close.md, todo.md).
- Ruling 13: the interior-cadence-confirmation A/B is skipped (its doc says closed without audition), and so is the prelude_arch elaborate A/B (recorded here only).
- Ruling 14: the artefact-label overlay is fine. Its gate is closed and the density flag stays unbuilt.

REBASE
Master moved mid-flight from b429d688 to 5bf772b7 (the subject-library repair). The worktree was rebased with --autostash; no conflict. The re-promoted library changed the invention's drawn subject, so output/trace_after was no longer a valid baseline. The baseline was recomposed from a git-archive export of 5bf772b7, with PYTHONPATH shadowing the editable install; an import check confirmed master's code ran.

GATE
- py_compile on the 29 touched .py; lawcheck --new-only clean.
- M008 measured directly: no module grew (harmony_scale 79 -> 43).
- validate.py OK.
- 149 targeted tests pass: brief_retired_knob, treatment_table, formal_planner, duetto_devices, assembly, analysis_imports_no_engine, note_writer_contract, canon_metrics (+rhythm), packaging, periodic, composition_guide_paths, prelude_arch, theory_chord_ladder, journey_goal_resolve.
- Confirming compose, predicted then run once: prelude, invention and canon_third at C/1000 against the 5bf772b7 baseline. .note/.mid/.human.mid/.trace/.ly/.mxl/.artefacts/batch_summary are byte-identical. Each .brief loses only "bass_idiom: none". Each .pdf differs only in CreationDate/ModDate/ID. No musical change, so no Bob/Chaz pass on the change.

TWO-VOICE CLOSE LISTEN (ruling 12; the ear gate on the closes #0352/#0347 changed on 2026-09-05)
- d:\downloads\serenda\two_voice_close\ holds invention_C_1000.mid (0 errors, 1 warning: chord_not_stated bar 23) and duetto_G_1000.mid (0 errors, 1 warning: parallel fifths bar 46, in the close lead-in). Unhumanised; every channel on GM program 6.
- Both closes are the same appended template, transposed.
- Duetto probes on 5bf772b7: G/1000, G/1001, D/1000 and F/1000 compose; G/1002 and C/1002 fail at episode bar 7.

OVERLAP
The findings drain's f0375 worktree also plans to retire bass_idiom. Whichever lands second rebases over the other.
