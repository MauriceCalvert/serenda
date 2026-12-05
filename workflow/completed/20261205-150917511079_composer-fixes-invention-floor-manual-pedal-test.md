## 2026-12-05 (15:09) — Composer fixes: invention floor, manual_pedal tests, sinfonia miner path

Invention body floor (rigid-run condition + one bar of slack), manual_pedal stems by head, mine_sinfonia_weave path.

The arrival draw redraws journeys whose adjacent tight key areas fix a W1 run; floor +1 bar for 2+ arrivals. Tests: key_planner_rigid_run_test, planner_body_floor_test, manual_pedal_test (32), mine_sinfonia_weave_test.
