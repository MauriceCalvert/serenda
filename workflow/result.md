# Result: Pair-Design Integration

## Code Changes

### Phase A: Domain types and constants
- `src/domain.py`: Added `cs1_transform`, `cs2_transform`, `cell_catalogue` to `GeneratedSubjectPair`; added 5 pair-quality fields to `SubjectScore`
- `src/subject_generator/sg_constants.py`: Added pair quality thresholds, suspension weights, `TRANSFORM_SAFETY_ORDER`

### Phase B: New modules
- `src/subject_generator/sg_transform.py`: `TransformResult`, `apply_transform`, `apply_compound_transform`, `check_metric_accent`, `generate_cs_kopfmotiv_candidates` with pitch adjustment
- `src/subject_generator/sg_cells.py`: `Cell`, `CellCatalogue`, `build_cell_catalogue`, `count_fragment_yield`, `score_pair_sequenceability`

### Phase C: Solver and objective updates
- `src/subject_generator/sg_solver.py`: Added `suspension_chain_bonus`, `harmonic_direction_bonus` to `ObjectiveWeights` (default 0); added `allow_suspensions`, `suspension_types`, `variable_intervals`, `stretto_offsets`, `prefix_degrees` to `SolverContext` (all default off); suspension chain BoolVars in solver; prefix degree fixing with relaxed constraints
- `src/subject_generator/sg_objective.py`: Added `PairQualityScore` dataclass; `score_pair_quality` with solo melody, pair consonance, parallel detection, sequenceability, fragment yield

### Phase D: Pipeline update
- `src/subject_generator/sg_generate.py`: `_generate_countersubject` with transformation-guided kopfmotiv + hybrid rhythm body solver + CP-SAT fallback; cell catalogue construction; pair quality gate; updated `GeneratedSubjectPair` with new fields

### Phase E: Tests
- `tests/sg_transform_test.py`: 10 tests (all pass)
- `tests/sg_cells_test.py`: 5 tests (all pass)
- `tests/sg_objective_pair_test.py`: 3 tests
- `tests/sg_generate_test.py`: 10 new tests (invention + fugue code paths)

---

## Bob's Assessment

### Invention (C major, seed 42)

**Pass 1 -- What do I hear?**

The subject opens with a wide leap (1 up to 4, then back to 1) -- that's the kopfmotiv, a distinctive opening gesture with a fourth-then-fall shape. The CS enters with the same opening degree (1) then leaps to 5 before returning to 1 -- I can hear the kinship. The CS inverts the subject's upward fourth into a downward trajectory, stretched to half speed by the augmentation. That's good: the two voices have recognisably related openings but different rhythmic profiles.

The body of the CS (degrees 7, 5 against the subject's continuation) is slower, with longer note values. There is rhythmic independence -- the CS moves in half-notes where the subject runs in shorter values. The texture is not note-against-note.

However: the CS has only 5 notes against the subject's 8. The CS is very sparse. After the kopfmotiv gesture (1-5-1), the line descends to 7 then 5 -- a bare skeletal outline. I hear a contour but not a melody. It lacks internal shape or momentum in the continuation.

No suspension chains are audible. The fortspinnung zone is pure consonance -- no prepared dissonances, no tension-resolution cycles.

**Pass 2 -- Why?**

The inverted_augmentation transform is working correctly at the kopfmotiv: the subject's [1,4,1] becomes [1,5,1] with doubled durations. The intervallic relationship is audible. The augmentation creates the rhythmic independence (PR-029 satisfied). The body was solved by CP-SAT with kopfmotiv degrees fixed as prefix -- so the solver sees the junction and avoids parallels, but it only has 2 notes to work with in the body, giving it almost no room for melodic development.

### Fugue (A minor, seed 42)

**Pass 1 -- What do I hear?**

CS1 is a running scalar ascent (1-2-3-4-2-3-4-5-6-7) with accelerating rhythm -- short at the start, broadening. It does not sound like a transformation of the subject. It sounds like a generic rising scale. CS2 is the same degree pattern with reversed rhythm (broadening at the start, accelerating at the end). CS1 and CS2 are mirror images in rhythm but identical in pitch. I cannot hear the subject's material in either countersubject.

The three voices together produce consonant counterpoint (no clashes at strong beats). But there is no motivic relationship between subject and CS. The pair is harmonically correct but musically dead.

No suspensions are audible in either CS.

**Pass 2 -- Why?**

Both CS1 and CS2 used `cp_sat_fallback` -- no transformation-guided kopfmotiv was produced. The transformation pipeline failed for this subject (minor mode, different inversion distances [9, 11]). The CP-SAT fallback produces consonant but generic lines -- it satisfies consonance constraints but has no transformation-awareness objective.

### What's still wrong?

1. The CS body for the invention is too sparse (only 2 notes after the kopfmotiv).
2. The fugue falls back to pure CP-SAT, producing generic scalar CS with no motivic kinship.
3. No suspension chains appear in any output.
4. CS2 is identical to CS1 in degree content -- the second CS should differ.

---

## Chaz's Diagnosis

Bob says: "The CS body for the invention is too sparse (only 2 notes after the kopfmotiv)."
Cause: The augmented kopfmotiv consumes half the total duration (1 of 2 bars). The body solver enumerates rhythms for the remaining 1 bar, but with notes_per_bar=(2,4) (complementary), the body gets only 2-4 notes. The augmentation factor of 2x makes the kopfmotiv too long relative to the subject.
Location: `sg_generate.py:_generate_countersubject`, body_dur computation
Fix: When augmented kopfmotiv > 50% of total duration, try inverted_redistribution or inverted_same_rhythm instead (shorter kopfmotiv). Or cap augmented kopfmotiv at 1/3 of total duration.

Bob says: "The fugue falls back to pure CP-SAT, producing generic scalar CS."
Cause: `generate_cs_kopfmotiv_candidates` tries transforms against the subject kopfmotiv but consonance check at inversion_distances=[9, 11] is more restrictive. The combined_safe_intervals([9,11]) set is smaller, making more pitch adjustments necessary and exceeding the 1/3 threshold.
Location: `sg_transform.py:_adjust_for_consonance`, PITCH_ADJUSTMENT_MAX_FRACTION
Fix: For compound Jv (multiple distances), try relaxing PITCH_ADJUSTMENT_MAX_FRACTION to 1/2, or try more transforms with smaller kopfmotiv fragments.

Bob says: "No suspension chains appear in any output."
Cause: The suspension chain BoolVars are added to the model but the suspension_chain_bonus (40) competes with contrary_motion_bonus (30) and figure_weight (100). The solver prefers figure placement and contrary motion over suspensions because those weights dominate. Also, suspension requires d[k]==d[k-1] (held note) which conflicts with the weak-beat step resolution constraint that requires stepwise motion.
Location: `sg_solver.py:solve_pitch_sequence`, suspension chain objective terms
Fix: Increase SUSPENSION_CHAIN_BONUS or add a minimum-suspension constraint (at least 1 suspension in CS fortspinnung when allow_suspensions=True).

Bob says: "CS2 is identical to CS1 in degree content."
Cause: Both CS1 and CS2 use the same `_solve_best_cs_safe` function with similar parameters. The solver is deterministic with `num_workers=1`, and with similar constraints, it converges to the same optimal sequence.
Location: `sg_generate.py:_generate_countersubject` called twice with different fixed_voices but same objective
Fix: Add a diversity constraint: when solving CS2, forbid the exact degree sequence of CS1 (encode as ForbiddenAssignment on the full tuple), or penalise shared sub-sequences.
