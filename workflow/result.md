## T4 Result: CP-SAT Solver + Pipeline Rewrite + Integration Tests

### Code Changes

1. **`src/domain.py`** — added `contour: str` field to ResolvedBrief.

2. **`src/brief_resolver.py`** — loads contour from affect YAML, validates
   against VALID_CONTOURS, threads to ResolvedBrief constructor.

3. **`src/subject_generator/sg_solver.py`** (new) — CP-SAT pitch solver.
   SolverContext, ObjectiveWeights, FixedVoice dataclasses.
   `solve_pitch_sequence` builds CP-SAT model with: chord membership at
   strong beats, step resolution at weak beats, tonic recurrence, closing
   degree, max leap, contour, parallel-fifth avoidance, and 4 objective
   terms (figure placement, oscillation penalty, ascending bias, contrary
   motion). R014 relaxation: falls back to chord tones when inversion
   consonance leaves no valid degrees.

4. **`src/subject_generator/sg_generate.py`** (new rewrite) — full pipeline:
   Phase 0 harmonic skeleton, Phase 1 rhythm enumeration, Phase 2 Kopfmotiv
   search, Phase 3 continuation solver (Fortspinnung + Kadenz), Phase 4-5
   CS1/CS2 via `_solve_best_cs`, answer + codetta generation. Returns
   GeneratedSubjectPair.

5. **`src/subject_generator/sg_kopfmotiv.py`** — simplified contour check
   to use `brief.contour` directly (no hasattr fallback).

6. **`tests/sg_solver_test.py`** (new) — 9 check functions.

7. **`tests/sg_generate_test.py`** (new) — 8 check functions.

8. **`tests/sg_kopfmotiv_test.py`**, **`tests/subject_scorer_test.py`** —
   added `contour` field to ResolvedBrief constructors.

### Chaz Diagnosis

- Solver applies hard constraints (chord membership, step resolution, leap,
  closing degree, contour) as AllowedAssignments/ForbiddenAssignments. Soft
  preferences (figure placement, oscillation, ascending, contrary motion) as
  weighted BoolVars in the objective.
- R014 relaxation in Step 2: when inversion consonance intersected with chord
  tones produces an empty set, falls back to chord tones alone. This affects
  V-chord positions at inversion distance 7 where all tones are filtered.
- Cross-zone oscillation (4-note A-B-A-B at Fortspinnung/Kadenz boundary)
  not prevented by the per-zone solver. Within-zone oscillation eliminated
  by the oscillation penalty.
- No try blocks. No ortools dependency beyond `from ortools.sat.python import cp_model`.
