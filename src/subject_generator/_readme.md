# subject_generator

The **subject generator** — the mandatory source of a piece's thematic material. Subjects are
generated here and nowhere else; a raw mined head is never used directly. A subject is built
in phases (kopfmotiv → continuation → answer → countersubject), searched under a CP-SAT
solver, scored, gated, and only then admitted to a library.

**Phase 1 — the kopfmotiv (the head)**

- `kopfmotiv.py`, `km_types.py`, `kopfmotiv_archetype.py` — the head and its archetypes.
- `kopfmotiv_search_pool.py`, `kopfmotiv_search_select.py`, `kopfmotiv_filters.py`,
  `kopfmotiv_evaluate.py`, `kopfmotiv_viewpoints.py`, `kopfmotiv_sequence.py` — the search:
  build a pool, filter it, evaluate on several viewpoints, select.

**Phase 2 — cells and zones**

- `zones.py` — the head / spinning / cadence zones a subject is divided into.
- `subject_cell_b.py` — the subject's secondary cell (cell B) and the minimum duration its
  checker and scorer derivations share, declared once (#0198).
- `cells.py`, `cells_extract.py`, `cells_pairing.py`, `cells_types.py` — the cell catalogue:
  extraction, dedup, two-voice consonance, fragment yield, sequenceability.
- `cell_tables*.py` — vertical compatibility and horizontal chaining tables for episode cells,
  with their tick geometry and diverse-subset selection.
- `layer1_harmony.py` — the harmonic layer under the subject.

**Phase 3 — continuation**

- `continuation.py` and its helpers — fort/kad enumeration, duration-split enumeration, the
  per-candidate solver context, the RNG-free parallel solve, and the sequential replay.
- `codetta.py` — the stepwise bridge from cadence to answer opening.

**Phase 4 — answer and countersubject**

- `answer_generator.py` — the tonal or real answer.
- `countersubject.py` + `countersubject_*.py` — CP-SAT countersubject generation with a
  transformed head prefix, the dud-beat screen, the realised-pitch gate, rhythm-life scoring
  and the solve.
- `cs_contributions*.py` — the countersubject's contributions: dissonance, parallels,
  suspensions.

**The solver and objective**

- `solver.py`, `solve_pool.py`, `solver_spine.py`, `solver_tables.py`,
  `solver_degree_constraints.py`, `solver_contour_span.py`, `solver_pitch_level.py`,
  `solver_seam*.py` — the constraint model.
- `objective*.py`, `solver_objective_*.py` — head scoring, pair consonance and quality,
  transform counts, and the final ranking.

**Transforms**

- `transform.py`, `transform_catalogue.py`, `transform_consonance.py`,
  `transform_cs_kopfmotiv.py`, `transform_result.py` — the treatment vocabulary and its
  invertibility checks.
- `spun_cell.py` — the spun-cell form of the material.

**Generation, gating and scoring**

- `generate.py` and `generate_*.py` — the candidate cascade and assembly, seed setup and
  context, the statement gate, and stretto ranking.
- `subject_checker*.py` — the falsifiable checks: cells, pitch, treatments, voices.
- `subject_scorer*.py` — melodic, harmonic, cell, onset and stretto scoring.
- `subject_stretto.py`, `subject_stats.py` — stretto capability and statistics.

**Double counterpoint search**

- `subject_dcp_search.py`, `subject_dcp_pool.py`, `subject_dcp_run.py`,
  `subject_dcp_certify.py`, `subject_dcp_stats.py`, `subject_dcp_report.py` — the DCP search
  and its certification.

**Library and output**

- `subject_library*.py` — the admitted subject library, its consonance and validation rules,
  the second countersubject, and YAML persistence.
- `subject_writer*.py` — write a generated pair out: events (with cells), MIDI, YAML (fields
  and tables), and the statistics report.
- `rules.md` — the generator's own rules document.

## Outputs

`GeneratedSubjectPair` objects and the admitted subject library, persisted as
`.subject.yaml`, plus audition MIDI and statistics reports for the generated candidates.
