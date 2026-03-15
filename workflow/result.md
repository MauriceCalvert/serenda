# Result: T1 — Infrastructure Types

## Code Changes

### Created `src/domain.py`
- Module-level constant `TREATMENT_VOCABULARY: frozenset[str]` (8 treatment strings).
- Comment block at top: degree convention, duration convention, key string convention.
- 15 frozen dataclasses in spec order: SubjectZones, IntervalVocabulary, InstrumentProfile,
  Note, Instrument, Scoring, SubjectPair, EntrySpec, EpisodeSpec, CadenceSpec,
  DramaturgicArc, FormalPlan, GeneratedSubjectPair, ResolvedBrief, SubjectScore.
- No logic, no methods, no conditionals. Pure data containers.
- All fields type-hinted. All dataclasses `frozen=True`. ASCII only.

### Created `src/key_journey_resolver.py`
- Module-level constants: PITCH_CLASS_SHARP, PITCH_CLASS_FLAT, ROMAN_OFFSETS (12 entries),
  SCOPE_LENGTHS, VALID_ROOTS, SHARP_KEYS.
- `resolve_journey(home_key, journey)`: validates inputs, parses root semitone from sharp or
  flat table, selects sharp/flat spelling via SHARP_KEYS membership, maps each label to a
  concrete key string.
- `truncate_journey(journey, scope)`: raises ValueError for unknown scope; returns prefix of
  length from SCOPE_LENGTHS (None = full list).

### Created `tests/test_key_journey_resolver.py`
- 14 tests total: 2 infrastructure stubs (test_init_empty, test_filenames_unique) + 12 from spec.
- `src/__init__.py` and `tests/__init__.py` already existed as empty files.

## Bob's Assessment
Not applicable — no musical output.

## Chaz's Diagnosis

1. **test_init_empty**: `src/__init__.py` is empty. `dir(src)` returns only dunder attributes.
   Test passes.

2. **test_filenames_unique**: `src/` contains `__init__.py`, `domain.py`,
   `key_journey_resolver.py` — all distinct basenames. Test passes.

3. **All 12 key_journey_resolver tests**: Logic verified by tracing:
   - Bb (flat key): PITCH_CLASS_FLAT lookups yield Eb (index 3) and F (index 5). Correct.
   - Am (sharp minor key via SHARP_KEYS): root "A" at index 9 in PITCH_CLASS_SHARP.
     III (+3) -> index 0 = "C". v (+7) -> index 4 = "E" -> "Em". Correct.
   - Em (sharp minor): root "E" at index 4. III (+3) -> index 7 = "G". v (+7) -> index 11 = "B" -> "Bm". Correct.
   - ValueError tests: "X" not in ROMAN_OFFSETS raises ValueError. "H"[0] not in VALID_ROOTS raises ValueError.

4. **All dataclasses frozen=True**: Confirmed every `@dataclass` call uses `frozen=True`.

5. **Import smoke-check**:
   - `from src.domain import FormalPlan, ResolvedBrief, SubjectPair` -- all defined. No errors.
   - `from src.key_journey_resolver import resolve_journey, truncate_journey` -- both defined. No errors.
