---
id: 89
slug: dead-code-in-subject-generator-and-planner
severity: low
scope: subject_generator, planner
rules: [A007]
blocked_by: []
disposition: implemented
---

# Eighteen unreferenced module-level symbols (and one whole module) are dead

## Repro

AST-extract every top-level def/class under `src/`, word-boundary-grep each
across `src/ tests/ tools/`. The following have zero references outside
their own definition:

- `subject_generator/stretto_analyser.py` — the **entire module**; its name
  is never imported (`StrettoAnalysis`, `find_stretto_offsets`,
  `count_self_stretto`).
- `subject_generator/stretto_constraints.py` — `evaluate_all_offsets`,
  `score_stretto`.
- `subject_generator/harmony.py` — `has_consonant_pair`,
  `is_consonant_at_all_distances`, `least_faulty_chord_tones`.
- `subject_generator/cells.py` — `find_cells_for_zone`.
- `subject_generator/kopfmotiv.py` — `_check_contour`, `_check_direction_change`.
- `subject_generator/metre.py` — `duration_to_slots`.
- `subject_generator/subject_checker.py` — `_degree_to_pitch_class`.
- `subject_generator/subject_writer.py` — `_degree_to_opening_midi`.
- `subject_generator/subject_yaml.py` — `load_subject_yaml`.
- `planner/cadence_planner.py` — `cadence_bar_range`.
- `planner/formal_planner.py` — `default_total_bars`.
- `planner/thematic_transform.py` — `extract_interval_pattern`.

All dead symbols cluster in `subject_generator/` and `planner/` — the
packages that churned hardest during the recent rewrites — i.e. abandoned-
approach residue. The large `episode/` files have no dead module-level
symbols.

## Fix

Delete each symbol after re-confirming zero references; cascade to imports
and helpers that become zero-ref as a result; delete a whole module when its
surface goes empty. Removing unreferenced code cannot change output —
behaviour-preserving by construction; the full suite must stay green.

## Resolution

Merged @99bf729 (branch commit 2144815). **-1016 LOC**, all pure deletions:

- Whole modules removed: `stretto_analyser.py` (218) and
  `stretto_constraints.py` (325) — neither was imported anywhere; the live
  `score_stretto` references are to `score_stretto_viability`, a distinct
  symbol, untouched.
- In-file symbols + their zero-ref cascades removed from `harmony.py`,
  `cells.py` (cascade: `adjust_cell_pitches`, `_score_cell_quality`,
  `_preserves_cell_contour` + dead imports), `kopfmotiv.py`, `metre.py`,
  `subject_checker.py`, `subject_writer.py`, `subject_yaml.py` (kept —
  `save_subject_yaml` is live, only `load_subject_yaml` removed),
  `cadence_planner.py`, `formal_planner.py`, `thematic_transform.py`.
- Nothing skipped for live references. Suite green (773 passed),
  `validate.py` OK, and `full.yaml` seed 13 produced a `.note`/`.mid`
  **byte-identical** to the pre-change baseline.

