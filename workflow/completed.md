# Completed

## 2026-03-24 EX-1: Exordium Recipe System

Refactored exordium opening technique from hardcoded logic to data-driven YAML recipes.

**Code changes:**
- `src/domain.py`: Added `stretto_offset` to GeneratedSubjectPair, three new dataclasses (ExordiumEventSpec, ExordiumRecipe, ExordiumEvent), `exordium` field on ResolvedBrief
- `src/exordium_recipe.py`: New module with load_recipe, resolve_onset, resolve_material, resolve_recipe
- `src/brief_resolver.py`: Exordium recipe validation, pass exordium to ResolvedBrief
- `src/subject_generator/generate.py`: Populate stretto_offset from candidate
- `tools/exordium_writer.py`: Recipe-driven interpreter replacing hardcoded _build_exordium_events
- `data/exordia/`: Three recipe YAML files (standard_exposition, stretto_exposition, inverted_answer)
- `data/genres/`: Added exordium field to invention and fugue_2
- `tests/exordium_recipe_test.py`: 14 check functions

**Bob:** Byte-identical output for seed 42 key C (both genres). No musical change for standard expositions. Stretto and inverted-answer recipes available via YAML only.

**Chaz:** No material-specific branching in interpreter. Recipe event order preserved via stable onset sort. Octave assignment: tessitura check for first voice only, default octave for subsequent voices, collision-avoidance filtered to temporally overlapping events.
