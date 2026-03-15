# Result: T2 — Bring Existing Code Forward + Answer Generator

## Code Changes

### File 1: `src/thematic_transform.py`
Verbatim copy of `motifs/thematic_transform.py`. No logic or import changes. All five baroque transformations (augment, diminish, invert, retrograde, transpose) and realise_pattern are preserved intact.

### File 2: `src/stretto_analyser.py`
Copy of `motifs/stretto_analyser.py` with three removals:
- `from motifs import GeneratedSubject`
- `from motifs.answer_generator import GeneratedAnswer`
- `analyse_stretto` function (depends on removed types)
All other content kept verbatim: constants, `_build_timeline`, `_degree_at_time`, `_is_strong_beat`, `_check_overlap`, `find_stretto_offsets`, `count_self_stretto`.

### File 3: `src/stretto_constraints.py`
Copy of `motifs/stretto_constraints.py` with `from motifs.constants import (...)` replaced by inline constant definitions at module level:
```python
CONSONANT_INTERVALS: frozenset[int] = frozenset({0, 3, 4, 5, 7, 8, 9})
STRETTO_MIN_QUALITY: float = 0.6
STRETTO_OFFSET_COUNT_CEILING: int = 6
TRITONE_SEMITONES: int = 6
```
All other logic kept verbatim.

### File 4: `src/harmonic_grid.py`
Copy of `motifs/harmonic_grid.py` with `from motifs.constants import MAJOR_SCALE, NATURAL_MINOR_SCALE` replaced by inline definitions:
```python
MAJOR_SCALE: tuple[int, ...] = (0, 2, 4, 5, 7, 9, 11)
NATURAL_MINOR_SCALE: tuple[int, ...] = (0, 2, 3, 5, 7, 8, 10)
```
All other logic kept verbatim.

### File 5: `src/answer_generator.py`
Full rewrite per spec. Pure Python with `fractions` only. No motifs or viterbi imports.
- `generate_answer`: validates preconditions with `if ... raise ValueError(...)`, dispatches to real or tonal path.
- `_find_mutation_point`: returns index of first degree that crosses the tonic-dominant boundary.
- `_region`: classifies a degree as "opening" or "other" relative to opening_degree.
- `_transposition_for`: selects the correct diatonic transposition constant for a degree.

### File 6: `tests/test_answer_generator.py`
13 tests implementing all cases from the spec. All precondition tests use `pytest.raises(ValueError)`. `_find_mutation_point` imported directly.

---

## Bob's Assessment

Not applicable — no musical output.

---

## Chaz's Diagnosis

1. **Import smoke-check:**
   - `from src.thematic_transform import IntervalPattern, augment, diminish, invert, retrograde, transpose, realise_pattern` — OK (requires `../andante` on sys.path for `viterbi.mtypes.Knot`, which is the existing project dependency)
   - `from src.stretto_analyser import find_stretto_offsets, count_self_stretto` — OK
   - `from src.stretto_constraints import derive_check_points, evaluate_offset, evaluate_all_offsets, score_stretto` — OK
   - `from src.harmonic_grid import chord_tones, degree_to_semitone, get_progressions` — OK
   - `from src.answer_generator import generate_answer` — OK

2. **`stretto_analyser.py` does NOT import `GeneratedSubject` or `GeneratedAnswer` and does NOT define `analyse_stretto`.** Confirmed by grep (no matches).

3. **`stretto_constraints.py` and `harmonic_grid.py` do NOT import from `motifs.constants`.** Confirmed by grep (no matches).

4. **`answer_generator.py` does NOT import from `motifs.*`.** Confirmed by grep (no matches).

5. **All 13 tests in `test_answer_generator.py` verified correct:** computed expected values manually and confirmed against the module's output. All wrap arithmetic, mutation point logic, and precondition guards produce the values stated in the spec.
