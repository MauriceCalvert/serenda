# Subject Generator Remediation Plan

**Date:** 2026-03-17
**Status:** The CP-SAT pipeline runs and produces output. But the output
deviates from the design (subject_architecture.md) and spec
(subject_generator.md, Tier3) in ten structural ways. This plan brings
the code into compliance, phase by phase.

**Dependency order is strict.** Each phase depends on prior phases.
Do not reorder. Each phase is a self-contained brief for Claude Code.

---

## Deviation summary

| # | Gap | Severity | Phase |
|---|-----|----------|-------|
| D1 | Top-N selection ignores kopfmotiv diversity | HIGH | R1 |
| D2 | Kopfmotiv scoring uses ad-hoc n_distinct_durations instead of spec's 4-component transform utility | HIGH | R1 |
| D3 | Per-genre priority weighting not applied in ranking | HIGH | R1 |
| D4 | CS zone structure collapsed — no separate kadenz, no motivic liquidation | HIGH | R3 |
| D5 | CS kopfmotiv has no pitch adjustment fallback | MED | R2 |
| D6 | Cell assembly (Strategy A) for CS fortspinnung not implemented | HIGH | R4 |
| D7 | Suspension chain support declared but not wired in solver | MED | R5 |
| D8 | Stretto compatibility of CS not checked (PR-043) | HIGH | R6 |
| D9 | Variable intervals (Taneyev §6.5) not implemented | MED | R6 |
| D10 | Pair quality gate is advisory (hard_violations logged, not enforced) | HIGH | R7 |

---

## Phase R1 — Kopfmotiv scoring and top-N diversity

**Musical goal.** Different kopfmotiv heads should produce different subjects.
Currently all 10 output subjects share the same head because scoring is
degenerate and selection is first-come-first-served.

**What is wrong.**

1. `score_kopfmotiv` in sg_objective.py computes `n_distinct_durations` (not
   in the spec) instead of the spec's four components: `n_clean_stretto_offsets`,
   `n_clean_inversion_keys`, `n_transposable_levels`, `fragmentation_score`.
   The existing functions `count_clean_stretto_offsets`,
   `count_clean_inversion_keys`, `count_transposable_levels`, and
   `compute_fragmentation_score` exist but their results are not stored in
   KopfmotivCandidate.score as a weighted sum using the per-genre priority
   table (subject_architecture.md §18.9).

2. `rank_candidates` does not weight by genre. The spec says fugue genres
   weight stretto viability highest; invention genres weight sequenceability
   highest. The code sorts by total score only.

3. `generate_n` in sg_generate.py sorts `all_subjects` by `km.score` alone.
   When multiple kopfmotiv candidates score identically, the first-enumerated
   candidate fills all N slots. The spec's Phase 3 collects all feasible
   triples and selects the best — but "best" must account for diversity
   across kopfmotiv heads, not just raw score.

**What to fix.**

File: `sg_objective.py`
- `score_kopfmotiv`: compute the weighted total using all four spec
  components. Drop `n_distinct_durations`. Weight table:

  Invention (stretto: optional or none):
    sequenceability (n_transposable_levels): 0.40
    inversion keys: 0.25
    fragmentation: 0.20
    stretto offsets: 0.15

  Fugue (stretto: required or expected):
    stretto offsets: 0.40
    inversion keys: 0.25
    fragmentation: 0.20
    sequenceability: 0.15

  Each component is normalised to [0, 1] before weighting. Normalisation:
  divide by the theoretical maximum (stretto offsets: kopfmotiv note count;
  inversion keys: len(CANONICAL_KEYS); transposable levels: 5; fragmentation: 1).

- `rank_candidates`: accept `genre_type` parameter (already present).
  Apply the weights above when sorting. Already partially implemented
  but not using the weight table.

File: `sg_generate.py`
- `generate_n`: after collecting `all_subjects`, replace the simple
  score-sort with diversity-aware selection:

  1. Group subjects by kopfmotiv degree tuple.
  2. Round-robin across groups (highest-scoring subject from each group
     in turn) until top_n is filled.
  3. Within each group, sort by CP-SAT objective value (the solver's
     objective for the fort+kad continuation), not km.score.

  This guarantees that if 3 kopfmotiv candidates survive Phase 2, the
  top 10 subjects include representatives of all 3 heads (assuming
  each has at least one feasible continuation).

File: `sg_constants.py`
- Remove: n/a (n_distinct_durations is a field, not a constant).
- No new constants needed; weights go in sg_objective.py as module-level
  dicts.

**Tests to add/update.**

- `test_score_kopfmotiv_uses_four_components`: verify that the returned
  KopfmotivCandidate.score changes when stretto offsets or transposable
  levels change.
- `test_rank_candidates_invention_prefers_sequence`: for an invention
  genre_type, a candidate with higher n_transposable_levels but lower
  n_clean_stretto_offsets must rank above the reverse.
- `test_rank_candidates_fugue_prefers_stretto`: vice versa.
- `test_generate_n_diversity`: with 3 kopfmotiv candidates each having
  feasible continuations, `generate_n(top_n=9)` returns at least 3
  subjects from each head.

**Files modified:** sg_objective.py, sg_generate.py, sg_constants.py (minor),
tests/sg_objective_test.py, tests/sg_generate_test.py.

---

## Phase R2 — CS kopfmotiv pitch adjustment

**Musical goal.** When the safest transformation (inverted augmentation)
produces a CS kopfmotiv that clashes at 1–2 strong beats, nudge those
pitches by one diatonic step rather than rejecting the entire transform
and falling through to a less safe one.

**What is wrong.** `generate_cs_kopfmotiv_candidates` in sg_transform.py
applies the transform, checks consonance, and either accepts or rejects
wholesale. The spec (subject_architecture.md §21 Phase 4b step 4) says:
fix consonant degrees, let dissonant ones vary by ±1 with contour
preservation, reject if >1/3 of notes need adjustment (PR-038).

**What to fix.**

File: `sg_transform.py`
- In `generate_cs_kopfmotiv_candidates`, after consonance check fails:
  1. Identify which strong-beat degrees are dissonant.
  2. If count > ceil(len(degrees) * PITCH_ADJUSTMENT_MAX_FRACTION), skip.
  3. Otherwise, for each dissonant degree, try degree ± 1 (two candidates).
     Check: (a) new degree is consonant at all Jv values,
     (b) contour preserved (sign of interval to neighbours unchanged).
  4. If all dissonant degrees can be fixed, emit the adjusted candidate
     with `transform_name` suffixed `"_adjusted"`.

This is a small combinatorial search (at most 2^k where k ≤ n/3),
not a CP-SAT problem. Brute-force is fine for k ≤ 3.

**Tests.**
- `test_pitch_adjustment_fixes_one_clash`: a transform with one
  dissonant strong beat is adjusted and accepted.
- `test_pitch_adjustment_rejects_too_many`: a transform needing >1/3
  adjustment is rejected.
- `test_pitch_adjustment_preserves_contour`: adjustment that would
  reverse an interval direction is rejected.

**Files modified:** sg_transform.py, tests/sg_transform_test.py.

---

## Phase R3 — CS zone-by-zone generation

**Musical goal.** The CS should exhibit motivic liquidation: the kopfmotiv
zone is motivically strict (recognisable transform of subject head), the
fortspinnung zone is freer, the kadenz zone may use conventional cadential
formulae. Currently the entire CS body after the kopfmotiv is solved as
one undifferentiated block.

**What is wrong.** `_generate_countersubject` in sg_generate.py generates
the CS kopfmotiv by transformation (correct), then solves the entire
remaining body as a single CP-SAT problem tagged `"cs_fortspinnung"`.
There is no separate CS kadenz phase. The spec (subject_architecture.md
§21 Phase 4c, 4d) says:

- CS fortspinnung: Strategy A (cell assembly) then Strategy B (CP-SAT).
- CS kadenz: conventional cadential formula first, CP-SAT fallback.
- Assembly: concatenate three zones, check step connection at boundaries.

**What to fix.**

File: `sg_generate.py`
- Split `_generate_countersubject` into three zone solves:

  1. **CS kopfmotiv** (existing, unchanged): transformation-guided,
     with R2's pitch adjustment.

  2. **CS fortspinnung**: solve only the fortspinnung-aligned portion.
     Zone onset = kopfmotiv duration. Zone duration = subject's
     fortspinnung duration. Fixed voices include the subject (full)
     plus any prior CS voices (full). The kopfmotiv degrees are passed
     as `prefix_degrees` so the solver sees the junction.

     Rhythm candidates: enumerate for the fortspinnung zone duration
     only, using complementary notes_per_bar. Pre-filter by
     complementarity. Solve each.

  3. **CS kadenz**: solve the kadenz-aligned portion separately.
     Zone onset = kopfmotiv + fortspinnung duration. Zone duration =
     subject's kadenz duration. Closing degree constraint: the CS
     kadenz must end on a cadentially appropriate degree (degree that
     forms a consonant interval with the subject's closing degree at
     all Jv values). Contour: descending (cadential broadening in the
     CS voice too).

     The CS fortspinnung result is passed as `prefix_degrees` so the
     solver sees the fort→kad junction.

  4. **Assembly**: concatenate km_degrees + fort_degrees + kad_degrees.
     Assert step connection at each boundary: |last_of_zone_k -
     first_of_zone_k+1| ≤ 2 (diatonic). If violated, try the next
     best fort or kad solution.

- The existing hybrid path (km transform + single body solve) becomes
  the fallback when zone-by-zone assembly fails for all candidates.

**Tests.**
- `test_cs_has_three_zones`: verify that the returned CS degrees can
  be split at the zone boundaries and each zone was solved independently
  (check by verifying different zone_tags in diagnostic logs, or by
  checking that the CS kadenz closing degree is cadentially appropriate).
- `test_cs_zone_boundary_step_connection`: verify |last fort - first kad| ≤ 2.

**Files modified:** sg_generate.py, tests/sg_generate_test.py.

---

## Phase R4 — Cell assembly for CS (Strategy A)

**Musical goal.** The CS should reuse material from the cell catalogue
where possible, creating motivic coherence between subject, CS, and
future episodes. Currently the catalogue is built but never consulted
for CS construction.

**What is wrong.** The spec (subject_architecture.md §18.5, §21 Phase
4c Strategy A) says: for each subject zone, search the cell catalogue
for cells or chains that span the zone duration, check consonance, apply
pitch adjustment, select the best. `find_cells_for_zone` and
`adjust_cell_pitches` do not exist in sg_cells.py.

**What to fix.**

File: `sg_cells.py`
- Add `CellChain` dataclass (spec: frozen, fields: cells, total_duration,
  boundary_smoothness, source_diversity).

- Add `find_cells_for_zone`:
  ```
  def find_cells_for_zone(
      catalogue: CellCatalogue,
      zone_duration: Fraction,
      subject_degrees: list[int],
      subject_durations: list[Fraction],
      zone_onset: Fraction,
      harmonic_slots: list[str],
      inversion_distances: list[int],
      mode: str,
      metre: tuple[int, int],
  ) -> list[tuple[Cell | CellChain, float]]:
  ```
  Logic:
  1. Filter cells whose total duration == zone_duration.
  2. For each, check strong-beat consonance against the subject at
     zone_onset alignment, at all Jv values.
  3. If 1–2 pitches clash, call `adjust_cell_pitches`.
  4. If adjustment fraction > PITCH_ADJUSTMENT_MAX_FRACTION, reject.
  5. Score survivors by: contrary motion count + consonance quality.
  6. Also try chains of 2 cells that sum to zone_duration. Score by
     boundary smoothness (PR-039) and source diversity (PR-041).
  7. Return sorted by quality descending.

- Add `adjust_cell_pitches`:
  ```
  def adjust_cell_pitches(
      cell_degrees: tuple[int, ...],
      subject_degrees: list[int],
      zone_onset: Fraction,
      cell_durations: tuple[Fraction, ...],
      harmonic_slots: list[str],
      inversion_distances: list[int],
      mode: str,
      metre: tuple[int, int],
  ) -> tuple[int, ...] | None:
  ```
  Logic: identify dissonant strong-beat degrees. For each, try ±1.
  Check contour preservation (interval sign). If all fixable and
  count ≤ ceil(n * PITCH_ADJUSTMENT_MAX_FRACTION), return adjusted
  degrees. Else None.

- Add `chains` field to CellCatalogue. `build_cell_catalogue` builds
  chains for standard zone durations.

File: `sg_generate.py`
- In the zone-by-zone CS generation (R3), try Strategy A before
  Strategy B for the fortspinnung zone:
  1. Call `find_cells_for_zone` with the fortspinnung zone.
  2. If any result has quality above a threshold, use it.
  3. Otherwise fall through to CP-SAT (Strategy B, existing code).

**Tests.**
- `test_find_cells_returns_matching_duration`: only cells with the
  correct total duration are returned.
- `test_adjust_cell_pitches_fixes_one`: a cell with one dissonant
  degree is adjusted by ±1.
- `test_adjust_cell_pitches_rejects_contour_break`: adjustment that
  reverses interval sign returns None.
- `test_cell_chain_boundary_smoothness`: a chain of two cells with
  a step connection scores higher than one with a leap.

**Files modified:** sg_cells.py, sg_generate.py, tests/sg_cells_test.py,
tests/sg_generate_test.py.

---

## Phase R5 — Suspension chain support in solver

**Musical goal.** For affects with `rhythmic_archetype: suspensive`
(Klage, Seufzer), the CS fortspinnung should contain linked
preparation-dissonance-resolution cycles. These drive the voice
forward with inherent syncopation (Principle 1: tension and release).
Currently the solver has the fields but no logic.

**What is wrong.** `SolverContext.allow_suspensions` and
`suspension_types` are passed through to `solve_pitch_sequence`, but
the solver body contains no BoolVar gating for suspension patterns.
The spec (subject_generator.md, sg_solver.py section) describes the
full model: `is_suspension[k]` BoolVars, preparation/dissonance/
resolution constraints via OnlyEnforceIf, chain bonus in objective.

**What to fix.**

File: `sg_solver.py`
- In `solve_pitch_sequence`, when `ctx.allow_suspensions` is True and
  `ctx.fixed_voices` is non-empty:

  For each strong-beat index k (where k > 0 and k < n-1):
  1. Create `is_susp_k = model.NewBoolVar(f"susp_{k}")`.
  2. When `is_susp_k` is True (OnlyEnforceIf):
     - `d[k] == d[k-1]` (held note = preparation tie).
     - `d[k+1] == d[k] - 1` (resolution down by step).
       Use degree_distance wrapping for the 7→1 boundary.
     - The interval between d[k] and the fixed voice's sounding
       degree at this onset must be one of the allowed suspension
       intervals. For `suspension_types = {"7-6"}`: interval mod 7
       == 6. For `{"2-3"}`: interval mod 7 == 1.
  3. When `is_susp_k` is False: standard consonance applies (already
     encoded).
  4. Objective: for each pair (k, k+2) where both are strong beats:
     `chain_k = is_susp_k AND is_susp_{k+2}`.
     Add `chain_k * suspension_chain_bonus` to objective.
     Also add `is_susp_k * suspension_individual_bonus`.

  This does not change the model when `allow_suspensions` is False
  (default). No BoolVars are created; no objective terms added.

**Tests.**
- `test_suspension_chain_in_cs`: build a SolverContext with
  allow_suspensions=True, suspension_types={"7-6"}, a fixed voice
  that creates the conditions for a 7-6 suspension. Verify the
  solution contains a held note resolving down by step.
- `test_no_suspension_when_disabled`: same setup with
  allow_suspensions=False. Verify no held-note pattern.

**Files modified:** sg_solver.py, tests/sg_solver_test.py.

---

## Phase R6 — Stretto compatibility and variable intervals

**Musical goal.** The CS must work not just against the subject at
offset 0, but against a new subject entry at each viable stretto
offset (PR-043). Without this check, stretto entries in the finished
piece will produce parallel fifths.

Variable intervals (Taneyev §6.5) are intervals that are consonant
in the original position but dissonant after inversion. Treating them
as freely consonant produces faults when voices swap.

**What is wrong.**

1. `_generate_countersubject` never populates `stretto_offsets` in the
   SolverContext. The solver therefore never checks CS vs incoming
   subject at stretto.

2. `variable_intervals` is a field in SolverContext but is never
   populated and the solver does not use it.

**What to fix.**

File: `sg_solver.py`
- When `ctx.stretto_offsets` is not None and not empty:
  For each stretto offset, compute which CS note indices overlap with
  the incoming subject entry. At each pair of consecutive overlap
  positions, forbid parallel perfect intervals between (CS degree,
  incoming subject degree). Encode as ForbiddenAssignments on d[k]
  given the subject's known degrees at the offset.

- When `ctx.variable_intervals` is not empty:
  At strong beats, exclude variable intervals from the allowed set
  unless the note is a suspension (gated by is_susp_k from R5).
  Variable intervals for Jv=-7: {4} (fifth, becomes fourth).
  Variable intervals for Jv=-9: computed from the interval table.

File: `sg_generate.py`
- In `_generate_countersubject`, populate `stretto_offsets` from
  `brief.stretto_offset` (when stretto is not "none"). Pass the
  subject's degree sequence so the solver can compute overlap.

- Populate `variable_intervals` from the inversion distances.
  For Jv=-7: frozenset({4}). Compute for other Jv values using
  the interval table in sg_harmony.py.

File: `sg_harmony.py`
- Add `compute_variable_intervals(distances: list[int]) -> frozenset[int]`:
  for each Jv, find intervals m where m is consonant but m+Jv is
  dissonant (or vice versa). Return the union.

**Tests.**
- `test_cs_stretto_no_parallels`: generate a CS with stretto_offsets
  populated. At each offset, manually check that no parallel fifths
  or octaves exist between CS and the incoming subject.
- `test_variable_intervals_excluded_at_strong_beats`: with Jv=-7,
  a fifth (interval 4) on a strong beat should be forbidden.
- `test_variable_intervals_allowed_as_suspension`: with Jv=-7 and
  allow_suspensions=True, a prepared fifth on a strong beat that
  resolves to a sixth is accepted.
- `test_compute_variable_intervals_jv7`: verify returns frozenset({4}).

**Files modified:** sg_solver.py, sg_generate.py, sg_harmony.py,
tests/sg_solver_test.py, tests/sg_harmony_test.py.

---

## Phase R7 — Pair quality gate enforcement

**Musical goal.** The pair quality assessment is the system's
substitute for a human ear. If it says there are hard violations,
the pair must be rejected — not logged and shipped.

**What is wrong.** `score_pair_quality` is called and logged, but
`hard_violations=1` appears on every pair in the output and no
subject is rejected. The spec says hard_violations must be 0 for
a pair to pass.

**What to fix.**

This phase must come last because the hard violations are caused
by the missing checks in R1–R6. Enforcing the gate before those
phases are complete would reject every subject.

File: `sg_generate.py`
- In `generate_n`, after CS generation and pair quality scoring:
  if `pair_score.hard_violations > 0`, skip this subject (do not
  add to results). Log the violation count and the specific
  violations.

- If all subjects are skipped, fall through to relaxation (existing
  path). The relaxation protocol is the correct response to "no
  valid pair exists under current constraints."

File: `sg_objective.py`
- `score_pair_quality`: ensure `hard_violations` counts exactly the
  PR-classified hard rules. Currently must audit which checks are
  mapped to hard violations. The spec (pair_rules.md) lists 23 hard
  rules (PR-001 through PR-023 subset). Each must map to a specific
  check in the scoring function. Any check that is not yet implemented
  must be added or explicitly noted as deferred with a comment citing
  the PR number.

  Known hard rules that must be checked:
  - PR-011: no parallel fifths at common offsets.
  - PR-012: no parallel octaves at common offsets.
  - PR-020: at Jv=-7, no fifths on strong beats.
  - PR-022: variable intervals treated as dissonant.
  - PR-025: no transposition+same rhythm (forbidden transform).
  - PR-026: complementarity >= COMPLEMENTARITY_MIN.
  - PR-056: invertibility — pair works in both positions.

  Any hard rule not yet checkable (e.g. PR-043 stretto compat before
  R6 is done) should be excluded from hard_violations count until its
  phase is implemented.

**Tests.**
- `test_hard_violations_block_output`: construct a pair with a known
  parallel fifth. Verify `generate_n` does not include it in results.
- `test_zero_violations_passes`: construct a clean pair. Verify it
  appears in results.

**Files modified:** sg_generate.py, sg_objective.py,
tests/sg_generate_test.py, tests/sg_objective_test.py.

---

## Execution order and dependencies

```
R1  Kopfmotiv scoring + top-N diversity     (no dependencies)
R2  CS kopfmotiv pitch adjustment           (no dependencies)
R3  CS zone-by-zone generation              (depends on R2)
R4  Cell assembly for CS                    (depends on R3)
R5  Suspension chain support                (no dependencies)
R6  Stretto compat + variable intervals     (depends on R5)
R7  Pair quality gate                       (depends on R1–R6)
```

R1, R2, and R5 are independent and can run in parallel.
R3 requires R2. R4 requires R3. R6 requires R5. R7 is last.

**Critical path:** R2 → R3 → R4 → R7.

**After R7:** rerun `subject_writer.py --genre invention --n 10` and
compare output against the deviation table above. Every "HIGH" row
must be resolved. Log results to completed.md.

---

## What this plan does NOT cover

These are known gaps recorded in todo.md that are outside the subject
generator remediation scope:

- Affect YAML cleanup (old monolithic affects.yaml still has dead code).
- Episode planner bugs (G8 threshold, F2 index, F3 duration units).
- PedalSpec implementation.
- Counterpoint checker (cross-section boundary faults).
- Stub codebase and structural test suite.

These remain on the roadmap and are not blocked by this plan.
