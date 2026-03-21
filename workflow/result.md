# Result: Subject Generator Corrections — global range propagation + CS stepwise objective

## Code Changes

### constants.py
- Added `SUBJECT_MAX_SPAN_DIATONIC: int = 9` (global span across all subject zones).
- Added `STEPWISE_BONUS: int = 25` (CS solver objective weight).

### solver.py
- Added `stepwise_bonus: int = 0` to `ObjectiveWeights`.
- Added `initial_pitch_level: int = 0` and `global_pl_bounds: tuple[int, int] | None = None` to `SolverContext`.
- Step 7b: `pl[0]` computed dynamically from junction (preceding_degree + initial_pitch_level), not hardcoded to 0.
- Step 7b: global bounds check — `eff_max - eff_min <= max_span` incorporating prior zones' pitch-level range.
- Step 9: new stepwise bonus objective — rewards `|degree_distance(d[k], d[k+1])| == 1` using allowed_assignments lookup.

### generate.py
- Added import of `STEPWISE_BONUS`, `SUBJECT_MAX_SPAN_DIATONIC`, `degree_distance`.
- Added `_compute_pitch_levels()` helper.
- `span_bonus = 0` for invention genre (was `SPAN_BONUS = 30`).
- Fort solver: receives `initial_pitch_level=km_final_pl`, `global_pl_bounds=(km_min, km_max)`, `max_span_diatonic=SUBJECT_MAX_SPAN_DIATONIC`.
- Fort pitch levels computed with junction correction: `km_final_pl + dd(km_last, fort[0])`.
- Kad solver: receives combined pitch-level bounds from km+fort.
- CS weights: `stepwise_bonus=STEPWISE_BONUS`.

## Bob's Assessment

Subject range: D4–F5 = 15 semitones (minor 10th). Down from C5–F6 = 17 semitones. Compact, singable, arch contour.

CS: 62.5% stepwise motion (5/8 transitions). Ascending scale runs instead of triadic oscillation. The CS has a contour of its own.

Two-voice texture: closer to a conversation than accompaniment. Different characters — subject has ornamental turns, CS has smooth steps.

Remaining fault: fugue bass register too deep (proximity-based rendering in tool, not generator issue).

## Chaz's Diagnosis

1. Pitch-level propagation: km_final_pl=2 → fort junction dd(3,1)=-2 → fort pl[0]=0 → fort extends to -5 → kad junction dd(3,6)=3 → kad pl[0]=-2 → kad extends to -6. Global span: 3-(-6) = 9 = SUBJECT_MAX_SPAN_DIATONIC. Constraint is binding.
2. span_bonus=0 for invention: fort zone descends instead of climbing. Solver no longer seeks wide spans.
3. Stepwise bonus: CS solver now prefers degree-adjacent moves. 62.5% stepwise vs ~25% before.
4. No test files modified. No test runner invoked.
