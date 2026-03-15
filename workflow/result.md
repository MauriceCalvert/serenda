# T6 Result: Layer 5, Templates, Relaxation

## Code Changes

### `src/subject_generator.py`

**New imports:** `dataclasses.replace`, `stretto_constraints.evaluate_offset`,
`answer_generator.generate_answer`.

**New constants:** `SLOTS_PER_WHOLE_NOTE`, `CHECKER_OCTAVE`,
`KOPFMOTIV_BASE_UNIT`, `HARMONIC_RHYTHM_ORDER`.

**New helpers:**
- `_is_consonant_at_all_distances(degree, distances)` — wires to existing
  `_combined_safe_intervals` and `CONSONANT_INTERVAL_CLASSES` per the
  user's directive. Checks `(degree - 1) % 7` against the intersection
  of safe interval sets across all distances.
- `_is_strong_beat_onset(onset, metre)` — strong beat identification
  using beat-index parity (beats 1 and 3 in 4/4).
- `_duration_to_slots(dur)` — Fraction-to-X2-tick-slot conversion.
- `_degree_to_midi(degree, mode)` — degree-to-MIDI for stretto checker.

**Implemented functions:**

1. `verify_stretto_and_inversion` — Check A iterates all degrees, checks
   consonance at strong beats via `_is_consonant_at_all_distances`.
   Check B (when stretto required/expected) converts to MIDI + slots,
   calls `stretto_constraints.evaluate_offset` for subject-vs-subject
   and subject-vs-tonal-answer. Uses `answer_generator.generate_answer`
   to produce tonal answer degrees.

2. `kopfmotiv_from_template` — random walk from `opening_degree` using
   moves from `SAFE_STEP_INTERVALS + SAFE_LEAP_INTERVALS`. Enforces
   span ≤ `KOPFMOTIV_SPAN_FUGUE`, direction change, and closing on
   tonic/dominant chord tone. Bounded by `MAX_LAYER2_RETRIES`.

3. `apply_relaxation` — three steps using `dataclasses.replace` on
   frozen `ResolvedBrief`. Step 0: coarsen harmonic_rhythm via
   `HARMONIC_RHYTHM_ORDER`. Step 1: widen `subject_length_bars[1]`.
   Step 2: increase `stretto_offset` + `kopfmotiv_length` by one beat.
   Raises `RuntimeError` at step ≥ `MAX_RELAXATION_STEPS`.

### `tests/subject_generator_test.py`

- Updated `check_kopfmotiv_from_template_span` → `test_kopfmotiv_from_template_span`
  (now actually tests the function).
- Added `test_kopfmotiv_from_template_direction_change`.
- Added `test_verify_stretto_returns_true_for_consonant_degrees`.
- Added `test_verify_stretto_rejects_dissonant_degree`.
- Added `test_apply_relaxation_coarsens_rhythm`.
- Added `test_apply_relaxation_widens_length`.
- Added `test_apply_relaxation_increases_offset`.
- Added `test_apply_relaxation_overflow_raises`.

## Bob's Assessment

No pipeline output to evaluate — T6 functions are structural (verification,
template generation, relaxation protocol). The generated Kopfmotiv
`[1, 3, 2, 1]` is a clean scalar figure: tonic→mediant→supertonic→tonic,
4-semitone span, with one direction change. Compact and directionally
varied — credible as a fugue head.

## Chaz's Diagnosis

- `_is_consonant_at_all_distances` correctly wires to existing
  `_safe_intervals_for_distance` and `CONSONANT_INTERVAL_CLASSES`
  rather than duplicating the §11 table. No new table introduced.
- `verify_stretto_and_inversion` delegates pitch-space stretto checking
  to `stretto_constraints.evaluate_offset` (T2 code), avoiding
  re-implementation of parallel-detection logic.
- `apply_relaxation` uses `dataclasses.replace` to maintain frozen
  dataclass invariant (L022). The `kopfmotiv_length` and
  `stretto_offset` are updated together per §15.
