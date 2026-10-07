## 2026-10-07 (16:57) — walk compose time: design S8.13.20 -- measured to the cause, four byte-identical cures, one correction, two questions

Design S8.13.20 written in `walk-time` (docs/Tier3_Design/fortspinnung/design_fortspinnung.md), no code: the FRAGEN
walk's compose time measured to its causes and the cures designed for his approval, per `_prompts/walk_compose_time.md`.

New measurements this session (scripts beside the brief, `_prompts/walk_time_tools/`):
- The 319 s BUDGET episode (fugue4 C 1 attempt 7 bar 19) profiled in isolation: not a search. 601 plans; 499 refused by
  the reachable set (51%: `pitch_of`'s Fraction bisect and `sounding`'s scan); the 101 that passed ALL died at their
  first walking half bar at zero nodes (43%: each a 0.5 s ranking of ~570 candidates, then a backjump). Cause, read
  candidate by candidate: `_figure_fits` tests N4 on the figure's internal pairs but only "not the same pitch" into
  the next seat, while `hard_ok` tests every join -- the set is not the relaxation the design claims; plus the join
  from the foundation's last note (history), which the set cannot see.
- The budget trade quantified (what each cut would have CHOSEN): at 300 nodes 46 of 71 BEST episodes keep their walk,
  25 take one 15 checker warnings + 20 preference breaches worse, none refused; at 50, one PLAN-EMPTY.
- R16 drift is SYSTEMATIC: in all three walked fugue4 pieces the walking bass sits 4-6 semitones under its home window
  inside the episodes (63-69% of its walk notes below it); the accepted pieces pass R16 by a semitone or none. The
  sinfonia formation draws no homes.
- Two thirds of the accepted rest-pass clips on the captured fugue4 piece land on march notes the walk deletes.

The design: four byte-identical cures (C1 the preference count from the tail, the prefix once; C2 the reachable set
memoised on what the law reads + a pitch table; C3 the rest pass on a window with the parallels read on the pair's whole
streams; C5 a walk that cannot start is not enumerated), one correction gated on its own (C4 the set tests N4 into the
next seat), and two questions for his word (Q1 what a node buys: budget 300 / plans in own-score order with the bound
as the stop / a plateau stop / the node's unit; Q2 R16 at the walk as a per-SEAT preference). Predicted: the cures meet
"tens of seconds" on the walk's own increment for four seeds of six; the admission floor (plan fidelity's) and the
budget x episode count are what remain. The lighting question is stated in one line for him.

Critique round folded (two critics: 0 FATAL, 6 MAJOR, 9 MINOR) and three adversarial reads of the byte-identity claims:
C3's two-bar window REFUTED with a concrete surface (D013 pairs a voice pair's consecutive simultaneities at any
distance) and corrected; C2 and C1 not refuted, their build details folded. E012 applied: the confirming composes are
four (fugue4 C 1, sinfonia C 2, fugue4 Am 1, sinfonia Am 1).

Also in the worktree, uncommitted: `tools/fortspinnung/walk_run.py capture` passes `walk_workers=1` (the brief's owed fix).
Nothing committed; his word asked on Q1/Q2 and on committing the design.
