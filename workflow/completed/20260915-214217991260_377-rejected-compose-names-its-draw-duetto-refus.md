## 2026-09-15 (21:42) — #377 rejected compose names its draw; duetto refusal attributed to prize_C_91_18

Worktree s/f0377-duetto-free-tail (off master 5bf772b7). Uncommitted; commit pending operator approval.

(1) Implemented: a rejected compose is self-describing. driver.compose writes <stem>.brief itself
(driver_outputs._write_brief) right after the subject draw -- before planning and the body can refuse --
and again after the body with the pair that played. The post-hoc dumps in tools/compose_run.py,
tools/allgenres_survey.py and publisher/publish.py are gone; the serialiser moved from
src/publisher/brief_dump.py to src/brief/brief_dump.py (the engine may not import the publisher, A009).
New check: tests/compose_brief_output_test.py::check_a_compose_the_body_refuses_still_names_its_drawn_subject.
Docs: runbook S1/S6, brief/_readme, publisher/_readme, playability loader comment, #0378 wording.
Targeted tests: 51 passed (compose_brief_output, publisher_bundle, compose_exit_code, compose_render_flag,
compose_affect_flag, compose_annotate_default, annotation_engrave). lawcheck --new-only: clean. validate: OK.

(2) Analysis, no generation change. Draws predicted from the manifest (major grail pool n=32; C and G draw
the same row), then composed (--no-annotate --no-pdf --mechanical): C/G 1000 prize_C_67_16 and 1001
prize_C_16_17 compose error-clean; C/G 1002 prize_C_91_18 REJECTED "Episode bar 7 (rep 0): no rhythm
transform". The C/1000 free-tail refusal the finding was filed on does not reproduce (it drew prize_C_6_97
on the cfd6d3e3 joint library, a row no longer present). Attribution by two predicted pinned composes:
C/1000 --subject prize_C_91_18 REJECTED at bar 7 rep 0 (predicted); C/1002 --subject prize_C_67_16 composes,
0 errors (predicted) -> the SUBJECT owns it. Bar 7 = gap 1, the Device E compound episode, skeleton `kadenz`,
which for this 11-note row is pl 0,7,7 (octave leap onto a re-struck pitch); the compound carrier, the plain
arpeggio and the joint loop all decline. The mechanism is NOT established: 213/500 rows carry a viable
skeleton zone with a repeated leader pitch, prize_C_16_17 among them, and it composes. Left in the finding:
a D003 trace of why each path declines (no notes change), a six-seed discriminating measurement
(1009 1015 1016 1018 1025 1031), then an ear-gated fix direction (skeleton viability / skeleton merge /
subject gating).
