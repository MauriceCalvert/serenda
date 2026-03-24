# Result: EX-1 -- Exordium Recipe System

## Code Changes

### Phase 1: Data types (domain.py)
- Added `stretto_offset: Fraction | None` to `GeneratedSubjectPair` (default None)
- Added `ExordiumEventSpec`, `ExordiumRecipe`, `ExordiumEvent` frozen dataclasses
- Added `exordium: str` field to `ResolvedBrief`

### Phase 1b: generate.py
- Populated `stretto_offset=cand.km_stretto_offset` when constructing `GeneratedSubjectPair`

### Phase 2: YAML recipe files
- Created `data/exordia/standard_exposition.yaml` (13 lines)
- Created `data/exordia/stretto_exposition.yaml` (13 lines)
- Created `data/exordia/inverted_answer.yaml` (13 lines)

### Phase 3: Recipe module (src/exordium_recipe.py)
- `load_recipe(name, exordia_dir)` -- loads and validates YAML recipe
- `resolve_onset(onset_str, pair)` -- resolves symbolic onset to Fraction
- `resolve_material(material, pair)` -- resolves material to (degrees, durations, pitch_levels)
- `resolve_recipe(recipe, pair, brief)` -- resolves all events in a recipe
- `_invert_degrees(degrees)` -- mirrors degrees around the pivot

### Phase 4: brief_resolver.py
- Added `EXORDIA_DIR` constant
- Added exordium recipe validation after answer_interval
- Pass `exordium=exordium_name` to ResolvedBrief constructor

### Phase 5: Genre YAML additions
- Added `exordium: standard_exposition` to invention.genre.yaml
- Added `exordium: standard_exposition` to fugue_2.genre.yaml

### Phase 6: Refactored exordium_writer.py
- Renamed `_pick_subject_octave` to `_pick_voice_octave` (same logic, generic name)
- Replaced `_find_safe_cs_octave` and `_cs_has_collision` with generic `_find_safe_octave` and `_has_collision_with_events`
- Replaced `_build_exordium_events` with recipe-driven interpreter (no material-specific branching)
- Removed unused `_resolve_answer_key` and `compute_pitch_levels` import

### Phase 7: Tests (tests/exordium_recipe_test.py)
- 14 check functions covering load, resolve_onset, resolve_material, resolve_recipe

## Bob's Assessment

### Invention (C, seed 42)
- Bars 1-2: Solo subject with clear arch shape, rhythmic variety. Rising to F4, ornamental sixteenths, descent to G3.
- Bars 3-4: Bass enters at the octave below (C3) with the same theme. CS above provides contrary motion with sustained notes. Clear voice separation throughout.
- The texture thickens naturally. The octave answer is immediately recognisable.

### Fugue (C, seed 42)
- Bars 1-2: Same subject opening but with more angular Fortspinnung (leaps to A4, D5). Covers over an octave.
- Bars 3-4: Answer on G3 (dominant) with tonal mutation. CS at octave 5 provides wide separation. Key shift audible.

### Byte-identical output
- invention_C_42.note: IDENTICAL before/after refactor
- fugue_2_C_42.note: IDENTICAL before/after refactor

## Chaz's Diagnosis

No musical faults introduced. The recipe interpreter preserves the original event sequence by:
1. Processing events in recipe YAML order (stable sort by onset only)
2. Applying tessitura check (`_pick_voice_octave`) only to the first voice entering
3. Using default octave (`opening_octave - voice_index`) for subsequent voices without tessitura adjustment
4. Filtering collision-avoidance to temporally overlapping events only
5. Using absolute onsets in collision detection (via `start` parameter)

No open complaints.
