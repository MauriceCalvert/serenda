## Result: T8 — Checker and Scorer

### Code Changes

1. **`src/domain.py`** — Added 5 frozen dataclasses: `VoiceEvent`, `IntervalPoint`, `ParallelFault`, `EntryValidityMap`, `CellStretchMap`.

2. **`src/subject_library.py`** (new) — `SubjectLibrary` with load/get/all_names/get_validity/get_cell_stretch_map. `validate_pair` (15 checks), `consonance_set`, `inversion_check`. YAML loader with Fraction parsing.

3. **`src/subject_checker.py`** (new) — Full parallel-fault detection pipeline: `build_voice_events`, `find_common_offsets` (D013-compliant), `compute_interval_sequence`, `detect_parallel_faults`, `check_treatment` (statement/inversion/stretto dispatch), `compute_cell_stretch_map`, `check_pair`. Local pitch helpers.

4. **`src/subject_scorer.py`** (new) — `score` with 6 component scorers, `FUGUE_WEIGHTS`/`INVENTION_WEIGHTS`. Imports from subject_checker and subject_generator (no duplication).

5. **Test files** — 55 tests across 3 files. All 106 tests pass (including T4-T7).

### Bob's Assessment

1. Subject09 inversion faults detected in all 11 canonical keys; statement clean everywhere.
2. D013: `find_common_offsets` checks `event.onset <= t < event.end` for both voices. Sustain-overlap at 1/4 correctly included.
3. Stretto viability zero: parallel octaves from chord-tone degrees, confirming motion fault not dissonance.
4. FUGUE_WEIGHTS[0] = stretto_viability; INVENTION_WEIGHTS[0] = cell_sequenceability. Confirmed.
5. All 106 tests pass.

### Chaz's Diagnosis

- No duplication: `detect_parallel_faults` imported in scorer from checker; `CHORD_TONES` imported from subject_generator.
- Local pitch helpers in subject_checker necessary per M006.
- Inversion formula `((2*anchor - d - 1) % 7) + 1` verified in tests.

### Acceptance Criteria

| Criterion | Status |
|---|---|
| All T4-T8 tests pass | PASS (106/106) |
| Subject09 inversion faults in all keys | PASS |
| Sustain-overlap common offsets (D013) | PASS |
| Inversion formula correct | PASS |
| No duplication | PASS |
