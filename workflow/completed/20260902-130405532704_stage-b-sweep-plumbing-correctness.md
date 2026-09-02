## 2026-09-02 (13:04) — Stage B: sweep plumbing correctness

Stage B of the sg build order (sg_implementation_instructions.md), worktree s/sg-plumbing, on top of Stage A.

Nine mechanical/testable correctness fixes:
1. Keep-best dedup: rank_results sorts by _rank_key FIRST then keeps the first row per _dedup_key (was dedup-before-sort, keeping the first-collected pair). _dedup_key gains subject_pitch_levels so equal-degree distinct contours stay distinct.
2. Deterministic order under --workers>1: DcpSubjectResult gains unit=(mode,opening_degree,seed) + ordinal (collection position); search_seed/layer_one stamp them; _rank_key's final tiebreak is (unit, ordinal) not seed. Ranking is now a pure function of the result SET.
3. Per-bar CS motion floor: new cs_meets_onsets_per_bar in statement_gate requires MIN_CS_ONSETS_PER_BAR in EVERY bar (was a total). Used by search._cs_has_rhythmic_motion and triple_gate._cs2_has_rhythmic_motion. A CS drone in bar 1, busy in bar 2 is now refused.
4. Layered brief opening degree: layer_one passes opening_degree=int(row["subject_degrees"][0]) to build_search_brief (was defaulting to 1) so a V-opening survivor layers/answers/certifies as dominant-opening.
5. Truthful searched_units + failed_units: run_pool tracks completed vs crashed units by (mode,opening_degree,seed) identity via a unit_id callable; the manifest header lists them SORTED (byte-identical across runs), replacing the duplicated planned searched_seeds. A crashed unit is recorded and the run exits non-zero (assert), never swallowed. write_dcp_manifest seeds param -> completed_units/failed_units.
6. Layered output folder + mode-before-cap: run_layered_sweep writes into out/frame_dirname(voice_count=3) (so --out is the parent, like the campaign path); _select_layer_survivors takes mode and filters BEFORE max_units.
7. Stretto strong-beat table deleted: subject_dcp_stretto uses theory.metre.is_strong_beat_onset instead of the hard-coded _STRONG_BEATS. Beat 3 of 3/4 is now strong (matching the solver); 4/4 unchanged (byte-identical sweeps).
8. New tools/dcp_rerank_manifest.py: read-then-report, re-gates + re-ranks a committed frame's rows through the fixed rules (no re-solve), prints rows lost/prize count before-after. Writes nothing.

Tests: new tests/subject_dcp_plumbing_test.py (per-bar floor, layered opening via a spied layer_cs2_on_survivor, the 3/4 beat-3 struck-fourth refused vs beat-2 viable); new rank tests in subject_dcp_search_test (keep-best dedup, pitch-level dedup, unit-not-seed tiebreak); report/finalize/layered tests updated for the completed_units signature.

Gate (step 9): a 20-unit 2-voice sweep run TWICE with --workers 6 -> subject_prizes.yaml BYTE-IDENTICAL (determinism confirmed); searched_units lists all 20 units sorted, failed_units []. rerank tool on the committed 1-bar frame: 982 rows, 982 clean, 0 lost, prizes 982->982. 78 targeted tests green. lawcheck clean; pool.py trimmed to 80/80 (M008); validate.py 341 findings valid.

Fork 4 (retire cs_rhythm_life from the rank): NOT done here per the recommended default (retire in stage I with the bass profile).
