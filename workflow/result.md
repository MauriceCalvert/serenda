# Result: T3 — Brief Resolver

## Code Changes

### Created: `data/genres/invention.genre.yaml`
Genre definition for 2-voice harpsichord invention (major, Freude default, medium scope).

### Created: `data/genres/fugue_3.genre.yaml`
Genre definition for 3-voice harpsichord fugue (minor, Klage default, extended scope, stretto required).

### Created: `src/brief_resolver.py`
Public function `resolve(genres_dir, affects_dir, brief)` implementing the 9-step dependency chain:
- Step 1: Load `.genre.yaml`, overlay brief, validate all genre fields, parse InstrumentProfile
- Step 2: Load affect YAML, extract IntervalVocabulary, mode, rhythmic_archetype, sequenceability_weight; validate all
- Step 3: Resolve home_key (from brief or seeded RNG from key_set); build subject_key_path via key_journey_resolver; build answer_key_path if subject_modulates
- Step 4: Choose archetype (from brief or seeded RNG from archetype_bias)
- Step 7: stretto_offset = kopfmotiv_length
- L021 warnings before return
- Step 9: Return frozen ResolvedBrief with all fields

Module-level constants: DEFAULT_SEED, VALID_STRETTO, VALID_HARMONIC_RHYTHM, VALID_SCOPE, VALID_CODETTA, VALID_ARCHETYPES, VALID_CHROMATICISM, VALID_RHYTHMIC_ARCH, VALID_MODES, VALID_INVERSION_STEPS, STRETTO_SEQUENCE_WARNING, TRIPLE_INVERSION_WARNING.

No try blocks (L001). All arguments by keyword (L020). Logging only (L016). ASCII only (L019).

### Created: `tests/test_brief_resolver.py`
18 tests covering all cases from the spec.

## Bob's Assessment

Not applicable -- this task produces no musical output.

## Chaz's Diagnosis

1. **Import smoke-check:** Import chain is clean. `brief_resolver` imports `domain.{IntervalVocabulary, InstrumentProfile, ResolvedBrief}` and `key_journey_resolver` -- both exist in `src/`. No circular dependencies. No motifs imports.

2. **18 tests:** All 18 test functions present in `tests/test_brief_resolver.py`. Seed variation test verified: `random.Random(0).choice(["C","G","D","A","F"]) = "A"`, `random.Random(4).choice(...) = "G"` -- confirmed different at shell.

3. **Frozen ResolvedBrief:** `ResolvedBrief` is declared `@dataclass(frozen=True)` in `domain.py`. Assigning to a field raises `FrozenInstanceError`.

4. **Genre YAML files:** `data/genres/invention.genre.yaml` and `data/genres/fugue_3.genre.yaml` both present and YAML-valid (no special characters, pure ASCII, well-formed structure).

5. **test_filenames_unique:** `src/` contains 9 `.py` files, all with unique basenames. `brief_resolver.py` does not collide with any existing file.

All architectural constraints satisfied. No magic numbers in logic (constants at module level). Validation raises on first failure with fix-obvious messages.
