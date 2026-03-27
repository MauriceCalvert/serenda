# Completed

## 2026-03-21 23:45 UTC — Subject Generator Corrections: global range propagation + CS stepwise objective

Global pitch-level propagation through solver zones (km → fort → kad) with junction-aware pl[0]. SUBJECT_MAX_SPAN_DIATONIC=9 constrains total subject range to a 10th. span_bonus=0 for invention stops range-seeking. STEPWISE_BONUS=25 in CS solver objective rewards degree-adjacent motion. Subject range reduced from 17 to 15 semitones; CS stepwise fraction increased from ~25% to 62.5%.

## 2026-03-21 22:43 UTC — Exordium Implementation: answer_interval + exordium demo writer

Added `answer_interval` parameter (5 or 8) to genre YAML, domain, brief_resolver, answer_generator, and subject_generator. Invention uses octave answer (interval=8, same degrees, same key). Fugue uses 5th answer (interval=5, tonal mutation, dominant key). Renamed `key_journey_*` to `development_journey_*` in YAML; brief_resolver constructs full journey from exposition keys + dev journey + [I]. New `tools/exordium_writer.py` generates subject once with shared parameters, then renders both exordium demos using the same subject/CS but different answers. Bob: same subject, two audibly different answers. Chaz: data flows correctly end-to-end.

## 2026-03-20 16:18 UTC — Replace blocks with vertical + horizontal cell tables

Deleted EpisodeBlock. CellTables has vertical (compatibility) and horizontal (chaining) dicts. Cell extraction skips first half bar, starts on strong beats only. Runtime chaining in demo section 9.

## 2026-03-20 14:30 UTC — Add pitch_reversal transform

New transform reverses degrees, keeps durations. Added to episode cell transforms. Tests added.

## 2026-03-20 14:09 UTC — Cell Compatibility Revised: Episode Blocks + Tight YAML

Rewrote cell extraction (min 3/4 duration, original+inversion only), added 2-bar episode block assembly, block-based compatibility table. Compact YAML output with flow-style arrays. Removed vet_cells. Tests updated.

## 2026-03-20 12:58 UTC — Cell Compatibility Table + Subject YAML Writer

Added cell vetting, pairwise compatibility table, YAML writer, and episode cell demo section. domain.py: CompatEntry, CellCompatibilityTable, compatibility_table field. cells.py: vet_cells, build_compatibility_table, zone tagging fix. generate.py: wired vetting + rejection. subject_writer.py: write_yaml, section 9 cell demo. Tests in sg_cells_compat_test.py.
