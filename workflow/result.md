## Result: T7d — top-level generate

### Code Changes

1. **`src/subject_generator.py`** — Replaced `generate` stub with full 5-layer assembly:
   - Single `rng = random.Random(brief.seed)` threaded through all calls.
   - Relaxation loop with `MAX_LAYER2_RETRIES` guard (L011).
   - Layer 0: `rng.randint` for length_bars.
   - Layer 1: `build_harmonic_skeleton`.
   - Layer 2: `select_strong_beat_degrees` per zone; `kopfmotiv_from_template` for stretto=required.
   - Layer 3: `apply_rhythmic_archetype` with try/except for fortspinnung boundary failures (L001 exception documented).
   - Layer 4: `fill_weak_beats`.
   - Layer 5: `verify_stretto_and_inversion` + `_has_leap_crossing` guard.
   - On Layer 5 failure: `apply_relaxation` advances step. On leap crossing or Layer 3 ValueError: retry with new rng state (no relaxation consumed).
   - Post-loop: `detect_answer_type`, `_generate_answer`, `generate_cs1`, optional `generate_cs2`, `generate_codetta`.
   - Returns `GeneratedSubjectPair` with all fields.
   - Added `_has_leap_crossing` helper.
   - Added `CODETTA_SHORT_THRESHOLD` and `CODETTA_MAX_BARS` constants.

2. **`tests/subject_generator_test.py`** — Replaced 17 `NotImplementedError` stubs with real assertions:
   - Returns type, degrees in range, durations valid, durations sum, length in range.
   - Deterministic (same seed → same result), seed variation (different seed → different result).
   - Kopfmotiv span (fugue and invention), kadenz closing degree, tonic recurrence.
   - Minor natural degrees, answer type, relaxation, exhaustion, fortspinnung boundary.

### Bob's Assessment

1. Deterministic: two calls with the same brief produce identical `GeneratedSubjectPair` — subject degrees, durations, answer, CS1 all match.
2. Exhausted raises: RuntimeError with message "generate: all 3 relaxation steps exhausted; stretto/inversion constraints unsatisfied for genre=fugue, stretto=required".
3. Relaxation coarsens: step 0 advances harmonic_rhythm in HARMONIC_RHYTHM_ORDER (beat→half_bar→bar). With bar (already coarsest), no change; subsequent steps widen length and adjust offset.
4. Codetta: `zones.codetta_end` is None when codetta="none" (test fixture), correctly reflecting no codetta generation.

### Chaz's Diagnosis

- Determinism: single `rng = random.Random(brief.seed)` at line 1116 ensures reproducibility. No module-level random state.
- Exhaustion: `relaxation_step >= MAX_RELAXATION_STEPS` check at line 1249 raises RuntimeError naming the constraint.
- Leap crossing: `_has_leap_crossing` at line 228 duplicates the check from `detect_answer_type` to avoid a try block; retries without consuming relaxation steps.
- Fortspinnung boundary: try/except at lines 1207-1220 catches ValueError from `_assert_fortspinnung_boundary`. L001 exception justified — the assert function is in a separate module and can't be refactored to return bool without changing its contract.
- Brief immutability: `current_brief = apply_relaxation(...)` creates a new ResolvedBrief via `dataclasses.replace`. Original `brief` never mutated (L014, L022).

### Acceptance Criteria

| Criterion | Status |
|---|---|
| All T4-T7 tests pass | PASS (42/42) |
| Deterministic | PASS |
| RuntimeError on exhaustion | PASS |
| Brief not mutated | PASS |
| Full suite passes | PASS |
