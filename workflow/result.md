# Result: Replace blocks with two separate tables

## Code Changes

### domain.py
- Deleted `EpisodeBlock`.
- Replaced `CellCompatibilityTable` with `CellTables`: vertical (compatibility), horizontal (chaining), episode_fit_cells.
- Renamed `GeneratedSubjectPair.compatibility_table` -> `cell_tables`.

### cells.py
- Deleted: `assemble_episode_blocks`, `_make_block`, `_source_diversity`, `BLOCK_DURATION_BARS`.
- Renamed `build_compatibility_table` -> `build_cell_tables`: builds both vertical and horizontal tables in one pass.
- Renamed `_is_block_clean_at` -> `_is_cell_clean_at`: operates on Cell directly.
- Updated `_extract_cells_from_source`: skips first half bar, cells must start on strong beats.
- Added `bar_length` and `metre` parameters to `build_cell_catalogue` and `_extract_cells_from_source`.

### generate.py
- Replaced block pipeline with: `build_cell_catalogue` -> `build_cell_tables`.
- Passes `bar_length` and `metre` to final catalogue build.
- Rejection uses `episode_fit_cells`.

### subject_writer.py
- YAML output: `episode_cells` + `chaining` sections replace `episode_blocks`.
- Section 9: runtime-chained 2-voice episode using horizontal table for successor selection.
- Added `_best_chain_successor` helper.

## Verification
Pipeline: 45 cells, 990 vertical pairs, 931 horizontal chains, best pair clean=32. YAML loadable. No blocks anywhere.
