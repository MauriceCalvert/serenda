## 2026-09-23 (11:01) — Master faults: interior cadence formula keeps its shape; the run-on is never a sliver

Two master faults surfaced by the W1 census, root-caused by an adversarially verified workflow and fixed at source (master e0abc923b).

1. CADENCE: an interior formula keeps its departure and its shape. The per-note walk
   (fit_register + assign_octaves, in-band first) broke a template soprano wherever the arc band cut
   it: 9 of 13 interior comma_cantizans and 6 of 13 comma_puntata folded a step into a sixth or
   seventh over inv C / duetto G / sinfonia C / prelude C, and invention C/1018 sounded A#4 A5 G5 E5
   F5 (unprepared_dissonance + masked_resolution on the pre-W1 master). The formula now departs where
   the walk puts its first note (the pitch every stamp and episode aims at) and continues by its own
   contour (join_steps; a leap refused at seat time), seated by pl_anchored_octaves pinned to that
   departure. A FINAL keeps the walk (P2 flourish, P3 descent anchor).
   A first design seated the WHOLE line by the band: Bob passed every formula but it moved the
   departure an octave, and approaches leapt (approach leaps >= a ninth 9 -> 16; Bob on C/1011 bar
   15) -- a follow-on fault, so it was refused and replaced. Final: folds 15 -> 0, approach leaps
   unchanged (14 -> 14 on cdd66453d), error counts unchanged, 0.17% of notes move. The fold is
   listener-named (blind Bob on master's C/1002 bar 29: 'two leaps of a minor 7th ... into F5'), so
   E011's bar does not apply. Bob on C/1008's re-seated bar 17: 'a clean perfect cadence'.
2. RUN-ON never a sliver: RUN_ON_MIN = 2 x GENERATOR_FLOOR. The planner drops a statement rather than
   leave less; the tiler halves only on the 1/16 lattice (the generator never constructs a 1/32) and
   refuses a shorter window. Invention C/1019 (REFUSED on master: a 1/16 run-on halved into 5/128s)
   now composes clean; inv 1004 and duetto 1013/1016 change only in a sliver tail that had
   constructed 1/32 notes.

Handed over (verified diagnoses, JSON in the session scratchpad): duetto G/1016's knot crash
(unreachable since 4ba6bfa74; W6 section 4's precondition) and duetto G/1017's prep loop (the verified
joint-tile-search design fixed 1017 but opened C/1000 -- targets are soft pulls, the realised line
must be judged; s/prep-loop a34a95d94 parked) -- both taken by the W1/W6 session.
