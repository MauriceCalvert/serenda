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

