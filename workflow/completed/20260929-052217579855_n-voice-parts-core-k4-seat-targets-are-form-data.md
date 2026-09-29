## 2026-09-29 (05:22) — N-voice parts core K4: seat targets are Form data, read by part

Stage K4 of the parts-based N-voice core (docs/Tier3_Design/nvoice_parts.md S3.3, S9.1 S19-S21, S10.6 items 45-51; nvoice_parts_build.md K4), built under the operator's /goal delegation of 2026-09-28. The seat targets are Form data, read by part. No note moves.

Built:
- data/seat_targets/ (a new family, with readme): ear_approved_2v.yaml holds the ear-approved 64/52 and the principal lift 12 (D018 debt at N=2).
  - The targets are keyed by owner SELECTOR, not part name, so one file serves keyboard_2 and duo_2 (item 45).
  - It is stated once: the three spun texture presets name it (their new required key `seat_targets:`), and so does the chromatic probe's authored plan (item 47).
  - Loader: common/seat_targets_load.py; types: common/domain_seat_targets.py (SeatTargetTable.on(formation) -> SeatTargets).
- register.span_frame.seat_target(seats, part, runner): the Form's target, plus the lift when the part sits above the runner by part order (today's rule; the in-body refinement waits for partner_side, item 46). A part no selector names is refused until the home windows land (K7/T1; item 49).
- The planned texture's seats carry their targets (SeatRole.target; runner_target / principal_target), stamped by plan_texture and the authored plan (item 48). They are read by:
  - the register DP's walk home (walk_home_centre(spec), the lift folded in);
  - the pedal render's holder and runner.
- The figure trajectory runs before the texture exists, so it is handed the resolved targets (stamp_figure_register(seat_targets=)).
- SpanRoles lost fig_target / walk_target.
- Refusals and cuts (item 50):
  - fig_register_target's fallback to a fixed target (never reached on a compose) is now a refusal.
  - _bar_base_positions' walk position, which had no reader, is dropped.
  - figure_seat's unread roles parameter is dropped.
- Deleted: FIGURATION_UPPER_TARGET_MIDI, FIGURATION_RANK_TARGET_MIDI, FIGURATION_RANK_TOP/BASS (their strings now constants_rank's) and BASS_LED_SUPPORT_LIFT.
- Kept until K11 per rows S54-S57 (item 51): FIGURATION_LOWER_TARGET_MIDI and GAIT_MELODY_TARGET_MIDI, which the dances' gait still reads.
- Docs: design S3.3 note, row S19-S21, items 45-51; the build plan; an agent's sweep of the normative docs, specs, readmes and guide.
- Tests and tools: an agent swept them. The tools take 64/52/12 from the file and keep every output word and value. The tests that leaned on the removed fallback now stamp a flat trajectory at the runner's seat target, which is the seat the fallback gave.
- Carried to K7: SeatRole.target is required on every seat, and seat_target refuses an inner part. A secondary seated at N>=3 therefore needs its target from the home windows.
- Docs fixed in passing: data/_readme.md now lists formations/ (missing since K0) and seat_targets/; definitions.md said a preset's `devices` key was read by nothing, but the resolver checks it.

Witness (build plan S1.3, transient, removed before this commit):
- The part reads (seat_target) ran beside the rank reads (FIGURATION_RANK_TARGET_MIDI plus the lift) at every stamp and read: the texture plan, the trajectory, the pedal render, the authored plan.
- Coverage: the plan mirror's 82 plans (identical on master's checkout and this tree), a two-set smoke, the full Q1 compose, the chromatic probe.
- The witness fired 0 times.

Gate: 980 targeted tests pass (every changed test file, the new seat_targets_load test, the texture, register and pedal readers' tests, the five periodic machinery tests, the chromatic tests); lawcheck clean on every edited file; M008 measured directly (register_script_costs 79/80); validate OK. Q1: every set plus SD, performed pass, against q1/k3b_after (compose tree = master 4a47f1120): 1464 files identical, exit codes and file counts identical, no file only on one side. Chromatic probe: 32 of 32 identical. The prediction (identical) held.
