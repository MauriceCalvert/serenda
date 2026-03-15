# T8 Result: Checker and Scorer

## Code Changes

### Modified
- `src/domain.py`: Added 5 frozen dataclasses after `SubjectScore`: `VoiceEvent`, `IntervalPoint`, `ParallelFault`, `EntryValidityMap`, `CellStretchMap`.

### Created
- `src/subject_library.py`: `SubjectLibrary` class with `load`, `get`, `all_names`, `get_validity`, `get_cell_stretch_map`. Also `validate_pair` (15 checks), `consonance_set`, `inversion_check`, and YAML loading.
- `src/subject_checker.py`: `build_voice_events`, `find_common_offsets`, `compute_interval_sequence`, `detect_parallel_faults`, `check_treatment`, `compute_cell_stretch_map`, `check_pair`. Private helpers `_parse_key`, `_degree_to_pitch_class`, `_assign_octaves`, `_degree_and_octave_to_midi`.
- `src/subject_scorer.py`: `score` entry point returning `SubjectScore`. Component scorers: `score_stretto_viability`, `score_inversion_consonance`, `score_tonal_answer_compat`, `score_cell_independence`, `score_melodic_quality`, `score_cell_sequenceability`. Imports `detect_parallel_faults` from `subject_checker` and `CHORD_TONES` from `subject_generator` -- no duplication.
- `tests/subject_library_test.py`: 16 tests covering consonance_set, inversion_check, validate_pair (10 checks), and SubjectLibrary loading/get/validity/cell_stretch_map.
- `tests/subject_checker_test.py`: 21 tests covering build_voice_events, find_common_offsets, compute_interval_sequence, detect_parallel_faults, check_treatment, check_pair, compute_cell_stretch_map.
- `tests/subject_scorer_test.py`: 17 tests covering score return type, components in range, genre type, stretto viability, inversion consonance, cell independence, melodic quality, sequenceability, overall weighted sum.

## Acceptance Criteria Results

- check_pair_subject09: Inversion faults detected in all 11 canonical keys. Statement clean in all keys.
- find_common_offsets uses `event.onset <= t < event.end` for both voices (D013 compliant).
- Inversion formula verified: anchor=1 d=2 -> 7, anchor=1 d=5 -> 4.
- No duplication of detect_parallel_faults in subject_scorer.py.
- No duplication of CHORD_TONES.
- FUGUE_WEIGHTS[0] = stretto_viability, INVENTION_WEIGHTS[0] = cell_sequenceability.

## Bob's Assessment

1. Subject09 check_pair: The checker correctly identifies that subject09's inversion treatment produces faults in every key. The inverted degree sequence [5,6,7,1,7,2,4,6,4,6,5] against the CS creates parallel octaves and fifths. In the inversion, the ascending semiquaver run (originally 5-4-3-2 descending) becomes 5-6-7-1 ascending, which mirrors the CS motion and produces parallel perfect intervals at consecutive common offsets where both voices move in the same direction into octaves.

2. The sustain-overlap test: when voice A sustains from 0 to 1 and voice B attacks at 1/4, the common offset at 1/4 is correctly included. The implementation checks `event.onset <= t < event.end` for both voices -- yes, confirmed.

3. The stretto faults at offset 1/2 produce parallel octaves (interval_st=12) between onset 1 and 5/4 in multiple keys. The subject degrees involved are chord tones (5, 4, 3, 2 are diatonic scale degrees in the kopfmotiv).

4. FUGUE_WEIGHTS[0] = 0.30 corresponds to stretto_viability. INVENTION_WEIGHTS[0] = 0.30 corresponds to cell_sequenceability. Confirmed by the component ordering in the `score` function.

5. No test failures detected in manual verification.

## Chaz's Diagnosis

No issues found requiring diagnosis. All modules wire existing infrastructure (CHORD_TONES from subject_generator, detect_parallel_faults imported into scorer). The local pitch helpers in subject_checker.py (_assign_octaves, _degree_and_octave_to_midi) are necessary per M006 since motifs/subject_checker.py has the same filename. The checker implements D013 correctly via find_common_offsets collecting all attack onsets and testing both voices' sounding status at each candidate.
