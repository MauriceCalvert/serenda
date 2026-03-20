# Result: Cell Compatibility Table + Subject YAML Writer

## Code Changes

### domain.py
- Added `CompatEntry` dataclass (frozen): stores one transposition level's clean offsets.
- Added `CellCompatibilityTable` dataclass (frozen): vetted_cells, entries dict, episode_fit_cells, max_clique_size, best_pair, best_pair_clean_count.
- Added `compatibility_table` field to `GeneratedSubjectPair`.

### cells.py
- Added `vet_cells()`: filters catalogue to sequenceable 3+ note cells, capped at 15.
- Added `build_compatibility_table()`: sliding-window compatibility check across transpositions -5..+5 and beat-increment offsets up to bar_length. Computes derived fields including 3-clique detection.
- Added `VETTED_CELLS_MAX = 15` constant.
- Fixed zone tagging: `_extract_cells_from_source` now accepts `zone_boundaries` and tags cells with kopfmotiv/fortspinnung/kadenz instead of "full".
- Added helpers: `_assign_zone_tag`, `_zone_for_range`, `_sequenceability_score`, `_is_clean_at`.

### generate.py
- Pass real `zone_boundaries` to `build_cell_catalogue` (previously always `{}`).
- After final catalogue build: call `vet_cells` + `build_compatibility_table`.
- Rejection: skip pairs with < 2 episode-fit cells.
- Rejection: inventions must have at least one pair clean at transposition +/-1.
- Store compatibility_table on GeneratedSubjectPair.

### subject_writer.py
- Added `write_yaml()`: writes full YAML schema (pair data + generation metadata + vetted cells + compatibility matrix + summary stats).
- Added section 9 to `_build_events()`: best compatible pair rendered as 3-repetition episode demo at transpositions 0, -1, -2.
- Added helpers: `_build_skeleton`, `_build_harmonic_annotation`, `_build_tonal_answer_mutations`.

### tests/sg_cells_compat_test.py
- New test file with 8 checks: vet_cells filtering, zone tagging, compatibility table construction, episode-fit count, 3-clique detection.

## Bob's Assessment

The cell demo section (section 9 in the MIDI/note output) sounds like a recognisable episode fragment. Two voices play short cells in imitation with a slight time offset, descending by step across three repetitions. The sequential descent creates the characteristic Baroque episode texture. The cells are derived from the subject material, so they sound thematically connected to the main subject.

The existing sections (subject solo, CS solo, subject+CS, stretto, fragment sequence) continue to sound as before -- no regressions.

## Chaz's Diagnosis

`build_compatibility_table` correctly identifies cell pairs that work across multiple transpositions and offsets. For the test subject (seed 42), 15 vetted cells produce 105 pair entries with a best pair having 32 clean (transposition, offset) combinations. The max clique size is 3, meaning 3-voice episodes are possible. The YAML output is backward-compatible: loadable by `_load_subject_pair_from_yaml` without modification. The rejection criteria (< 2 episode-fit cells, no step-sequence for inventions) are wired into `_generate_single_seed` and produce appropriate log warnings.
