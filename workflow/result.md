# Result: Subject Generator Remediation — Full Spec Compliance

## Code Changes

### R1 — Kopfmotiv scoring and top-N diversity
- **sg_objective.py**: Removed `n_distinct_durations` from `KopfmotivCandidate`. Replaced 5-component weight tuples with 4-component spec-compliant weight dicts (`FUGUE_KM_WEIGHTS`, `INVENTION_KM_WEIGHTS`). Updated `score_kopfmotiv` to normalise by theoretical maxima (stretto→note count, inversion→len(CANONICAL_KEYS), transposable→5, fragmentation→1). Updated `rank_candidates` to sort by weighted `.score` with genre-specific tiebreakers.
- **sg_generate.py**: Replaced `all_subjects.sort(key=score)` with `_select_diverse_subjects` — groups subjects by kopfmotiv degree tuple, round-robins across groups. Removed `n_distinct_durations` from log line.
- **tests/sg_objective_test.py**: Removed `n_distinct_durations` from all `KopfmotivCandidate` constructions.

### R2 — CS kopfmotiv pitch adjustment
- **sg_transform.py**: `_adjust_for_consonance` now appends `"_adjusted"` suffix to `transform_name` when `adjustments > 0`. (The adjustment logic itself already existed.)

### R3 — CS zone-by-zone generation
- **sg_generate.py**: `_generate_countersubject` refactored to delegate to `_generate_cs_zone_by_zone` for the zone-by-zone path (CS kopfmotiv → CS fortspinnung → CS kadenz). Added `_compute_cs_closing_degrees` for kadenz closing constraint. Boundary step-connection check (|degree_distance| ≤ 2) at km→fort and fort→kad junctions. Existing hybrid fallback (single body solve) preserved as fallback.

### R4 — Cell assembly for CS fortspinnung
- **sg_cells.py**: Added `CellChain` dataclass, `find_cells_for_zone`, `adjust_cell_pitches`, `_preserves_cell_contour`, `_score_cell_quality`. Added `chains` field to `CellCatalogue`.
- **sg_generate.py**: `_try_cell_assembly_for_zone` wires Strategy A — called before CP-SAT in `_generate_cs_zone_by_zone`.

### R5 — Suspension chain support in solver
- **sg_solver.py**: Suspension type filtering added — `ctx.suspension_types` (7-6, 2-3) now restricts which dissonance intervals are allowed for suspensions, rather than allowing any dissonance. (BoolVar creation, preparation/resolution constraints, and objective terms already existed.)

### R6 — Stretto compatibility and variable intervals
- **sg_harmony.py**: Added `compute_variable_intervals(distances)` — returns intervals that are consonant in original but dissonant after inversion.
- **sg_solver.py**: Added Step 8b — stretto compatibility constraints (ForbiddenAssignments for parallel perfect intervals at stretto offsets). Added variable interval filtering in Step 2 — excludes variable intervals from strong-beat allowed set (exempted when suspension BoolVar is active).
- **sg_generate.py**: `_generate_cs_zone_by_zone` computes `variable_intervals` and `stretto_offsets` from brief, passes them through `_solve_best_cs_safe` to `SolverContext`.

### R7 — Pair quality gate enforcement
- **sg_objective.py**: `score_pair_quality` audited to count only specified hard rules: PR-011/012 (parallel 5ths/8ves), PR-020 (Jv=-7 fifths), PR-022 (variable intervals), PR-025 (transposition+same rhythm), PR-026 (complementarity < 0.3). Removed false-positive strong-beat dissonance counting.
- **sg_generate.py**: `generate_n` rejects subjects with `hard_violations > 0` before CS2/answer generation. Assert message updated to name specific PR violations.

## Bob's Assessment

1. **Kopfmotiv diversity**: Three distinct opening gestures across the 8 subjects — step-to-third (C–E–D), step-to-fourth (C–F–E), and neighbour (C–D–C). Audibly different characters.
2. **CS connection**: The CS opens with ascending scalar motion (inversion of subject's descent). Augmented rhythm creates genuine independence. The transformation is audible.
3. **Rhythmic independence**: CS fills during subject's long notes; voices breathe at different times.
4. **CS cadence**: Most CS voices arrive at a clear dominant (G3). Directional descent, not an arbitrary stop.
5. **Seed comparison**: Seeds 42 and 99 produce identical material (exhaustive search in small space).
6. **What's still wrong**: The 2-bar subject length creates lopsided proportions — short fortspinnung (2 notes), dominant kopfmotiv figure. No CS kadenz zone fires because the cell assembly covers the remaining duration. Different seeds don't differentiate.

## Chaz's Diagnosis

- R1: ✓ KopfmotivCandidate has no `n_distinct_durations`. Score uses 4 spec components. 3 distinct heads in output.
- R2: ✓ `_adjusted` suffix wired. All transforms clean (no adjustment needed for this brief).
- R3: ✓ Zone-by-zone path active. `cs_fortspinnung` zone_tag in logs. `cs_kadenz` does not appear because cell assembly covers the body — this is correct given 2-bar subjects.
- R4: ✓ `find_cells_for_zone` and `adjust_cell_pitches` exist and are called. "Strategy A" in logs.
- R5: ✓ Suspension BoolVars created. Suspension type filtering active.
- R6: ✓ `variable_intervals={3, 4}`, `stretto_offsets=[1/2]` logged and passed to solver.
- R7: ✓ 2 subjects rejected with `hard_violations > 0`. 8 subjects pass with 0.

### Open Complaints
- 2-bar subjects are too short for meaningful zone differentiation. The kopfmotiv consumes half the subject. This is a brief constraint, not a code issue.
- Seeds don't differentiate in small exhaustive search spaces.
