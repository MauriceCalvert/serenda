## 2026-09-02 (10:26) — Stage A: 3-voice layering policy (retire subject_all.yaml)

Stage A of the sg build order (sg_implementation_instructions.md), worktree s/sg-layering-policy.

Operator ruling 2026-09-01: the CS2 layering input is the CURATED set; subject_all.yaml is retired.

Changes:
- subject_dcp_frame.py: ALL_MANIFEST constant deleted; libyaml assert (yaml.__with_libyaml__) added at the leaf import so a venv without the C extension fails loudly.
- subject_dcp_layered._select_layer_survivors: now reads the curated subject_prizes.yaml and UNIONS its `subjects:` and `prizes:` spans (deduped by SUBJECT identity mode+degrees+durations, NOT by stem which is null past the demo cap), octave-invertible filter kept. src_manifest reads PRIZES_MANIFEST via yaml.CSafeLoader. The subject_all.yaml writer deleted.
- subject_dcp_run.py: complete-manifest write + all_manifest_path deleted.
- subject_dcp_promote.py: second-manifest copy deleted; ALL_MANIFEST dropped from _is_demo; CSafeLoader; new _refuse_unfinalized refuses a prize row with an empty stem or a prize whose .mid demo is absent, naming dcp_finalize_manifest.py.
- CSafeLoader also at subject_source_dcp.py and subject_dcp_finalize.py.
- Step 4 (perf): run_pool re-ranks + rewrites the durable manifest every _REWRITE_EVERY=25 units (was per-unit, quadratic); final rewrite always covers the full set. _emit_cs2 reads triple_profiles carried on DcpSubjectResult (computed once in evaluate_pair) instead of recomputing per emit.
- tools/dcp_subject_search.py --manifest-limit help + docstring; data/.../_readme.md two-manifest section, layout, commands, knob table; subject_dcp_output.py comment; subject_dcp_report.py include_prizes docstring.

Tests: new tests/subject_dcp_layered_test.py (union recovers a prize absent from subjects; dedup by subject not stem; octave-only filter + throw; promote refuses empty stem / missing demo / accepts finalized; rewrite-cadence final ranking identical to every-unit). Fixed subject_dcp_output_test + subject_dcp_promote_test for the single-manifest world.

Gate: --voices 3 --length-bars 1 --max-units 20 on the committed 1-bar frame ran WITHOUT the working-tree hack: 20 units layered, 160 candidate triples, 19 admitted, both modes, one manifest (voice_count 3), no subject_all.yaml, no OOM, 36s. Targeted DCP tests green. lawcheck clean; M008 fine (edits to tracked modules, functions under the 30 cap). validate.py: 341 findings valid.

Pre-existing/out-of-scope: tests/import_root_test.py fails on ~15 tools/mine_*/weave_* scripts bootstrapping sys.path -- present at base HEAD 31c17bbf, none in this diff.
