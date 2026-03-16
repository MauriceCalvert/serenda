# Comprehensive Analysis: Subject Generator, Checker, Scorer, and Library Specifications and Tests

## Overview

This document summarizes four interconnected modules for baroque subject generation and validation: subject_generator, subject_checker, subject_scorer, and subject_library. It includes all specifications (from Tier3_Specs), their test requirements, and the actual test implementations.

---

## 1. SUBJECT_GENERATOR SPECIFICATION

**File:** `docs/Tier3_Specs/subject_generator.md`
**Line Count:** 592 lines

### Responsibility
Generate a baroque subject and its answer from a ResolvedBrief. Implements the five-layer generation model and the relaxation protocol. Returns a GeneratedSubjectPair.

### Key Constants
- `MAX_LAYER2_RETRIES: int = 200`
- `MAX_RELAXATION_STEPS: int = 3`
- `KOPFMOTIV_SPAN_FUGUE: int = 5` semitones
- `KOPFMOTIV_SPAN_INV: int = 9` semitones
- `SAFE_STEP_INTERVALS: tuple[int, ...] = (1, 2)` diatonic steps
- `SAFE_LEAP_INTERVALS: tuple[int, ...] = (3, 4)` diatonic leaps
- `TONIC_MAX_RECURRENCE: int = 2`
- `DENSITY_BASE_DURATION: dict[str, Fraction]` mapping density to note durations

### Major Functions
1. **`generate(brief: ResolvedBrief) -> GeneratedSubjectPair`**: Entry point. Runs five-layer model with relaxation protocol.
2. **`build_harmonic_skeleton(brief, length_bars, rng) -> list[str]`**: Layer 1. Assigns implied chords to harmonic-rhythm slots.
3. **`select_strong_beat_degrees(brief, harmonic_slots, zone_onset, zone_end, zone, rng) -> list[int]`**: Layer 2. Selects degrees at metrical strong beats with consonance checks.
4. **`apply_rhythmic_archetype(brief, length_bars, zone_note_counts, rng) -> dict[str, list[Fraction]]`**: Layer 3. Fills beat grid with note durations per zone.
5. **`fill_weak_beats(brief, strong_degrees, rhythm_grid, harmonic_slots, rng) -> tuple[list[int], list[Fraction]]`**: Layer 4. Maps anchors to dense grid and fills gaps with passing/neighbour tones.
6. **`verify_stretto_and_inversion(brief, degrees, durations, kopfmotiv_end_idx) -> bool`**: Layer 5. Checks inversion consonance and stretto compatibility.
7. **`kopfmotiv_from_template(brief, opening_degree, rng) -> list[int]`**: Generates Kopfmotiv from pre-verified templates for required stretto.
8. **`generate_cs1(brief, subject_degrees, subject_durations, harmonic_slots, rng) -> tuple[list[int], list[Fraction]]`**: Generates CS1 against subject with full consonance check.
9. **`generate_cs2(brief, subject_degrees, subject_durations, cs1_degrees, cs1_durations, harmonic_slots, rng) -> tuple[list[int], list[Fraction]]`**: Generates CS2 against subject and CS1 simultaneously.
10. **`generate_codetta(brief, kadenz_last_degree, answer_opening_degree, rng) -> tuple[list[int], list[Fraction]] | None`**: Generates codetta stepwise bridge when required.
11. **`apply_relaxation(brief, step) -> ResolvedBrief`**: Applies relaxation steps (0: coarsen harmony, 1: widen length, 2: increase stretto_offset).
12. **`compute_zone_boundaries(brief, length_bars) -> SubjectZones`**: Computes zone endpoints for kopfmotiv, fortspinnung, kadenz, codetta.
13. **`detect_answer_type(degrees, opening_degree) -> tuple[str, list[tuple[int, int]]]`**: Determines answer as "real" or "tonal" with mutations.

### Test Functions (24 total)
- `test_generate_returns_type`: Return type is GeneratedSubjectPair
- `test_generate_degrees_in_range`: All degrees in [1, 7]
- `test_generate_durations_valid`: All durations in VALID_DURATIONS
- `test_generate_durations_sum_to_bars`: Duration sum is whole bars
- `test_generate_subject_length_in_range`: Total bars within brief.subject_length_bars
- `test_generate_deterministic`: Same seed produces identical pairs
- `test_generate_seed_variation`: Different seeds produce different sequences
- `test_generate_kopfmotiv_span_fugue`: Kopfmotiv span <= KOPFMOTIV_SPAN_FUGUE for stretto=required
- `test_generate_kopfmotiv_span_invention`: Kopfmotiv span <= KOPFMOTIV_SPAN_INV for stretto=optional
- `test_generate_kadenz_closing_degree`: Final Kadenz degree is 2 or 5 (or 1 when modulating)
- `test_generate_tonic_recurrence`: Degree 1 appears at most TONIC_MAX_RECURRENCE times in non-cadential body
- `test_generate_minor_natural_degrees`: Degrees 6, 7 not raised in minor except at Kadenz
- `test_generate_answer_type_real`: Real answer type when no tonic-dominant boundary crossing
- `test_generate_answer_type_tonal`: Tonal answer type with mutations when boundary is crossed
- `test_generate_relaxation_coarsens_harmonic_rhythm`: Relaxation protocol succeeds when needed
- `test_generate_exhausted_raises`: RuntimeError when constraints unsatisfiable after all relaxation steps
- `test_detect_answer_type_real`: [1,2,3,2,1] produces ("real", [])
- `test_detect_answer_type_tonal`: [1,2,3,4,5,4,5] crossing boundary produces ("tonal", mutations)
- `test_detect_answer_type_leap_crossing_raises`: Leap straddling 4-5 raises ValueError
- `test_compute_zone_boundaries_no_codetta`: Zone boundaries correct without codetta
- `test_kopfmotiv_from_template_span`: Template span <= KOPFMOTIV_SPAN_FUGUE
- `test_fortspinnung_has_internal_boundary`: Fortspinnung has internal strong-beat onset
- `test_generate_cs1_consonant_at_strong_beats`: CS1 consonant with subject at all strong beats
- `test_generate_cs2_consonant_all_distances`: CS2 consonant at all three distances simultaneously
- `test_generate_cs1_independent_of_cs2`: CS1 generation independent of CS2

---

## 2. SUBJECT_CHECKER SPECIFICATION

**File:** `docs/Tier3_Specs/subject_checker.md`
**Line Count:** 571 lines

### Responsibility
Detect parallel perfect intervals (unisons, fifths, octaves) between subject and CS at all (treatment, key, stretto_offset) combinations. Produces EntryValidityMap for skeleton planner.

### Reference Registers
- `CHECKER_LEAD_REGISTER: tuple[int, int] = (60, 74)` (C4 to D5)
- `CHECKER_CS_REGISTER: tuple[int, int] = (43, 57)` (G2 to A3)
- `PERFECT_INTERVALS_MOD12: frozenset[int] = frozenset({0, 7})`

### Data Types
1. **`VoiceEvent`**: frozen dataclass with onset, end, degree, midi
2. **`IntervalPoint`**: frozen dataclass with onset, interval_st, dir_a, dir_b
3. **`ParallelFault`**: frozen dataclass with onset_from, onset_to, interval_st, treatment, key, stretto_offset
4. **`EntryValidityMap`**: frozen dataclass with faults tuple

### Major Functions
1. **`build_voice_events(degrees, durations, onset_offset, key, reference_reg) -> list[VoiceEvent]`**: Builds event sequence for one voice with MIDI pitches.
2. **`find_common_offsets(events_a, events_b) -> list[Fraction]`**: Finds all time points where both voices simultaneously sound.
3. **`compute_interval_sequence(events_a, events_b, common_offsets) -> list[IntervalPoint]`**: Computes interval and direction at each common offset.
4. **`detect_parallel_faults(points, treatment, key, stretto_offset) -> list[ParallelFault]`**: Detects parallel perfect intervals between consecutive offsets.
5. **`check_treatment(pair, treatment, key, stretto_offset) -> list[ParallelFault]`**: Checks one treatment (statement, inversion, stretto) in one key.
6. **`compute_cell_stretch_map(pair) -> CellStretchMap`**: Computes safe (transposition, delay) pairs for cell A and cell B.
7. **`check_pair(pair, keys) -> EntryValidityMap`**: Runs check_treatment for all treatment/key/offset combinations.

### Integration Points
- `SubjectLibrary.get_validity(name: str) -> EntryValidityMap`
- `SubjectLibrary.get_cell_stretch_map(name: str) -> CellStretchMap`
- Skeleton planner queries faults to avoid faulty combinations

### Test Functions (26 total)
Tests cover: build_voice_events (basic, onset_offset), find_common_offsets (simultaneous, sustain_overlap, no_overlap), compute_interval_sequence (octave, fifth), detect_parallel_faults (octaves, fifths, contrary motion, fourths, diminished fifths), check_treatment (statement parallel octave, inversion detects fault, stretto no_overlap), check_pair (subject09 with multiple keys), compute_cell_stretch_map (returns_type, cell_a_nonempty, cell_a_rejects_parallels, cell_b_none_when_short, subject09), library methods (get_validity, get_validity_unknown, get_cell_stretch_map, get_cell_stretch_map_unknown)

---

## 3. SUBJECT_SCORER SPECIFICATION

**File:** `docs/Tier3_Specs/subject_scorer.md`
**Line Count:** 265 lines

### Responsibility
Assess a GeneratedSubjectPair using per-genre priority table. Returns SubjectScore. Does not generate or modify.

### Constants
- `FUGUE_WEIGHTS: tuple[float, ...] = (0.30, 0.25, 0.20, 0.12, 0.08, 0.05)`
  - Priority: stretto_viability, inversion_consonance, tonal_answer_compat, cell_independence, melodic_quality, cell_sequenceability
- `INVENTION_WEIGHTS: tuple[float, ...] = (0.30, 0.25, 0.18, 0.12, 0.10, 0.05)`
  - Priority: cell_sequenceability, inversion_consonance, harmonic_clarity, cell_independence, melodic_quality, stretto_viability
- `MIN_CELL_B_LENGTH: Fraction = Fraction(1, 4)`
- `MIN_INDEPENDENCE_THRESHOLD: float = 0.50`

### Major Functions
1. **`score(pair: GeneratedSubjectPair, brief: ResolvedBrief) -> SubjectScore`**: Main entry point. Computes all components and weighted overall.
2. **`score_stretto_viability(pair, brief) -> float`**: 1.0 if Kopfmotiv passes stretto checks, 0.0 otherwise.
3. **`score_inversion_consonance(pair, brief) -> float`**: Fraction of strong-beat positions consonant at all inversion_distances simultaneously.
4. **`score_tonal_answer_compat(pair, brief, genre_type) -> float`**: For fugue: 1.0 if tonal answer Kopfmotiv passes stretto. For invention: fraction of strong beats that are unambiguous chord tones.
5. **`score_cell_independence(pair) -> float`**: Measures diatonic interval difference and rhythmic distinction between Kopfmotiv (cell A) and secondary cell (cell B). Returns 0.0 if cell B too short.
6. **`score_melodic_quality(pair, brief) -> float`**: Penalizes augmented/diminished intervals not resolved, consecutive same-direction leaps, monotony (>4 steps), and narrow range (<4 semitones).
7. **`score_cell_sequenceability(pair, brief) -> float`**: Tests transposition by diatonic third and fifth for parallel-fault-free sequencing. Returns 1.0 (both clean), 0.5 (one clean), 0.0 (both faulty).

### Test Functions (17 total)
Tests cover: score returns type and overall in [0,1], all components in [0,1], genre_type (fugue, invention), stretto_viability (perfect, zero, none_stretto), inversion_consonance (all_safe, partial), cell_independence (identical_cells, distinct_cells, cell_b_too_short), melodic_quality (penalises_augmented, clean), cell_sequenceability (both_clean, one_clean), overall_weighted (fugue and invention)

---

## 4. SUBJECT_LIBRARY SPECIFICATION

**File:** `docs/Tier3_Specs/subject_library.md`
**Line Count:** 156 lines

### Responsibility
Load, store, and validate SubjectPair objects. Enforce invertibility skeleton invariant. Provide access by name. Store EntryValidityMap and CellStretchMap from checker.

### Data Source
- `data/subjects/*.yaml`: Subject pair files, one per subject
- `data/subject_gestures/*.yaml`: For future subject generation

### Major Functions
1. **`SubjectLibrary.load(path: Path) -> SubjectLibrary`**: Reads all *.yaml files from path directory. Returns populated library.
2. **`SubjectLibrary.all_names() -> list[str]`**: Returns sorted list of all loaded subject names.
3. **`SubjectLibrary.get(name: str) -> SubjectPair`**: Returns named SubjectPair. Raises KeyError if not found.
4. **`SubjectLibrary.get_validity(name: str) -> EntryValidityMap`**: Returns cached EntryValidityMap (computed at load time).
5. **`SubjectLibrary.get_cell_stretch_map(name: str) -> CellStretchMap`**: Returns cached CellStretchMap (computed at load time).
6. **`validate_pair(pair: SubjectPair) -> None`**: Comprehensive validation with 15 checks:
   - inversion_interval in {7, 9, 11}
   - answer_type in {"tonal", "real"}
   - subject_degrees and cs_degrees lengths match their durations
   - All degrees in [1, 7]
   - Subject durations sum to whole bars
   - CS durations sum equals subject durations sum
   - Skeleton entries have valid consonant intervals
   - Skeleton entries satisfy inverted consonance
   - harmonic_annotation has one entry per bar
   - tonal_answer_mutations within bounds
   - stretto_offsets quality in [0.0, 1.0]
   - stretto_offsets beat offset > 0 and < subject duration
   - cs2 fields all None or all non-None
   - cs2 fields (when present) follow same validation rules
7. **`consonance_set(inversion_interval: int) -> frozenset[int]`**: Returns valid vertical intervals (mod 7) for given inversion distance.
   - For 7 (octave) or 9 (tenth): {0, 2, 4, 5}
   - For 11 (twelfth): {0, 2, 4}
8. **`inversion_check(vertical: int, inversion_distance: int) -> bool`**: Returns True if both vertical and inverted vertical are in consonance_set.

### Test Functions (22 total)
Tests cover: consonance_set (octave, tenth, twelfth, bad_interval), inversion_check (valid_third, invalid_fourth), validate_pair (good, bad_inversion_interval, mismatched_lengths, degree_out_of_range, skeleton_fourth, inversion_breaks_consonance, stretto_quality_out_of_range, stretto_offset_zero, cs2_partial_none, cs2_all_none, cs2_full), SubjectLibrary (load_and_get, get_unknown, get_validity, get_validity_unknown, get_cell_stretch_map, get_cell_stretch_map_unknown)

---

## 5. SUBJECT_GENERATOR TEST FILE

**File:** `tests/subject_generator_test.py`
**Line Count:** 863 lines

### Imports
```python
import random
from fractions import Fraction
from src.domain import InstrumentProfile, IntervalVocabulary, ResolvedBrief
from src.subject_generator import (
    _combined_safe_intervals, _degree_distance, _is_strong_beat_onset,
    apply_relaxation, compute_zone_boundaries, detect_answer_type, generate,
    generate_codetta, generate_cs1, generate_cs2, KOPFMOTIV_SPAN_FUGUE,
    kopfmotiv_from_template, MAJOR_SEMITONES, MAX_RELAXATION_STEPS,
    VALID_DURATIONS, verify_stretto_and_inversion
)
```

### Fixtures
- `minimal_invention_brief()`: 2-voice invention in C major, stretto=optional
- `minimal_fugue_brief()`: 3-voice fugue in C major, stretto=required, inversion_distances=[9, 11]

### Test Classes/Functions (32 check functions + 2 pytest functions)
All test functions named with `check_` prefix except:
- `test_kopfmotiv_from_template_span`
- `test_kopfmotiv_from_template_direction_change`
- `test_verify_stretto_returns_true_for_consonant_degrees`
- `test_verify_stretto_rejects_dissonant_degree`
- `test_apply_relaxation_coarsens_rhythm`
- `test_apply_relaxation_widens_length`
- `test_apply_relaxation_increases_offset`
- `test_apply_relaxation_overflow_raises`

Tests validate all aspects of: generate (returns type, degrees, durations, length, determinism, seed variation, Kopfmotiv span, Kadenz closing, tonic recurrence, minor natural degrees, answer types, relaxation, exhaustion), detect_answer_type (real, tonal, leap_crossing_raises), compute_zone_boundaries, generate_codetta (required_stepwise, none_returns_none, optional_already_prepared, optional_generates_when_needed), kopfmotiv_from_template (span, direction_change), verify_stretto_and_inversion, apply_relaxation, CS1 and CS2 generation (consonance at strong beats, all distances, independence)

---

## 6. SUBJECT_CHECKER TEST FILE

**File:** `tests/subject_checker_test.py`
**Line Count:** 409 lines

### Imports
```python
import logging
from fractions import Fraction
from pathlib import Path
from src.domain import (
    CellStretchMap, EntryValidityMap, IntervalPoint, ParallelFault, SubjectPair, VoiceEvent
)
from src.subject_checker import (
    CHECKER_CS_REGISTER, CHECKER_LEAD_REGISTER, build_voice_events,
    check_pair as _check_pair, check_treatment as _check_treatment,
    compute_cell_stretch_map, compute_interval_sequence, detect_parallel_faults,
    find_common_offsets
)
from src.subject_library import _load_subject_pair_from_yaml
```

### Fixtures
- `subject09()`: Loads subject09 from YAML at data/subjects/subject09.yaml
- Helper: `_make_minimal_pair(**overrides)`: Creates minimal SubjectPair for testing

### Test Functions (17 check functions)
All named with `check_` prefix:
- build_voice_events tests: basic, onset_offset
- find_common_offsets tests: simultaneous, sustain_overlap, no_overlap
- compute_interval_sequence tests: octave, fifth
- detect_parallel_faults tests: parallel_octaves, parallel_fifths, no_fault_contrary, no_fault_fourth, no_fault_diminished_fifth
- check_treatment tests: statement_parallel_octave, inversion_detects_fault, stretto_no_overlap
- check_pair tests: subject09
- compute_cell_stretch_map tests: returns_type, cell_a_nonempty, cell_a_rejects_parallels, cell_b_none_when_short, subject09
- Library integration tests: get_validity, get_cell_stretch_map (with subject09 fixture)

---

## 7. SUBJECT_SCORER TEST FILE

**File:** `tests/subject_scorer_test.py`
**Line Count:** 407 lines

### Imports
```python
from fractions import Fraction
from src.domain import (
    GeneratedSubjectPair, InstrumentProfile, IntervalVocabulary,
    ResolvedBrief, SubjectScore, SubjectZones
)
from src.subject_scorer import (
    FUGUE_WEIGHTS, INVENTION_WEIGHTS, MIN_INDEPENDENCE_THRESHOLD, score,
    score_cell_independence, score_cell_sequenceability, score_inversion_consonance,
    score_melodic_quality, score_stretto_viability, score_tonal_answer_compat
)
```

### Fixtures
- `_make_brief(**overrides)`: Minimal ResolvedBrief (genre="fugue", stretto="required" by default)
- `_make_pair(**overrides)`: Minimal GeneratedSubjectPair with 8-note subject/CS
- `fugue_brief()`: Fixture with stretto="required"
- `invention_brief()`: Fixture with stretto="optional"
- `basic_pair()`: Minimal GeneratedSubjectPair

### Test Functions (17 check functions)
All named with `check_` prefix:
- score type tests: returns_type, overall_in_range, components_in_range
- genre_type tests: fugue, invention
- stretto_viability tests: perfect, zero, none_stretto
- inversion_consonance tests: all_safe, partial
- tonal_answer_compat tests: (covered in overall weighted)
- cell_independence tests: identical_cells, distinct_cells, cell_b_too_short
- melodic_quality tests: penalises_augmented, clean
- cell_sequenceability tests: both_clean, one_clean
- overall_weighted tests: fugue, invention (validates weighted sum)

---

## 8. SUBJECT_LIBRARY TEST FILE

**File:** `tests/subject_library_test.py`
**Line Count:** 227 lines

### Imports
```python
from fractions import Fraction
from pathlib import Path
from src.domain import SubjectPair, CellStretchMap, EntryValidityMap
from src.subject_library import (
    consonance_set, inversion_check, validate_pair, SubjectLibrary
)
```

### Fixtures
- `_make_valid_pair(**overrides)`: Minimal valid SubjectPair
- `valid_pair()`: Fixture from _make_valid_pair()
- `subject09_pair()`: Loads subject09 from YAML using _load_subject_pair_from_yaml

### Test Functions (22 check functions)
All named with `check_` prefix:
- consonance_set tests: octave, tenth, twelfth, bad_interval
- inversion_check tests: valid_third, invalid_fourth
- validate_pair tests: good, bad_inversion_interval, mismatched_lengths, degree_out_of_range, degree_eight, skeleton_fourth, inversion_breaks_consonance, stretto_quality_out_of_range, stretto_offset_zero, cs2_partial_none, cs2_all_none, cs2_full
- SubjectLibrary tests: load_and_get, get_unknown, get_validity, get_validity_unknown, get_cell_stretch_map, get_cell_stretch_map_unknown

---

## Summary of Test Coverage by Module

### subject_generator_test.py (32 tests)
Comprehensively covers: generation entry point, all five layers, Kopfmotiv span constraints, zone computation, answer type detection, relaxation protocol, CS1/CS2 generation, codetta generation, determinism and seed variation.

### subject_checker_test.py (17 tests)
Covers: event building with MIDI assignment, common offset finding, interval computation, parallel fault detection (octaves, fifths, contrary motion), treatment dispatch (statement, inversion, stretto), cell stretch mapping, library integration.

### subject_scorer_test.py (17 tests)
Covers: all six scoring components (stretto_viability, inversion_consonance, tonal_answer_compat, cell_independence, melodic_quality, cell_sequenceability), genre-specific weighting (fugue vs invention), overall score computation and validation.

### subject_library_test.py (22 tests)
Covers: consonance set validation, inversion check, comprehensive pair validation (15 checks), SubjectLibrary loading/access, cache management, CS2 field validation.

---

**Total Specification Lines:** 1,584 lines
**Total Test Lines:** 1,906 lines
**Total Test Functions:** 88 test functions across 4 test files

The specifications and tests form an integrated system for generating and validating baroque subject-answer-countersubject triplets, with comprehensive checking of harmonic consonance, parallel-motion faults, and voice-leading constraints at generation and registration time.
