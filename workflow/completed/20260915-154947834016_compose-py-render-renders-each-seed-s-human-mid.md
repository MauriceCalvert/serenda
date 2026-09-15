## 2026-09-15 (15:49) — compose.py --render renders each seed's .human.mid to FLAC

tools/compose.py gains --render: after the parallel batch (and after batch_summary.txt is written), each PRODUCED seed's .human.mid is rendered to <stem>.flac beside its .note, one at a time (REAPER is single-instance), through publisher.render.render_flac -> tools/reaper_render.py -- the edge --publish uses. The REAPER .rpp is removed; every other compose output is kept (the .human.mid stays for a re-render).

- New sibling tools/compose_flac.py (compose_run.py sits at 75/80 M008): assert_render_request refuses --render beside --publish (renders already), --mechanical (no .human.mid) and for an assembly, BEFORE composing; flat_dynamics_allowed lifts reaper_render's moving-CC guard only with no --target or a velocity-mode one (a cc target such as VPO/SINE keeps it); render_batch skips failed seeds, refuses a consort-less piece by name, logs a checker-faulted piece as diagnosis-only (D015/E010), throws on any render failure.
- _SeedResult carries human_mid_path + consort; publisher.render gains allow_flat_dynamics (default True, so publish and the survey are unchanged).
- Named assert_render_request, not check_*: pytest collected the imported check_ function as a test.
- Tests: tests/compose_render_flag_test.py (refusal fixtures, cc-target guard over the data's targets, failed/consort-less rows), two _render_cmd guard checks in publisher_bundle_test.py. 26 passed; compose_brief_output_test passed.
- Docs: runbook S1/S3/S5 (also fixed stale drift: exit code "= fault count", publish "drops .human.mid", "plain compose does not write .brief"), publisher/_readme S7, compose_pipeline Stage 9 (.human.mid, line 486, render faults THROW), composition guide consorts note (compose has --consort now) + rebuilt.
- Confirming compose: prelude C 1000 --render -> exit 0, 0 errors, prelude_C_1000.flac (3.8 MB, harpsichord, temperament verified by reaper_render), no .rpp. As predicted.
- composition_guide_paths_test red on master: pre-existing, #0371.
