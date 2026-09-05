## 2026-09-03 (15:20) — SG gesture-first: design grounded + head-first (resolved-leap selection) landed

Gesture-first subject generation: the design doc grounded in the corpus, and STEP 1 (head-first)
built + feasibility-proven. Worktree s/sg-gesture-first.

DESIGN (docs/Tier3_Design/subject_gesture_first.md, now committed): restores the retired
subject_generator.md character layer (Kopf->Fortspinnung->Kadenz + figure-placement) ON the DCP
legal set. Grounded with measured corpus numbers: head3 bland-peak 71% / resolved-leap SHOULDER
10.5% / distinctive-rhythm 41%; the line is 78% leap/skip bars vs 14% scale (the DCP step-objective
rewards the 14% minority = backwards). Forks settled by operator ruling: heads SELECT-from-shoulder
(not frequency), tails FIGURE-PLACEMENT hard-constraint (not runs), head-first scope. #0118 recorded
in the rejected section: the gesture_grammar NOTE ENGINE (gesture_stream) was ear-rejected ("modern
player improvising Bach"), so gesture_grammar is a coarse prior NOT a note engine -- sampling a
distribution != developing a motif (the shared failure of G2, the DCP objective, and gesture_stream).

STEP 1 -- HEAD SELECTOR (counterpoint/head_gesture.py, M008-clean 55 SLOC): selects a RESOLVED-LEAP
shape (a diatonic 4th+ with a step-back recovery -- the (0,3,2)/(0,7,6)/(0,-3,-2) class) on a
DISTINCTIVE (non-uniform) opening rhythm, from subject_geometry.yaml's head_source; ranked by
kopfmotiv_interest (a rank key, never a gate), assembled with head_pool's round-robin + direction
alternation. Additive behind --head-source {enumerated,gesture} (env SG_HEAD_SOURCE, default
enumerated, worker-inherited). head.py/head_pool.py UNTOUCHED -> enumerated path byte-identical.

GATE: 5 head_gesture fixtures + dcp plumbing pass; lawcheck clean; M008 measured. FEASIBILITY PROBE
(1-bar major, 20 units, same seeds, per_mode_limit 40) answered fork 3:
  enumerated: 2406 invertible, 42 GRAIL   (byte-identical to the prior run -> default unchanged)
  gesture:    1801 invertible, 60 GRAIL
Characterful heads invert LESS (-25%, as the design predicted) but reach the TOP prize far MORE
(+43% grails) -> SELECTION regime, feasible (1801 is an ample library). Gesture demos are 100%
resolved-leap on distinctive rhythms (vs enumerated 74%/14% uniform), incl. [0,5,4,3,2] = BWV775's
sixth-leap-resolved-by-run cell. Demos d:\downloads\serenda\gesture_ab\{enumerated,gesture}.

HONEST LIMIT / NEXT: the tail is still a run (figure-placement = STEP 3, the harder build, gated
behind this step). Head-first fixes the head only. STEP 3 (fortspinnung: the tail spins the head's
leap-cell) is the operator's core complaint and the next session; then Kadenz; then the ruler floor.
