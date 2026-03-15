# T5 Result: Layers 1-4

## Code changes

Implemented 6 functions in `src/subject_generator.py`:

1. **`detect_answer_type`** — scans degree sequence for tonic-dominant boundary crossing. Returns `("real", [])` or `("tonal", [(idx, delta)])`. Raises `ValueError` on leap crossings.

2. **`compute_zone_boundaries`** — computes `SubjectZones` from kopfmotiv_length, harmonic_rhythm, and length_bars. Returns slot-level indices.

3. **`build_harmonic_skeleton`** (Layer 1) — assigns Roman numeral chords to each harmonic-rhythm slot. First = tonic, last = dominant, intermediate from progression table. Progression tables defined for both major and minor modes.

4. **`select_strong_beat_degrees`** (Layer 2) — selects chord-tone degrees at each strong beat. Checks consonance at all inversion distances (computed via safe-interval-set intersection). Enforces kopfmotiv span, kadenz closing (2 or 5), and tonic recurrence constraints.

5. **`apply_rhythmic_archetype`** (Layer 3) — fills duration grid per zone for running, dotted, suspensive, and mixed archetypes. Asserts VALID_DURATIONS and fortspinnung internal boundary requirement.

6. **`fill_weak_beats`** (Layer 4) — inserts passing and neighbour tones between strong-beat degrees. Stepwise motion toward next strong beat; neighbour tones when target reached early.

Added data tables: `CHORD_TONES` (14 chords), `MAJOR_PROGRESSIONS`, `MINOR_PROGRESSIONS`, `CONSONANT_INTERVAL_CLASSES`, `MAJOR_SEMITONES`, `MINOR_SEMITONES`, `VALID_DURATIONS`, `TONIC_REGION`, `DOMINANT_REGION`.

Added 10 private helpers: `_slots_per_bar`, `_bar_length`, `_safe_intervals_for_distance`, `_combined_safe_intervals`, `_has_consonant_pair`, `_semitones`, `_wrap_degree`, `_zone_durations`, `_nearest_valid_duration`, `_degree_distance`.

Updated `tests/subject_generator_test.py`: 3 direct-call tests now assert real results instead of `NotImplementedError`.

**Test results:** 39/39 pass. Zero regressions.

## Bob's assessment

No audible output — T5 is infrastructure. The test-run degree sequence shows a clean scalar opening (1→2→3→4) but degenerates into a 5-6 neighbour-tone oscillation in the second half. The Kadenz has no directional close. No genre recognisable from intermediate data.

## Chaz's diagnosis

- **5-6 oscillation:** `_generate_weak_beats` neighbour-tone branch uses a fixed direction once the target degree is reached early. Location: `subject_generator.py:_generate_weak_beats`. Fix: vary direction per note using rng; add overshoot-and-return patterns. Deferred to T7.

- **Kadenz lacks approach shaping:** `select_strong_beat_degrees` enforces closing degree (2/5) but no penultimate-degree directional constraint. Deferred to T7.

## Open complaints

- Weak-beat filling is musically inert (neighbour-tone shuttle).
- No end-to-end generation yet (`generate()` still stub).
