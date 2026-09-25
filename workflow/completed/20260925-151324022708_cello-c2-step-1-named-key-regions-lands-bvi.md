## 2026-09-25 (15:13) — cello C2 step 1: named key regions, lands, bVI

Commit e8642a20a on s/cello-c2 (SYNTHESIS.md S12 step 1). Key regions are the frame's `keys` records by name
(REGIONS -> HOME; FrameRules.keys), with the loader holding stated keys == opened keys, home among them, the first
section opening home, every non-home key a record per mode. `lands` (a section's last bar's degree) is mandatory,
resolved through anchors; the loader refuses a one-bar section fixing two degrees. ROMAN_OFFSETS gains bVI (+8
major). Both slices restate `lands: none` (value unchanged, goal-2026-09-25). Load-bearing fixture measured on C1's
frame: E major 3/4 early 1, M1 lands none -> 4473 of 17337 walks end M1 on V; lands I -> 6516 of 6516 end on I.
Screens: violin 24/24 0 bytes vs master; targeted tests all green, no pre-existing id changed; lawcheck clean.
Build log: output/c2/build/build_log.md.
