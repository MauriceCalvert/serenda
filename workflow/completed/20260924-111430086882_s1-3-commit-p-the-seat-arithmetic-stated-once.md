## 2026-09-24 (11:14) — S1.3 commit P: the seat arithmetic stated once

S1.3 commit P -- the seat arithmetic stated once, so S1.3's dark reporter and build restate nothing (plan: scratchpad s1_3_plan, the Plan agent's build plan).

register.support_seat gains clearance_gap (the support-to-figure-root gap on the support's own side; support_octave reads it), support_seats (the support's complete seat set for a window's chord, with its assert) and figure_seat (the figure root's seat); pair_seats_at composes them. planner.register_script_costs gains seat_windows (each root seat's sounding-surface window at a reach, the reserve below the ceiling); voice_candidates composes it. tools/plan_census_seats reads clearance_gap and support_seats instead of restating them.

Prediction: byte-identical everywhere. Q1 (P + A + I + X + C): 180 of 180 files identical. Tests: every test importing a touched module plus the source-scanning tests, 507 passed (prelude_cell_pool_test red as before). M008: support_seat 29 -> 34, register_script_costs 70 -> 71, plan_census_seats 67.
