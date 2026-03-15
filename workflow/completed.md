# Completed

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
