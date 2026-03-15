# T4 Result — Subject generator stubs

## Code changes

### Created: `src/subject_generator.py`

- 7 constants at module level with exact names, types, and values from spec.
- 13 stub functions in alphabetical order, each with:
  - Correct signature and full type hints from spec.
  - One parameter per line (law style).
  - Single-line docstring.
  - Body: `raise NotImplementedError`.
  - No blank lines inside body.
- Imports: `random`, `Fraction`, `GeneratedSubjectPair`, `ResolvedBrief`, `SubjectZones`.

### Created: `tests/subject_generator_test.py`

- File named per project convention (`*_test.py`); functions prefixed `check_` per `pytest.ini`.
- Two fixtures: `minimal_invention_brief` (2-voice invention, C major) and `minimal_fugue_brief`
  (3-voice fugue, C major, stretto=required). Both construct `ResolvedBrief` directly;
  no `brief_resolver` import.
- 25 tests covering all cases from spec:
  - 21 use `pytest.raises(NotImplementedError)` -- all PASS.
  - 4 call `detect_answer_type` / `compute_zone_boundaries` directly (per spec instruction)
    -- FAIL with `NotImplementedError` as expected.
- All arguments in test calls passed by keyword (L020).

## Bob's assessment

Nothing to hear. This is structural scaffolding only. The vocabulary is correct -- the function
names and constants reflect actual fugue craft (Kopfmotiv span limits, tonic recurrence,
tonal/real answer detection). No sound produced.

## Chaz's diagnosis

- Import clean: module imports without error.
- 13 functions present with correct names and signatures.
- 7 constants correct in name, type, and value.
- 25 tests collected; zero ImportError/TypeError/AttributeError.
- Full suite: 35 passed, 4 failed (new, all NotImplementedError from direct-call tests).
- No regressions.

Pass criteria satisfied.
