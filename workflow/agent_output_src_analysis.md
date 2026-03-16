## Source Code Analysis Summary

This analysis covers 13 key Python modules in the Brava fugue/invention generation pipeline. The system generates baroque subject-countersubject pairs with complete metadata including zones, harmony, and validity maps.

### FILE: D:\projects\Barok\barok\source\brava\src\__init__.py
- **Lines:** 1
- **Purpose:** Empty module initialization file
- **Classes/Functions/Constants:** None
- **Imports:** None
- **References to subject_generator:** None

---

### FILE: D:\projects\Barok\barok\source\brava\src\domain.py
- **Lines:** 246
- **Purpose:** Data model definitions for the entire pipeline. Contains frozen dataclasses representing musical concepts (notes, subjects, countersubjects, briefs, scores).
- **Classes Defined:**
  - `SubjectZones` (frozen) - Marks zone boundaries within a subject (kopfmotiv, fortspinnung, kadenz, codetta)
  - `IntervalVocabulary` (frozen) - Musical preferences (step bias, leap limits, ascending bias, chromaticism)
  - `InstrumentProfile` (frozen) - Instrument capabilities (range, rest requirements, breath units)
  - `Note` (frozen) - Single note (MIDI pitch, onset, duration, voice, degree)
  - `Instrument` (frozen) - Orchestral instrument definition
  - `Scoring` (frozen) - Voice assignments to instruments
  - `SubjectPair` (frozen) - Generated subject with CS1, CS2, harmony, mutations, stretto offsets, answer type
  - `EntrySpec` (frozen) - Formal plan entry (bar, key, treatment, voice, octaves)
  - `EpisodeSpec` (frozen) - Episode specification
  - `CadenceSpec` (frozen) - Cadence specification
  - `DramaturgicArc` (frozen) - Arc curve over piece
  - `FormalPlan` (frozen) - Complete formal structure
  - `GeneratedSubjectPair` (frozen) - **Subject generator output**: degrees, durations, answer (tonal/real), CS1/CS2, zones, home key, metre
  - `ResolvedBrief` (frozen) - **Subject generator input**: genre, affect, mode, keys, archetype, metre, voice count, stretto rules, etc.
  - `SubjectScore` (frozen) - Scoring results (stretto viability, inversion consonance, tonal answer compat, cell independence, melodic quality, sequenceability, overall)
  - `VoiceEvent` (frozen) - Checker helper (onset, end, degree, MIDI)
  - `IntervalPoint` (frozen) - Stretto/checker helper (interval, directions)
  - `ParallelFault` (frozen) - Parallel fifth/octave violation
  - `EntryValidityMap` (frozen) - Checker output (list of parallel faults)
  - `CellStretchMap` (frozen) - Checker output (safe cell transposition/delay pairs)

- **Constants Defined:**
  - `TREATMENT_VOCABULARY` - Valid treatments: statement, imitation, stretto, inversion, augmentation, diminution, fragmentation, dialogue_invert

- **Imports:** dataclasses (dataclass), fractions (Fraction)

- **References:** Domain file is read by subject_generator (input/output types), subject_checker, subject_scorer, subject_library, brief_resolver, answer_generator

---

### FILE: D:\projects\Barok\barok\source\brava\src\subject_generator.py
- **Lines:** 1963
- **Purpose:** **CORE GENERATION ENGINE**. Five-layer subject generation pipeline with relaxation protocol. Generates diatonic degree sequences and durations for subject, answer, CS1, CS2, and optional codetta.

- **Public Functions:**
  - `generate(brief: ResolvedBrief) -> GeneratedSubjectPair` - **MAIN ENTRY POINT**. Runs five-layer model with relaxation loop.
  - `build_harmonic_skeleton(brief, length_bars, rng) -> list[str]` - Layer 1: assigns Roman numerals to harmonic rhythm slots
  - `select_strong_beat_degrees(brief, harmonic_slots, zone_onset, zone_end, zone, rng) -> list[int]` - Layer 2: consonant degrees at strong beats per zone
  - `apply_rhythmic_archetype(brief, length_bars, zone_note_counts, rng) -> dict[str, list[Fraction]]` - Layer 3: fills zones with valid durations per rhythmic archetype
  - `fill_weak_beats(brief, strong_degrees, rhythm_grid, harmonic_slots, rng) -> tuple[list[int], list[Fraction]]` - Layer 4: fills gaps with passing/neighbour tones
  - `detect_answer_type(degrees, opening_degree) -> tuple[str, list[tuple[int, int]]]` - Step 8: determines tonal vs real answer
  - `compute_zone_boundaries(brief, length_bars) -> SubjectZones` - Computes note-count boundaries for zones
  - `generate_cs1(brief, subject_degrees, subject_durations, harmonic_slots, rng) -> tuple[list[int], list[Fraction]]` - Step 10: CS1 against subject
  - `generate_cs2(brief, subject_degrees, subject_durations, cs1_degrees, cs1_durations, harmonic_slots, rng) -> tuple[list[int], list[Fraction]]` - Step 11: CS2 against subject and CS1 (three-distance check)
  - `generate_codetta(brief, kadenz_last_degree, answer_opening_degree, rng) -> tuple[list[int], list[Fraction]] | None` - Steps 12-15: optional stepwise codetta bridge
  - `kopfmotiv_from_template(brief, opening_degree, rng) -> list[int]` - T6: pre-verified Kopfmotiv templates for stretto=required
  - `verify_stretto_and_inversion(brief, degrees, durations, kopfmotiv_end_idx, harmonic_slots) -> bool` - Layer 5: validates stretto/inversion constraints
  - `apply_relaxation(brief, step) -> ResolvedBrief` - Relaxation protocol: loosens harmonic rhythm, extends subject length, increases stretto offset

- **Private Helpers (selection):**
  - `_zone_durations(brief, length_bars) -> dict[str, Fraction]` - Total duration per zone
  - `_zone_note_counts(brief, length_bars) -> dict[str, int]` - Note count per zone from rhythm_density
  - `_strong_beat_onsets_in_range(start, end, metre) -> list[Fraction]` - Metrical strong beats in range
  - `_is_consonant_at_all_distances(degree, distances) -> bool` - Inversion consonance check
  - `_combined_safe_intervals(distances) -> frozenset[int]` - Intersection of safe interval sets
  - `_has_consonant_pair(degree, chord_tones, safe_set) -> bool` - Interval safety check
  - `_generate_weak_beats(d_start, d_end, n_weak, is_minor, zone_is_kadenz, rng) -> list[int]` - Passing/neighbour tone generation
  - `_degree_distance(d1, d2) -> int` - Signed shortest diatonic distance
  - `_cs_note_count(subj_count, subject_durs_in_slot, slot_duration) -> int` - Complementary density
  - `_cs_slot_durations(cs_count, slot_duration) -> list[Fraction]` - Long-short pair durations
  - `_enforce_cs_interlock(cs_durations, subject_onsets, metre) -> list[Fraction]` - Eliminates simultaneous strong-beat attacks
  - `_fill_zone_rhythm(archetype, zone_name, zone_duration, note_count, bar_length, rng) -> list[Fraction]` - Rhythmic archetype patterns
  - `_running_rhythm`, `_dotted_rhythm`, `_suspensive_rhythm` - Archetype implementations
  - `_nearest_valid_duration(dur) -> Fraction` - Snaps to VALID_DURATIONS

- **Constants Defined:**
  - Layer 2-4 retries: `MAX_LAYER2_RETRIES=200`, `MAX_RELAXATION_STEPS=3`
  - Kopfmotiv spans: `KOPFMOTIV_SPAN_FUGUE=5`, `KOPFMOTIV_SPAN_INV=9`
  - Safe intervals: `SAFE_STEP_INTERVALS=(1,2)`, `SAFE_LEAP_INTERVALS=(3,4)`, `TONIC_MAX_RECURRENCE=2`
  - **Chord tones:** `CHORD_TONES` dict (major/minor chord degrees)
  - **Progressions:** `MAJOR_PROGRESSIONS`, `MINOR_PROGRESSIONS` (valid next chords)
  - `CONSONANT_INTERVAL_CLASSES=frozenset({0,2,4,5})`
  - **Semitone tables:** `MAJOR_SEMITONES`, `MINOR_SEMITONES` (degree->semitone offset)
  - **Regions:** `TONIC_REGION={1,2,3,4}`, `DOMINANT_REGION={5,6,7}`
  - **Valid durations:** `VALID_DURATIONS` frozenset (wholes, halves, quarters, eighths, sixteenths, thirty-seconds)
  - Rhythm density: `DENSITY_BASE_DURATION` dict (base durations per density level)

- **Imports:** logging, random, dataclasses (replace), fractions (Fraction), answer_generator (generate_answer), domain (GeneratedSubjectPair, ResolvedBrief, SubjectZones), stretto_constraints (evaluate_offset)

- **References to other modules:**
  - **Calls:** answer_generator.generate_answer (step 9), stretto_constraints.evaluate_offset (Layer 5 verification)
  - **Referenced by:** Top-level pipeline calls generate()
  - **Key interaction:** Takes ResolvedBrief from brief_resolver, outputs GeneratedSubjectPair to subject_checker/scorer

---

### FILE: D:\projects\Barok\barok\source\brava\src\subject_checker.py
- **Lines:** 623
- **Purpose:** Parallel fault detection (parallel 5ths/octaves) and cell stretch map computation. Used by subject_library and subject_scorer for validity assessment.

- **Public Functions:**
  - `check_pair(pair: SubjectPair, keys: list[str]) -> EntryValidityMap` - **MAIN ENTRY**. Checks all treatments (statement, inversion, stretto) across all keys, returns parallel faults.
  - `build_voice_events(degrees, durations, onset_offset, key, reference_reg) -> list[VoiceEvent]` - Constructs event sequence for one voice (with octave assignment)
  - `find_common_offsets(events_a, events_b) -> list[Fraction]` - Time points where both voices sound
  - `compute_interval_sequence(events_a, events_b, common_offsets) -> list[IntervalPoint]` - Intervals at each common offset
  - `detect_parallel_faults(points: list[IntervalPoint], treatment, key, stretto_offset) -> list[ParallelFault]` - Detects parallel perfect intervals (5ths/octaves)
  - `check_treatment(pair, treatment, key, stretto_offset) -> list[ParallelFault]` - Checks single treatment
  - `compute_cell_stretch_map(pair: SubjectPair) -> CellStretchMap` - Computes safe (transposition, delay) pairs for Kopfmotiv (cell A) and secondary cell (cell B)
  - `_compute_cell_clean(cell_degrees, cell_durations) -> set[tuple[int, Fraction]]` - Helper: safe pairs for one cell

- **Constants:**
  - `CHECKER_LEAD_REGISTER=(60,74)`, `CHECKER_CS_REGISTER=(43,57)` - MIDI ranges
  - `PERFECT_INTERVALS_MOD12=frozenset({0,7})` - Unison and 5th
  - **Semitone tables:** `MAJOR_SEMITONES`, `MINOR_SEMITONES`
  - Key parsing: `_ROOT_PITCH_CLASS` dict
  - Cell stretch: `CANDIDATE_DELAYS=(1/4, 1/2, 3/4, 1)`, `CANDIDATE_TRANSPOSITIONS=(-4..4 excluding 0)`
  - `MIN_CELL_B_DURATION=1/4`, `KOPFMOTIV_FALLBACK_NOTES=4`

- **Imports:** logging, fractions (Fraction), domain (CellStretchMap, EntryValidityMap, IntervalPoint, ParallelFault, SubjectPair, VoiceEvent)

- **References:**
  - **Called by:** subject_library.load() for validity validation, subject_scorer.score_stretto_viability() and score_cell_sequenceability()
  - **Key functions used by scorer:** build_voice_events, find_common_offsets, compute_interval_sequence, detect_parallel_faults

---

### FILE: D:\projects\Barok\barok\source\brava\src\subject_scorer.py
- **Lines:** 584
- **Purpose:** Scores GeneratedSubjectPair across six dimensions: stretto viability, inversion consonance, tonal answer compatibility, cell independence, melodic quality, cell sequenceability. Produces weighted overall score per genre.

- **Public Functions:**
  - `score(pair: GeneratedSubjectPair, brief: ResolvedBrief) -> SubjectScore` - **MAIN ENTRY**. Computes all component scores, applies genre weights.
  - `score_stretto_viability(pair, brief) -> float` - [0,1]: Kopfmotiv passes stretto checks against itself and tonal answer
  - `score_inversion_consonance(pair, brief) -> float` - [0,1]: Fraction of strong-beat positions consonant at all inversion distances
  - `score_tonal_answer_compat(pair, brief, genre_type) -> float` - Fugue: tonal answer stretto compatibility; Invention: harmonic clarity (chord tones on strong beats)
  - `score_cell_independence(pair) -> float` - [0,1]: Interval and rhythm differences between Kopfmotiv (cell A) and secondary cell (cell B)
  - `score_melodic_quality(pair, brief) -> float` - [0,1]: Heuristic penalizing augmented intervals, consecutive leaps, monotony, insufficient range
  - `score_cell_sequenceability(pair, brief) -> float` - [0,1]: Can Kopfmotiv transpose by 3rd and 5th without parallel faults?

- **Weight Tables:**
  - `FUGUE_WEIGHTS=(0.30, 0.25, 0.20, 0.12, 0.08, 0.05)` for (stretto_viability, inversion_consonance, tonal_answer_compat, cell_independence, melodic_quality, cell_sequenceability)
  - `INVENTION_WEIGHTS=(0.30, 0.25, 0.18, 0.12, 0.10, 0.05)` for (cell_sequenceability, inversion_consonance, tonal_answer_compat, cell_independence, melodic_quality, stretto_viability) - note reordering!

- **Constants:**
  - `MIN_CELL_B_LENGTH=1/4`, `MIN_INDEPENDENCE_THRESHOLD=0.50`
  - Melodic penalties: `MELODIC_PENALTY_PER_FAULT=0.1`, `MAX_CONSECUTIVE_SAME_DIR_STEPS=4`, `MIN_RANGE_SEMITONES=4`
  - `_CONSONANT_INTERVAL_CLASSES=frozenset({0,2,4,5})`
  - Sequenceability: `SEQ_THIRD=2`, `SEQ_FIFTH=4` (diatonic transposition steps)

- **Imports:** logging, fractions (Fraction), domain (GeneratedSubjectPair, IntervalPoint, ResolvedBrief, SubjectScore, VoiceEvent), subject_checker (CHECKER_CS_REGISTER, CHECKER_LEAD_REGISTER, build_voice_events, compute_interval_sequence, detect_parallel_faults, find_common_offsets), subject_generator (CHORD_TONES), collections (Counter in score_cell_independence)

- **References:**
  - **Calls:** subject_checker functions (build_voice_events, find_common_offsets, etc.) for interval/fault analysis
  - **Called by:** Ranking pipeline; subject_generator uses output implicitly during generation

---

### FILE: D:\projects\Barok\barok\source\brava\src\subject_library.py
- **Lines:** 377
- **Purpose:** Loads and validates a library of pre-generated SubjectPair objects from YAML files. Stores validity maps and cell stretch maps alongside pairs.

- **Classes:**
  - `SubjectLibrary` - Stores dict of SubjectPair, EntryValidityMap, CellStretchMap by name
    - `load(path: Path) -> SubjectLibrary` - **STATIC ENTRY**: Loads all *.yaml from directory, validates each, runs checker/cell-stretch computation
    - `all_names() -> list[str]` - Returns sorted loaded subject names
    - `get(name: str) -> SubjectPair` - Retrieves named pair
    - `get_validity(name: str) -> EntryValidityMap` - Retrieves validity map
    - `get_cell_stretch_map(name: str) -> CellStretchMap` - Retrieves cell stretch map

- **Public Functions:**
  - `validate_pair(pair: SubjectPair) -> None` - **THOROUGH VALIDATION**. Checks 15 invariants: inversion intervals valid, answer type valid, lengths match, degrees in range, durations sum to whole bars, skeleton consonance, harmonic annotation length, mutations in bounds, stretto offsets valid, CS2 fields consistency, etc. Raises ValueError on first failure.
  - `_load_subject_pair_from_yaml(path: Path) -> SubjectPair` - Parses YAML with Fraction strings and list inputs
  - `_parse_fraction(s: str) -> Fraction` - Parses "1/4" format

- **Constants:**
  - `VALID_INVERSION_INTERVALS=frozenset({7,9,11})`
  - `VALID_ANSWER_TYPES=frozenset({"tonal","real"})`
  - `DEGREE_MIN=1, DEGREE_MAX=7`
  - `CANONICAL_KEYS` - C, G, D, A, E, F, Am, Em, Bm, Dm, Gm (for check_pair)
  - Consonance table: `_CONSONANCE_TABLE` per inversion distance

- **Imports:** logging, pathlib (Path), yaml, domain (CellStretchMap, EntryValidityMap, SubjectPair), subject_checker (check_pair, compute_cell_stretch_map, imports deferred to avoid circular)

- **References:**
  - **Calls:** subject_checker.check_pair, subject_checker.compute_cell_stretch_map for library enrichment
  - **Called by:** Composition pipeline during subject selection

---

### FILE: D:\projects\Barok\barok\source\brava\src\brief_resolver.py
- **Lines:** 286
- **Purpose:** Resolves user brief (genre + optional overrides) to ResolvedBrief by loading and merging genre/affect YAML files, resolving key journey, choosing archetype, validating all constraints.

- **Public Functions:**
  - `resolve(genres_dir: Path, affects_dir: Path, brief: dict) -> ResolvedBrief` - **MAIN ENTRY**.
    1. Loads genre file, overlays brief dict
    2. Validates genre-level fields (metre, voice count, subject_length_bars, inversion_distances, etc.)
    3. Loads affect file, validates affect data
    4. Resolves key journey (home key + Roman numeral labels)
    5. Chooses archetype
    6. Returns ResolvedBrief with all fields populated

- **Constants (Validation):**
  - `VALID_STRETTO` - none, optional, expected, required
  - `VALID_HARMONIC_RHYTHM` - bar, half_bar, beat
  - `VALID_SCOPE` - short, medium, extended
  - `VALID_CODETTA` - none, optional, required
  - `VALID_ARCHETYPES` - scalar, triadic, chromatic, compound, sequence
  - `VALID_CHROMATICISM` - none, chromatic_passing, augmented_sixth
  - `VALID_RHYTHMIC_ARCH` - running, dotted, suspensive, mixed
  - `VALID_MODES` - major, minor
  - `VALID_RHYTHM_DENSITY` - dense, moderate, sparse
  - `VALID_INVERSION_STEPS` - {7, 9, 11}
  - `DEFAULT_SEED=42`
  - Warnings: `STRETTO_SEQUENCE_WARNING`, `TRIPLE_INVERSION_WARNING`

- **Imports:** logging, random, fractions (Fraction), pathlib (Path), yaml, domain (IntervalVocabulary, InstrumentProfile, ResolvedBrief), key_journey_resolver

- **References:**
  - **Calls:** key_journey_resolver.truncate_journey, key_journey_resolver.resolve_journey for key path resolution
  - **Output:** ResolvedBrief fed to subject_generator.generate()

---

### FILE: D:\projects\Barok\barok\source\brava\src\answer_generator.py
- **Lines:** 134
- **Purpose:** Generates tonal (with mutations) or real (simple transposition) answer from subject.

- **Public Functions:**
  - `generate_answer(subject_degrees, subject_durations, answer_type, opening_degree, subject_modulates, answer_key_path, home_key) -> tuple[list[int], list[Fraction]]` - **MAIN ENTRY**. Validates all inputs, applies tonal mutations or real transposition, returns answer degrees/durations with same rhythm as subject (tonal) or modified rhythm (real, not implemented here).
  - `_find_mutation_point(degrees, opening_degree) -> int` - Index of first degree crossing tonic-dominant boundary
  - `_region(degree, opening_degree) -> str` - 'opening' or 'other' region
  - `_transposition_for(degree, opening_degree) -> int` - Diatonic transposition amount per region

- **Constants:**
  - `TONAL_TRANSPOSITION_TONIC_REGION=4` (up a 5th)
  - `TONAL_TRANSPOSITION_DOMINANT_REGION=3` (up a 4th)
  - `TONIC_REGION={1,2,3,4}`, `DOMINANT_REGION={5,6,7}`
  - `VALID_ANSWER_TYPES`, `VALID_OPENING_DEGREES`

- **Imports:** fractions (Fraction)

- **References:**
  - **Called by:** subject_generator.generate (step 9) and verify_stretto_and_inversion
  - **Key interaction:** Takes subject degrees from subject_generator output, returns answer for GeneratedSubjectPair

---

### FILE: D:\projects\Barok\barok\source\brava\src\thematic_transform.py
- **Lines:** 196
- **Purpose:** Provides five baroque transformations (identity, inversion, retrograde, augmentation, diminution) on abstract IntervalPattern (intervals + durations), plus pattern extraction/realisation for degree sequences. No MIDI or key resolution -- purely diatonic.

- **Classes:**
  - `IntervalPattern` (frozen dataclass) - `intervals: tuple[tuple[int, Fraction], ...]` (signed diatonic steps + durations) and `start_duration: Fraction`

- **Public Functions:**
  - `extract_interval_pattern(degrees: list[int], durations: list[Fraction]) -> IntervalPattern` - Builds interval pattern from diatonic sequence (with octave-crossing normalization)
  - `realise_pattern(pattern: IntervalPattern, start_degree: int) -> tuple[list[int], list[Fraction]]` - Walks diatonic steps from start degree, wrapping [1,7]
  - `invert(pattern) -> IntervalPattern` - Negates interval signs
  - `retrograde(pattern) -> IntervalPattern` - Reverses note order
  - `augment(pattern) -> IntervalPattern` - Doubles durations (clamps to VALID_DURATIONS)
  - `diminish(pattern) -> IntervalPattern` - Halves durations (clamps)
  - `transpose(pattern) -> IntervalPattern` - Identity (transposition via realise_pattern start_degree)
  - `total_duration(pattern) -> Fraction` - Sum of all note durations

- **Constants:**
  - `VALID_DURATIONS_SORTED` - 10 valid durations from 1/32 to 1 whole note

- **Imports:** dataclasses, fractions (Fraction)

- **References:**
  - Used by episode/variation generation; not directly by subject_generator but part of broader motivic toolkit

---

### FILE: D:\projects\Barok\barok\source\brava\src\harmonic_grid.py
- **Lines:** 280
- **Purpose:** Pure harmonic data + lookup module. Provides scale semitones, chord tones, progressions, chord-at-tick lookup for melody generation. No dependencies on existing pitch pipeline.

- **Public Functions:**
  - `chord_at_tick(progression, tick_offset, bar_ticks, n_bars) -> str` - Returns active chord at tick offset
  - `chord_tones(mode: str, chord: str) -> frozenset[int]` - 0-based scale degrees in chord
  - `degree_to_semitone(degree: int, mode: str, raised: bool) -> int` - Semitone offset from tonic (with optional raising for leading tone in minor)
  - `get_progressions(level: str) -> tuple[tuple[str, ...], ...]` - All progressions at harmonic level
  - `is_cross_relation(degree_a, degree_b, raised_a, raised_b) -> bool` - Detects cross-relation forbidden in Baroque style
  - `is_raised_chord_degree(mode, chord, degree) -> bool` - Checks if degree requires raising
  - `minor_equivalent(major_chord: str) -> str` - Maps major chord to minor equivalent
  - `select_harmonic_level(cell_ticks: tuple[int, ...]) -> str` - Selects harmonic rhythm level based on mean tick

- **Constants:**
  - Scales: `MAJOR_SCALE=(0,2,4,5,7,9,11)`, `NATURAL_MINOR_SCALE=(0,2,3,5,7,8,10)`
  - Harmonic levels: FAST (8 slots), MEDIUM (4 slots), SLOW (2 slots) with progressions
  - `_CHORD_TONES` dict (major & minor)
  - `_RAISED_CHORD_DEGREES` (minor V raises 7th)
  - `_MINOR_EQUIVALENTS` mapping
  - Raisable degrees in minor: `RAISABLE_DEGREES={5,6}` (6th and 7th scale degrees)

- **Imports:** logging

- **References:**
  - Used by melody/counterpoint generation layers

---

### FILE: D:\projects\Barok\barok\source\brava\src\stretto_analyser.py
- **Lines:** 219
- **Purpose:** Discovers valid stretto offsets for a subject (or between subject and answer) by checking consonance on strong/weak beats and ruling out parallel 5ths/octaves. Generates StrettoOffset metadata.

- **Classes:**
  - `StrettoOffset` (frozen) - Offset in whole-note units, offset in beats, overlap note count, all_consonant flag, voice label, quality [0,1]
  - `StrettoAnalysis` (frozen) - Container for valid offsets

- **Public Functions:**
  - `find_stretto_offsets(leader_degrees, leader_durations, follower_degrees, follower_durations, metre, voice_label) -> list[StrettoOffset]` - **MAIN ENTRY**. Scans all offsets and returns viable ones.
  - `count_self_stretto(degrees, durations, metre) -> int` - Counts viable self-stretto offsets
  - Helper: `_build_timeline(degrees, durations) -> list[tuple[Fraction, int]]` - (onset, degree) timeline
  - Helper: `_degree_at_time(timeline, t, total_dur) -> int | None` - Sounding degree at time t
  - Helper: `_is_strong_beat(t, metre) -> bool` - Checks if time is metrically strong
  - Helper: `_check_overlap(leader_timeline, follower_timeline, ...) -> tuple[bool, int, bool, int, int]` - Checks counterpoint validity

- **Constants:**
  - Consonances: `STRONG_BEAT_CONSONANCES={0,2,5}` (unison, 3rd, 6th), `WEAK_BEAT_CONSONANCES={0,1,2,4,5,6}` (all but tritone)
  - `MAX_WEAK_DISSONANCES=1` - Max dissonant weak beats before rejecting offset

- **Imports:** dataclasses, fractions (Fraction)

- **References:**
  - Used by subject_generator (Layer 5 verification) and scoring

---

### FILE: D:\projects\Barok\barok\source\brava\src\stretto_constraints.py
- **Lines:** 326
- **Purpose:** Per-offset stretto evaluation using MIDI pitch sequences in semitone space. Derives check points (strong/weak beats) from rhythm + offset, then evaluates consonance and quality scoring. Used by subject_generator during generation.

- **Classes:**
  - `StrettoCheck` (frozen) - (leader_idx, follower_idx) pair at strong/weak beat with collision duration
  - `OffsetResult` (frozen) - Offset viability (offset_slots, viable, consonant_count, total_count, dissonance_cost, quality [0,1])

- **Public Functions:**
  - `evaluate_offset(midi: tuple[int, ...], dur_slots: tuple[int, ...], offset_slots: int, metre: tuple[int, int], follower_midi: None | tuple[int, ...]) -> OffsetResult` - **MAIN ENTRY**. Evaluates one offset, returns viability and quality.
  - `evaluate_all_offsets(midi, dur_slots, metre, follower_midi) -> tuple[OffsetResult, ...]` - Evaluates all offsets within first bar
  - `derive_check_points(dur_slots, offset_slots, metre) -> tuple[StrettoCheck, ...]` - Derives rhythm-based check points
  - `build_slot_to_note(dur_slots) -> tuple[int, ...]` - Maps time slots to note indices
  - `score_stretto(offset_results, total_slots) -> float` - Combines count, tightness, quality into [0,1] score

- **Constants:**
  - `CONSONANT_INTERVALS={0,3,4,5,7,8,9}` (semitones mod 12)
  - `STRETTO_MIN_QUALITY=0.6`, `STRETTO_OFFSET_COUNT_CEILING=6`
  - `TRITONE_SEMITONES=6`
  - Strong beat slots per metre: `_STRONG_BEAT_SLOTS` dict (4/4: {0,8}, 3/4: {0}, 6/8: {0,6}, etc.)
  - `_SLOTS_PER_CROTCHET=4`, `_SLOTS_PER_QUAVER=2`

- **Imports:** dataclasses

- **References:**
  - **Called by:** subject_generator.verify_stretto_and_inversion (imported as _evaluate_stretto_offset)
  - **Key interaction:** Takes MIDI + rhythm + metre, returns viability boolean

---

### FILE: D:\projects\Barok\barok\source\brava\src\key_journey_resolver.py
- **Lines:** 86
- **Purpose:** Converts Roman-numeral key journey labels (I, ii, V, etc.) to concrete key strings (C, Em, G, etc.) relative to a home key. Handles sharp/flat spelling preference.

- **Public Functions:**
  - `resolve_journey(home_key: str, journey: list[str]) -> list[str]` - **MAIN ENTRY**. Maps each Roman label to concrete key using home key as root.
  - `truncate_journey(journey: list[str], scope: str) -> list[str]` - Returns prefix of journey based on scope (short=3, medium=4, extended=all)

- **Constants:**
  - `PITCH_CLASS_SHARP`, `PITCH_CLASS_FLAT` - Note name spelling options
  - `ROMAN_OFFSETS` - (semitone offset, mode) per Roman numeral
  - `SCOPE_LENGTHS` - Truncation lengths per scope
  - `VALID_ROOTS` - {A, B, C, D, E, F, G}
  - `SHARP_KEYS` - Keys preferring sharp spelling

- **Imports:** None

- **References:**
  - **Called by:** brief_resolver.resolve (step 3 & optional answer key path)
  - **Output:** subject_key_path and answer_key_path in ResolvedBrief

---

## Cross-Module Relationships

### subject_generator -> other modules:
- **Imports:** answer_generator (generate_answer), domain types, stretto_constraints (evaluate_offset)
- **Called by:** Top-level pipeline; outputs GeneratedSubjectPair for scoring/checking

### subject_checker -> other modules:
- **Imports:** domain types
- **Called by:** subject_library (validation), subject_scorer (interval analysis)

### subject_scorer -> other modules:
- **Imports:** subject_checker functions (build_voice_events, etc.), subject_generator constants (CHORD_TONES)
- **Evaluates:** GeneratedSubjectPair from subject_generator

### brief_resolver -> other modules:
- **Imports:** key_journey_resolver
- **Outputs:** ResolvedBrief for subject_generator.generate()

### subject_library -> other modules:
- **Imports:** subject_checker (check_pair, compute_cell_stretch_map)
- **Loads:** YAML SubjectPair files, enriches with validity/stretch maps

### Key Data Flows:
1. **User brief -> ResolvedBrief:** brief_resolver.resolve()
2. **ResolvedBrief -> GeneratedSubjectPair:** subject_generator.generate()
3. **GeneratedSubjectPair -> SubjectScore:** subject_scorer.score()
4. **YAML SubjectPair -> enriched library:** subject_library.load() with checker/scorer validation

---

## Summary Statistics

- **Total lines of code:** ~4,600 (excluding tests)
- **Total classes:** 25+ (mostly frozen dataclasses)
- **Total public functions:** ~50
- **Constants:** ~100+ (tables, validation sets, thresholds)
- **Key algorithms:**
  1. Five-layer generation with relaxation (subject_generator)
  2. Parallel fault detection (subject_checker)
  3. Multi-criteria scoring (subject_scorer)
  4. Harmonic skeleton -> degree sequence pipeline
  5. Stretto offset discovery & validation
