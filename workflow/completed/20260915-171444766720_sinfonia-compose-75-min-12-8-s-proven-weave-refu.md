## 2026-09-15 (17:14) — Sinfonia compose 75+ min -> 12.8 s: proven weave refusal, no re-weave, O(n) checker walks (#0376)

Finding #0376 (a sinfonia compose took tens of minutes). Branch s/weave-speed.

Diagnosis (measured, written into the finding before code):
- Every costly refusal (7/7 in 85 full searches) is structural. A development entry has NO candidate:
  the Orbit table has no order with the subject in the plan's lead voice (seed 7: prize_C_1018_20 in D
  only ever puts it on top, and its bar-7 entry leads from voice 1). The search reaches that entry in
  10-176 nodes, then chronological backtracking re-enumerates every block before it, to the 20,000 cap.
- weaver_tables.admissible (the claimed upstream refusal) is never called, and it could not catch this.
- _select_row's answer-clean walk maps draw offsets 0-2 of seed 7 to one row, so the driver re-wove a
  deterministic refusal three times.
- check_piece is O(n^2): per-offset _note_sounding_at / _note_index_at rescans in 4 checks.
  - A window gate costs 44 ms. The seed-1000 compose (44 s) is 79% grammar_rest_pass: ~60
    full-surface gates.

Change:
- weaver_search.py: the search, plus Unplaceable. A fixed station (exposition step, entry) with no
  novelty-blind candidate refuses at once.
- driver_weave.py: skips re-weaving refused weave material (weave_complex.pair_material).
- piece_checker_timeline: _sounding_index_walk, _pair_vertical_indices, _is_pedal_index. The 4 checks
  now read indices, and give identical faults, proven within a run.
- No knob moved. No woven note changes.

Confirming run: compose --genre sinfonia --seed 7 took 12.8 s (predicted ~15, 12-22). prize_C_1022_24
plays in D: 20 bars, 0 errors, 0 warnings.

Gate: 181 targeted tests green (incl. weave_realizer_test), lawcheck --new-only clean, validate OK,
M008 measured.

Filed #0379: the weave level tables certify on the deployment seat (latent assert; ear-gated fix).
Renumbered from 0377 at integration: master's 0377/0378 landed first.
