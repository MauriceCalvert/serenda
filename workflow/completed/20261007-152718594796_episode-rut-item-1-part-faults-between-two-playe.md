## 2026-10-07 (15:27) — Episode rut item 1: part faults between two players are a cost

Episode renderers, item 1 of the 2026-10-07 rulings (survey S3 item 5, S7): part faults between two players are a COST.

- The distinct-player part-fault emit assert (`render_finalise._assert_no_episode_part_faults`) is a REPORT:
  `episode_texture_faults`, traced by `cascade_episode` ("priced part_collision ..."); `check_piece` judges.
- `clears_part_faults` is `added_part_faults`, a rank cost in the new `render_certified_rank` (Priced, Missed,
  CascadeMiss, seat_or_miss, priced_faults): a certified candidate is refused only on an ERROR kind (via
  `fault_cost.is_hard_kind`); the first clean candidate seats as before; else the joint solve; and only where it would
  refuse the piece does the fewest-fault candidate seat, ranked against the joint solve's own priced win.
- The pair DP prices `collides` (`part_collision_cost`, dominant) and counts it on the path (`SolverResult.priced`);
  the end-state pick, the soft-knot windows and the transform back-off rank fewest first (`render_solve.fewest_priced`)
  and return the best-ranked at exhaustion. `_run_transform_loop` returns (win | None, declines); the facade refuses.

Prediction 0 notes moved; measured: duetto D/37, Dm/1030, C/1018, invention E/1126, Am/1000, partite Scarborough/1000,
organ_trio C/2 and trio_continuo 1000-1005 byte-identical. Tests: episode_distinct_pair_test (report, priced
collision, escalation ranking), render_certified_rank_test.
