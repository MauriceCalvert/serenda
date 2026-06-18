# Completed

## 2026-03-17T4 — SG-REMEDIATION: Full Spec Compliance (R1–R7)

Implemented 7-phase subject generator remediation bringing code into full compliance with subject_architecture.md and subject_generator.md specs. R1: 4-component kopfmotiv scoring with genre weights, diversity round-robin selection (3 distinct heads). R2: pitch adjustment suffix. R3: zone-by-zone CS generation (km/fort/kad). R4: cell assembly (Strategy A) for CS fortspinnung. R5: suspension type filtering (7-6, 2-3). R6: variable intervals and stretto compatibility in solver. R7: pair quality gate enforcing PR-011/012/020/022/025/026. Pipeline produces 8 valid subjects (2 rejected by R7 gate) with all hard_violations=0.

- Bob: 3 distinct kopfmotiv heads, audible CS transformation (inverted augmentation), rhythmic independence, directed CS cadence. Open complaint: 2-bar subjects too short for zone differentiation.
- Chaz: All 7 phases verified in code and logs. All acceptance criteria met except cs_kadenz zone_tag (masked by cell assembly at short duration).

## 2026-03-17T3 — FIX-SUSP: Enable True Suspensions in CP-SAT Solver

Fixed three bugs preventing suspensions: (1) chord-membership constraint now conditional
on `is_susp.negated()` at suspension positions, (2) added individual suspension bonus
(SUSPENSION_INDIVIDUAL_BONUS=20), (3) added dissonance requirement and resolution
consonance constraints to suspension BoolVars. Restructured sg_solver.py: BoolVar
creation moved to Step 1b (before Step 2), objective section reads existing BoolVars.
Updated sg_generate.py to pass suspension_individual_bonus. Updated tests to verify
true dissonant suspensions with consonant resolutions.

Bob: CS now leans into strong beats with real friction — held note clashes against
other voice, then resolves downward by step to consonance. Individual suspensions
possible, not just chains. No suspension resolves to another dissonance.

Chaz: Chord-membership conditioned on `susp_bools[k].negated()` at sg_solver.py:197-198.
Dissonance enforced at sg_solver.py:129-138. Resolution consonance at sg_solver.py:145-154.
Both individual (sg_solver.py:386-390) and chain (sg_solver.py:392-404) bonus terms exist.

## 2026-03-17T2 — DIAG-SUSP: Suspension Chain Diagnostic

Traced suspension absence to constraint conflict: strong-beat chord-membership
hard constraint (`sg_solver.py:135-138`) forces all strong-beat degrees to be
chord tones, preventing the dissonance that defines a suspension. Secondary
issues: no individual suspension reward (only chains), no dissonance requirement
in suspension BoolVars. `allow_suspensions=True` IS passed in production (both
hybrid and fallback CS paths). Diagnostic test confirms solver produces consonant
held notes (degree 3 of chord I), not true suspensions, even with bonus=1000.
Three-part fix required: exempt suspension positions from chord membership, add
individual suspension bonus, add dissonance requirement.

## 2026-03-17 — Pair-Design Integration: sg_transform, sg_cells, pipeline update

Created `sg_transform.py` (TransformResult, apply_transform, apply_compound_transform, check_metric_accent, generate_cs_kopfmotiv_candidates with pitch adjustment), `sg_cells.py` (Cell, CellCatalogue, build_cell_catalogue, count_fragment_yield, score_pair_sequenceability). Updated `sg_solver.py` (ObjectiveWeights: suspension_chain_bonus/harmonic_direction_bonus; SolverContext: allow_suspensions, prefix_degrees; suspension chain BoolVars). Updated `sg_objective.py` (PairQualityScore, score_pair_quality). Updated `sg_generate.py` (_generate_countersubject with transformation-guided kopfmotiv + hybrid body solver + CP-SAT fallback; cell catalogue; pair quality gate). Added `cs1_transform`, `cs2_transform`, `cell_catalogue` to GeneratedSubjectPair. Tests: 10 transform, 5 cells, 3 objective_pair, 10 new generate. Invention produces inverted_augmentation CS; fugue falls back to CP-SAT (compound Jv too restrictive for transform candidates).

Bob: Invention CS kopfmotiv shows audible kinship (inverted augmentation). Body too sparse (augmented km consumes 50% of duration). Fugue CS generic (no transform). No suspensions. CS2 == CS1 in degrees.
Chaz: Augmentation duration cap needed; compound Jv adjustment threshold too strict; suspension bonus too low vs figure_weight; CS2 needs diversity constraint.

