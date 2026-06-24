---
id: 89
slug: dead-code-in-subject-generator-and-planner
severity: low
scope: subject_generator, planner
rules: [A007]
blocked_by: []
disposition: open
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
