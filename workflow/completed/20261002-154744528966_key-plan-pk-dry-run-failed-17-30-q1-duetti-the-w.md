## 2026-10-02 (15:47) — Key plan PK: dry-run failed (17/30 Q1 duetti), the walk is left

Lane D, key plan, ruling PK (a panel's length drawn to FIT its key area, one packing problem): dry-run FAILED.

Bach first (bach_runs_in_areas.py, 174 interior held areas, 70 runs): run length does not vary with area length
(3-bar mode at every length); short areas hold a run in 5/24 and 7/23; 25/70 runs cross the arrival. So the span
is drawn within the mined support, conditioned on fit.

PK: one packer (feasible contiguous partitions under one cost model, D'Hondt density ranking, best 8 per walk, span
draw restricted to fitting spans) replaces caps/apportion/slices/draw_panel_bars/lay_out. One critic: no FATAL,
four majors folded. Dry-run (101 pieces, machine lock): Q1 duetti 17/30 (A' 7), inventions 54/59 (A' 45); 80/81
error-clean (duetto A/1005 one literal_repeat). Criterion fails: G/1000 0/10, C/1000, C/1001, G/1001 refused --
the walk, drawn before the packing, has no feasible partition. Spans inflated: sequence.down 37:27:11 vs Bach
17:2:2. Bob's likely fault (no build): "never breathes". Open: the walk inside the packing, B, D.
