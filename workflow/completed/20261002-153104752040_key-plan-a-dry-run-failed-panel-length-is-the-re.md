## 2026-10-02 (15:31) — Key plan A': dry-run failed, panel length is the residue

Lane D, key plan, ruling A' (A's slice seam fixed, dry-run again, no build, L021 reported apart): FAILED.

A5: the walk pointer keeps grounds walked after a full quota as the filled area's trailing grounds when the next
area may open on a panel. dryrun_A2.py (A1-A4 + A5 in memory, machine lock, 8 workers -- 16 died of MemoryError).
101 pieces: Q1 duetti 7/30 (as A4; G/1000 0/10; D/37 ok; C/1000 C/1001 G/1001 refused), all 42 duetti 10 (6 of 12
plans), inventions 45/59 (A4 46; C/1015 flipped). Every composed piece error-clean.

Root (dryrun_A2_why.py on G/1000): caps count each panel at minimum (3 bars) but panels are drawn at 4-5 bars, so an
8-bar area "seats" two panels needing 9-10, and a walked ground after a 4-bar panel in a 5-bar area needs 7. The seam
only moves where the overflow lands. L021 split: 30 of 46 refused pieces have a draw only L021 refused at layout
(always the minority of draws; later conditions unrun), 16 have none.

Open for him: B (#0496 axis 1), a panel length drawn to its area (new design), D. Record key_plan.md S9.
