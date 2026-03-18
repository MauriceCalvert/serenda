# Completed

## 2026-03-18T2 — BUGFIX: CS transform suffix + CS kadenz closing degrees

**sg_transform.py:** `generate_cs_kopfmotiv_candidates` was discarding the `_adjusted` suffix from `_adjust_for_consonance` by overwriting `transform_name` with `strategy_name`. Fixed: now uses `adjusted.transform_name`.

**sg_generate.py:** `_compute_cs_closing_degrees` was called but its result (`cs_closing`) was never passed to the solver. `_solve_best_cs_safe` had no `closing_degrees` parameter and always constructed `SolverContext(closing_degrees=None)`. Fixed: added parameter, threaded to `SolverContext`, and passed `cs_closing` at the kadenz call site.

## 2026-03-18 — CS-DENSITY: Fix CS overpowering subject (note count + min duration)

`freude_C_0042_00`: CS had 10 notes vs subject's 8, with 1/32 notes. CS overpowered the subject rhythmically.

**Root causes found:**
1. `_solve_best_cs_safe` (sg_generate.py:953-967) added subject-density rhythm patterns on top of complementary-density patterns. For freude `notes_per_bar=(3,5)` over 2 bars, `_derive_zone_note_counts` at subject density yielded n_max=10 — more notes than the subject itself. The complementary density `(2,4)` caps at 8, which is the correct ceiling.
2. `CS_MIN_NOTE_DURATION = Fraction(1, 16)` in sg_constants.py was dead code — defined but never imported or enforced. Rhythm enumeration used `VALID_DURATIONS` which includes 1/32.
3. CS kopfmotiv transforms (`generate_cs_kopfmotiv_candidates`) passed subject's 1/32 durations straight through when using `inverted_same_rhythm`.

**Code changes:**
- `sg_generate.py`: Removed 15-line subject-density "extra" block. Added `min_duration=CS_MIN_NOTE_DURATION` to CS rhythm enumeration call. Imported `CS_MIN_NOTE_DURATION`.
- `sg_rhythm_enum.py`: Added `min_duration` parameter to `enumerate_rhythm_patterns`, `_partition_zone`, `_partition_recurse`. Default `Fraction(1, 32)` preserves subject behaviour. CS callers pass `Fraction(1, 16)`.
- `sg_transform.py`: Added `CS_MIN_NOTE_DURATION` gate in `generate_cs_kopfmotiv_candidates` — rejects transforms producing any duration < 1/16.
- `bob.md`: Added "Voice Density Check" section — CS must not exceed subject note count, no CS notes < 1/16, flag higher CS density as first-pass perceptual observation.

**Why this is correct:** The complementary density function `_complementary_notes_per_bar` existed precisely to ensure CS has fewer notes/bar than the subject. The extra subject-density block undermined this by re-adding the full range. Removing it restores the intended contract. The `CS_MIN_NOTE_DURATION` constant was already specified — it just needed enforcement at two gates: rhythm enumeration and kopfmotiv transformation.

## 2026-03-17T4 — SG-REMEDIATION: Full Spec Compliance (R1–R7)

Implemented 7-phase subject generator remediation bringing code into full compliance with subject_architecture.md and subject_generator.md specs. R1: 4-component kopfmotiv scoring with genre weights, diversity round-robin selection (3 distinct heads). R2: pitch adjustment suffix. R3: zone-by-zone CS generation (km/fort/kad). R4: cell assembly (Strategy A) for CS fortspinnung. R5: suspension type filtering (7-6, 2-3). R6: variable intervals and stretto compatibility in solver. R7: pair quality gate enforcing PR-011/012/020/022/025/026. Pipeline produces 8 valid subjects (2 rejected by R7 gate) with all hard_violations=0.

- Bob: 3 distinct kopfmotiv heads, audible CS transformation (inverted augmentation), rhythmic independence, directed CS cadence. Open complaint: 2-bar subjects too short for zone differentiation.
- Chaz: All 7 phases verified in code and logs. All acceptance criteria met except cs_kadenz zone_tag (masked by cell assembly at short duration).

## 2026-03-17T3 — FIX-SUSP: Enable True Suspensions in CP-SAT Solver

Fixed three bugs preventing suspensions: (1) chord-membership constraint now conditional
on `is_susp.negated()` at suspension positions, (2) added individual suspension bonus
(SUSPENSION_INDIVIDUAL_BONUS=20), (3) added dissonance requirement and resolution
consonance constraints to suspension BoolVars. Restructured sg_solver.py: BoolVar
creation moved to Step 1b (before Step 2), objective section reads existing BoolVars.
Updated sg_generate.py to pass suspension_individual_bonus. Updated tests to verify
true dissonant suspensions with consonant resolutions.

Bob: CS now leans into strong beats with real friction — held note clashes against
other voice, then resolves downward by step to consonance. Individual suspensions
possible, not just chains. No suspension resolves to another dissonance.

Chaz: Chord-membership conditioned on `susp_bools[k].negated()` at sg_solver.py:197-198.
Dissonance enforced at sg_solver.py:129-138. Resolution consonance at sg_solver.py:145-154.
Both individual (sg_solver.py:386-390) and chain (sg_solver.py:392-404) bonus terms exist.

## 2026-03-17T2 — DIAG-SUSP: Suspension Chain Diagnostic

Traced suspension absence to constraint conflict: strong-beat chord-membership
hard constraint (`sg_solver.py:135-138`) forces all strong-beat degrees to be
chord tones, preventing the dissonance that defines a suspension. Secondary
issues: no individual suspension reward (only chains), no dissonance requirement
in suspension BoolVars. `allow_suspensions=True` IS passed in production (both
hybrid and fallback CS paths). Diagnostic test confirms solver produces consonant
held notes (degree 3 of chord I), not true suspensions, even with bonus=1000.
Three-part fix required: exempt suspension positions from chord membership, add
individual suspension bonus, add dissonance requirement.

## 2026-03-17 — Pair-Design Integration: sg_transform, sg_cells, pipeline update

Created `sg_transform.py` (TransformResult, apply_transform, apply_compound_transform, check_metric_accent, generate_cs_kopfmotiv_candidates with pitch adjustment), `sg_cells.py` (Cell, CellCatalogue, build_cell_catalogue, count_fragment_yield, score_pair_sequenceability). Updated `sg_solver.py` (ObjectiveWeights: suspension_chain_bonus/harmonic_direction_bonus; SolverContext: allow_suspensions, prefix_degrees; suspension chain BoolVars). Updated `sg_objective.py` (PairQualityScore, score_pair_quality). Updated `sg_generate.py` (_generate_countersubject with transformation-guided kopfmotiv + hybrid body solver + CP-SAT fallback; cell catalogue; pair quality gate). Added `cs1_transform`, `cs2_transform`, `cell_catalogue` to GeneratedSubjectPair. Tests: 10 transform, 5 cells, 3 objective_pair, 10 new generate. Invention produces inverted_augmentation CS; fugue falls back to CP-SAT (compound Jv too restrictive for transform candidates).

Bob: Invention CS kopfmotiv shows audible kinship (inverted augmentation). Body too sparse (augmented km consumes 50% of duration). Fugue CS generic (no transform). No suspensions. CS2 == CS1 in degrees.
Chaz: Augmentation duration cap needed; compound Jv adjustment threshold too strict; suspension bonus too low vs figure_weight; CS2 needs diversity constraint.

## 2026-03-16 — T4 (CP-SAT): Solver + Pipeline + Integration

Created `src/subject_generator/sg_solver.py` (CP-SAT model builder with 7 hard constraints + 4 objective terms) and `src/subject_generator/sg_generate.py` (full pipeline: phases 0-5 producing GeneratedSubjectPair). Added `contour` field to ResolvedBrief and brief_resolver. Created `tests/sg_solver_test.py` (9 checks) and `tests/sg_generate_test.py` (8 checks). R014 relaxation: inversion consonance falls back to chord tones when empty.

## 2026-03-16 — T3 (CP-SAT): Kopfmotiv Search + Objective Scoring

Created `src/subject_generator/sg_objective.py` (KopfmotivCandidate, 6 scoring/ranking functions) and `src/subject_generator/sg_kopfmotiv.py` (search_kopfmotiv with exhaustive enumeration + 10 hard filters). Created `tests/sg_objective_test.py` (7 checks) and `tests/sg_kopfmotiv_test.py` (11 checks). All parallel-fault checks use subject_checker MIDI path. Ranking: fugue prefers stretto, invention prefers sequenceability.

## 2026-03-16 — T2 (CP-SAT): Rhythm Enumeration + Constants

Created `src/subject_generator/sg_rhythm_enum.py` with `enumerate_rhythm_patterns` (4 archetypes: running, dotted, suspensive, mixed) and `classify_beats`. Added 8 CP-SAT constants to `sg_constants.py`. Created `tests/sg_rhythm_enum_test.py` with 10 check functions.

**Chaz:** Running produces single equal-value pattern. Dotted fills with long-short pairs. Suspensive enumerates barline-crossing merges via `_barlines_in_zone`. Mixed enumerates 2^(n-1)-1 bar assignments. Strong-beat filter exempts suspensive/mixed (idiom ties across strong beats). All patterns assert VALID_DURATIONS and exact-sum invariants.

## 2026-03-15 — T8: Checker and Scorer

Added domain types (VoiceEvent, IntervalPoint, ParallelFault, EntryValidityMap, CellStretchMap). Created subject_library.py (validate_pair, consonance_set, inversion_check, SubjectLibrary with load/get/get_validity/get_cell_stretch_map). Created subject_checker.py (build_voice_events, find_common_offsets, compute_interval_sequence, detect_parallel_faults, check_treatment, compute_cell_stretch_map, check_pair). Created subject_scorer.py (score with 6 component scorers, FUGUE_WEIGHTS and INVENTION_WEIGHTS). 54 tests across 3 test files.

**Bob:** Subject09 inversion faults detected in all 11 canonical keys. Statement clean everywhere. Sustain-overlap correctly detected at common offsets (D013). Stretto faults at offset 1/2 produce parallel octaves.

**Chaz:** No duplication of detect_parallel_faults or CHORD_TONES. Local pitch helpers in subject_checker.py necessary per M006. find_common_offsets implements D013 via event.onset <= t < event.end check on both voices.

## 2026-03-15 — T7d: top-level generate

Implemented `generate` in `src/subject_generator.py`. Wires all 5 layers, relaxation loop, answer generation, CS1/CS2, and codetta into a single deterministic pipeline. Added `_has_leap_crossing` guard. try/except for fortspinnung boundary (L001 exception). Replaced 17 test stubs with real assertions. All 42 tests pass.

**Bob:** Deterministic: same seed → same result. Exhaustion: RuntimeError naming the unsatisfied constraint. Codetta zone correctly reflects presence/absence.

**Chaz:** Single `rng` at line 1116. `current_brief = apply_relaxation(...)` preserves immutability. Leap crossings retry without consuming relaxation steps. Fortspinnung boundary try/except justified by module-boundary constraint.

## 2026-03-15 — T7c: generate_codetta

Implemented `generate_codetta` in `src/subject_generator.py`. Stepwise scalar walk from kadenz to answer opening degree, 1-2 bars of equal-value notes. Three codetta modes: required (always), none (never), optional (only when kadenz degree is not a chord tone of answer harmony). Added 4 tests. All 42 tests pass.

**Bob:** Pure scalar ascent [2,3,4,5] in crotchets. Every step exactly 1 degree. Suppressed when unnecessary.

**Chaz:** Walk via `_wrap_degree(current + direction)`. Optional check via `CHORD_TONES` membership. No shared state.

## 2026-03-15 — T7b: generate_cs2

Implemented `generate_cs2` in `src/subject_generator.py`. Three-distance check (d1, d2, d2-d1) at strong beats against both subject and CS1. Added `_least_faulty_chord_tones` fallback and `_split_to_valid` for duration integrity. Fixed `_enforce_cs_interlock` to use swap-first strategy preserving total duration. All 38 tests pass.

**Bob:** Three voices diverge from downbeat unison — subject running, CS1 sustained, CS2 mixed. All pairwise intervals consonant. d3 (ninth) not more restrictive than d2 (twelfth) for [9,11].

**Chaz:** `d3 = d2 - d1` derived at line 1224. Two-filter consonance at 1278-1297. Interlock via swap-then-merge preserves exact total duration. Precondition fixed: `len(cs1_degrees) == len(cs1_durations)` replaces incorrect note-count equality with subject.

## 2026-03-15 — T7a: generate_cs1

Implemented `generate_cs1` in `src/subject_generator.py`. Added 7 helpers: `_build_onset_list`, `_degree_sounding_at`, `_cs_note_count` (complementary density), `_cs_slot_durations` (long-short pairs), `_enforce_cs_interlock` (merge at slot boundaries to break consecutive simultaneous attacks), `_fix_cs_total_duration`, `_fill_cs_degrees`. Replaced 2 test stubs with real implementations. All 38 tests pass, no regressions.

**Bob:** CS opens on unison with subject, then sustains through running quavers — clean rhythmic contrast. Only beat 1 has simultaneous attack; beat 3 occupied by CS sustain. Voices interlock. All strong-beat intervals consonant.

**Chaz:** Consonance via `(subj - cs) % 7 in safe_set`. Interlock via single-pass merge in `_enforce_cs_interlock`. Total duration fixed by last-note adjustment. No shared mutable state — deterministic under same seed.

## 2026-03-15 — T6: Layer 5, templates, relaxation

Implemented 3 functions in `src/subject_generator.py`: `verify_stretto_and_inversion` (Layer 5 — Check A inversion consonance + Check B stretto via `stretto_constraints.evaluate_offset`), `kopfmotiv_from_template` (random walk with safe intervals, span/direction/closing constraints), `apply_relaxation` (3-step protocol: coarsen rhythm, widen length, increase offset). Added 4 helpers: `_is_consonant_at_all_distances`, `_is_strong_beat_onset`, `_duration_to_slots`, `_degree_to_midi`. Added 8 new tests.

**Bob:** No pipeline output. Kopfmotiv template `[1, 3, 2, 1]` is compact scalar gesture with direction change. Credible fugue head.

**Chaz:** `_is_consonant_at_all_distances` wires to existing `_safe_intervals_for_distance` — no §11 table duplication. Stretto checking delegates to `stretto_constraints` (T2). `apply_relaxation` uses `dataclasses.replace` for L022 compliance.

## 2026-03-15 18:30 — T5: Layers 1-4

Implemented 6 functions in `src/subject_generator.py`: `detect_answer_type`, `compute_zone_boundaries`, `build_harmonic_skeleton` (Layer 1), `select_strong_beat_degrees` (Layer 2), `apply_rhythmic_archetype` (Layer 3), `fill_weak_beats` (Layer 4). Added 14-chord tone tables, progression tables, consonance-interval computation, semitone maps. Updated 3 tests from stub assertions to real assertions. 39/39 tests pass.

**Bob:** No audible output (infrastructure). Test degree sequence has clean scalar opening but degenerates into neighbour-tone oscillation. Kadenz lacks directional close.

**Chaz:** Weak-beat filling neighbour branch too rigid (`_generate_weak_beats`). Kadenz approach shaping absent. Both deferred to T7.

**Open:** Weak-beat musical quality; no end-to-end generation yet.

## 2026-03-15 17:00 — T4: Subject generator stubs

Created `src/subject_generator.py` (13 stubs, 7 constants) and `tests/subject_generator_test.py` (25 tests). All 25 tests collected; 21 PASS, 4 FAIL with NotImplementedError (direct-call tests per spec). Zero import/type/attribute errors. No regressions (35 pre-existing tests still pass).

## 2026-03-15 16:30 — T3: Brief Resolver

Created `data/genres/invention.genre.yaml`, `data/genres/fugue_3.genre.yaml`, `src/brief_resolver.py`, and `tests/test_brief_resolver.py` (18 tests). `resolve()` implements the 9-step chain: load+validate genre YAML, load+validate affect YAML, resolve home_key and key path, choose archetype, derive stretto_offset, emit L021 warnings, return frozen ResolvedBrief.

## 2026-03-15 14:00 — T2: Bring Existing Code Forward + Answer Generator

Copied four utility modules into `src/` and wrote a new `src/answer_generator.py` plus 13 tests.
Files created: `src/thematic_transform.py` (verbatim), `src/stretto_analyser.py` (minus removed types/function), `src/stretto_constraints.py` (constants inlined), `src/harmonic_grid.py` (constants inlined), `src/answer_generator.py` (full rewrite, no motifs imports), `tests/test_answer_generator.py` (13 tests).
All import checks pass. All structural constraints satisfied.

## 2026-03-12 — POC-2: Second-generation proof of concept

Created `POC/proof2.py` generating a 24-bar 2-voice C major invention from subject09.

**Bob:** Entries sound like a student invention — subject recognisable in all six appearances (statement, inversion, stretto). No voice crossings. Episodes fill all 4 beats per bar. 2-bar episodes are thin but correct; 4-bar episode (bars 17-20) has genuine sequential motion. Am episode (bars 9-10) has rough passing tones (diminished-fifth fragment). Cadence resolves cleanly to C.

**Chaz:** Register target uses piecewise interpolation with climax bar. assign_octaves has 3-phase register preference. Episode strong beats clamped to register. Passing-tone octave search constrained to +-6 semitones of bounds. Remaining faults: Am episode passing tones, bass register overshoot in 4-bar episode beat 4.

**Open:** Am episode diminished-fifth fragment; bass passing-tone register clamping; no parallel-fifth check in episodes.
