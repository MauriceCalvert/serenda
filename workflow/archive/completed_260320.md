# Completed

## 2026-03-20 16:18 UTC — Replace blocks with vertical + horizontal cell tables

Deleted EpisodeBlock. CellTables has vertical (compatibility) and horizontal (chaining) dicts. Cell extraction skips first half bar, starts on strong beats only. Runtime chaining in demo section 9.

## 2026-03-20 14:30 UTC — Add pitch_reversal transform

New transform reverses degrees, keeps durations. Added to episode cell transforms. Tests added.

## 2026-03-20 14:09 UTC — Cell Compatibility Revised: Episode Blocks + Tight YAML

Rewrote cell extraction (min 3/4 duration, original+inversion only), added 2-bar episode block assembly, block-based compatibility table. Compact YAML output with flow-style arrays. Removed vet_cells. Tests updated.

## 2026-03-20 12:58 UTC — Cell Compatibility Table + Subject YAML Writer

Added cell vetting, pairwise compatibility table, YAML writer, and episode cell demo section. domain.py: CompatEntry, CellCompatibilityTable, compatibility_table field. cells.py: vet_cells, build_compatibility_table, zone tagging fix. generate.py: wired vetting + rejection. subject_writer.py: write_yaml, section 9 cell demo. Tests in sg_cells_compat_test.py.
