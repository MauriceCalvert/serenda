## 2026-10-02 (13:17) — O.0 organ trio, dark: organ_two_manual instrument, two_manual re-read and promoted, mined home draw

Stage O.0 of the N-voice parts lane (lane D, branch s/organ-trio), DARK. Design: output/nvoice_parts/o/design.md (one critique round, no FATAL; 4 MAJOR folded: empty truncation now refused, converted homes rounded before truncation, manuals on Bach's own c''' compass, the pedal's lead share moved to O.1 behind T1's O7).

Built:
- data/instruments/organ_two_manual.yaml: manual_1 and manual_2 C..c''' [36, 84] (whole compass live, planning floor 48), pedal C..d' [36, 62] monophonic, GM 19, label "organ"; its dedicated humanisation profile (organ's values). Evidence, 22 strict movements read through the census reader: manual tops 84 in 20/22 and never above; manual lows >= 48 bar 660's due-bassi; pedal 36..62 in all 22. organ.yaml untouched.
- Census re-read: data/selection/formations.yaml's organ-trio anchor on the three new actuators; propose re-run; 27 reviewed rows re-pointed; census re-run. two_manual positions now manual_1 .750/.792/.792, manual_2 .583/.667/.750 (was 1.032 at p50, half outside the left hand), pedal .500/.538/.615 (was none); nothing outside a compass.
- data/selection/mined_scope.yaml (the strict scope as data: Bach; 584, 585, 586 excluded) and tools/promote_part_homes.py -> data/mined/nvoice/part_homes/two_manual.yaml (22 movements: homes, positions, pair gaps, tenure turns, hand-offs, palette mark incidence) + provenance.
- src/planner/part_homes_load.py (schema-gated loader) and the `mined` branch of planner/part_home_draw.py (home: inverse-CDF over the class's positions on the part's own compass; gap: the pair's nearest-rank p90) in draw_part_homes and bound_end_homes. The bound branch draws exactly as before.
- data/formations/organ_trio.yaml (manual_1, manual_2, pedal on three bodies; manuals one home group, mined gap; every home mined; tenure [2, 7]; loaded by name only).
- Fixed in passing: tests/formation_principal_test.py was red on master (KB3.0 left keyboard_3 untabled).

Measured: artefact manual_1 69-75, manual_2 55-70, pedal 48-52, gap 3-14 median 5 p90 10, tenure 2/3/7; draw census seeds 1-24: manual_1 71-75, manual_2 64-69, pedal 49-51, gap 3-9, manual I above in 24/24, no refusal (as predicted).
Gate: targeted tests green (draw, loader, promote, formation tables, FORMATION line, instruments, humanisation, census); lawcheck clean; M008 72/56/69; validate OK; Q1 N2,I,X,DA,CN,B,CS,SD performed against master 4ad9be91a: 591 files identical; the only diffs are the tree path printed inside B_007s refusal message, and the 9 refusals are the same 9 in both trees.
Next: O.1 (the audible organ trio) waits on T2 and on his answer to T1's O7 (the pedal's lead share).
