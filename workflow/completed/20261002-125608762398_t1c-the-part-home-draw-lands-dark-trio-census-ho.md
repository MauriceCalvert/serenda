## 2026-10-02 (12:56) — T1c: the part home draw lands dark; trio census homes 24/24, plans 23/24

Lane C, T1c (nvoice_parts.md S3.1; design output/nvoice_parts/t1/design.md S16, S16.1). Dark.

New `planner/part_home_draw.py: draw_part_homes(*, scoring, seed) -> PartHomes` (`common/domain_part_homes.py`):
`bound` homes drawn as whole semitones from the position bound on the part's own compass, truncated to the planning
band and, inside a home group, to within G of the previous member (one pass, no retry, an empty interval refused by
name); `mined` refused until its artefact is promoted (lane D owns that branch, with O); nothing drawn for
`artefact_row` / `band_centre`. Per-part stream SEED_PART_HOME_SALT 769 + 2*part, in AXIS_SALTS; the per-part salt
distinctness test now expands every per-part base. Compose does not call it (its reader, the weave window, is T1d's).

Census (`tools/t1_trio_census.py`, now binding trio_sonata to flute / flute / cello): homes 24/24 in prediction
(trebles 71..76, bass 47..50, treble |gap| 0..4). Before M4 the plan refused 24/24 at the entry planner's S10 (two
flutes, one register: a rank rule S3.4 contradicts for a shared home); lane A's M4 (S10/S11 within one body only)
landed first and subsumed the designed exemption. On M4's tree: 23/24 planned, 1 refused (seed 23, M4's
fusion/collision veto at a 1-bar treble answer: a T2 diagnostic).

Tests: part_home_draw_test (8, five must-reject), axis_draw_test salt expansion; plan_read tool tests green.
Q1 N2,I,X,DA,CN,B,CS,SD on M4's tree: 546 identical, none differ.
