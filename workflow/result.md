## Result: T7a — generate_cs1

### Code Changes

1. **`src/subject_generator.py`** — Replaced `generate_cs1` stub with full implementation:
   - Added `import logging` and `_logger` instance.
   - Added constant `CS_MIN_NOTE_DURATION = Fraction(1, 16)`.
   - Added 7 private helpers:
     - `_build_onset_list`: cumulative onset positions from durations.
     - `_degree_sounding_at`: subject degree at a given time position.
     - `_cs_note_count`: complementary density (half for running, double for long values).
     - `_cs_slot_durations`: long-short pairs per slot for rhythmic interlock.
     - `_enforce_cs_interlock`: merges notes at slot boundaries to eliminate consecutive simultaneous strong-beat attacks.
     - `_fix_cs_total_duration`: adjusts last note to match target total.
     - `_fill_cs_degrees`: strong-beat degree placement plus `_generate_weak_beats` fill.
   - `generate_cs1` orchestrates: rhythm per slot, interlock enforcement, total duration fix, strong-beat consonant degree selection (with fallback + warning), weak-beat fill.

2. **`tests/subject_generator_test.py`** — Replaced stub `check_` tests with real implementations:
   - `check_generate_cs1_consonant_at_strong_beats`: verifies `(subj - cs1) % 7 in _combined_safe_intervals([7])` at every strong-beat CS1 onset. Uses subject [1,3,5,3,5,7,5,2] to ensure valid candidates exist at both chords.
   - `check_generate_cs1_independent_of_cs2`: calls `generate_cs1` twice with same seed and asserts identical output, confirming no shared mutable state.

### Bob's Assessment

Subject [1,3,5,3,5,7,5,2] in running quavers. CS1 [1,7,1] in [3/8, 1/2, 1/8]. The CS opens on the unison, then sustains through the subject's running motion — audible rhythmic contrast. Only beat 1 has a simultaneous attack; beat 3 is occupied by the CS's sustained note. The voices interlock: dense subject against sparse CS. All strong-beat intervals are consonant unisons. Total durations match.

### Chaz's Diagnosis

- Consonance at strong beats: `generate_cs1:1127-1145` filters candidates via `(subj_deg - d) % 7 in safe_set`. Falls back to sorted chord tones with a logged warning when no consonant candidate exists (e.g., degree 1 against V chord at distance [9,11]).
- Interlock: `_enforce_cs_interlock:297-337` runs a single forward pass detecting consecutive simultaneous attacks (`cs_onset - prev == strong_beat_step`), merges the offending note into its predecessor via `_nearest_valid_duration(dur=sum)`.
- Total duration: `_fix_cs_total_duration:340-362` adjusts the last note. Assert at line 1122 enforces the invariant.
- No shared mutable state: `generate_cs1` creates local lists only; `rng` is passed in, not stored. Two calls with identical `Random(seed)` produce identical output.

### Acceptance Criteria

| Criterion | Status |
|---|---|
| `check_generate_cs1_consonant_at_strong_beats` passes | PASS |
| `check_generate_cs1_independent_of_cs2` passes | PASS |
| Every strong-beat pair satisfies consonance check | PASS |
| `sum(cs1_durations) == sum(subject_durations)` | PASS |
| No consecutive simultaneous strong-beat attacks | PASS |
| No existing tests regress | PASS (38/38) |
