# TODO

Conductor reads at chat start.

## Current state

CP-SAT constraint pipeline operational (2026-03-16). 129 tests, 129 passed.
Subject generator produces subjects with CS via exhaustive kopfmotiv search
+ CP-SAT continuation + CP-SAT countersubject. All subjects have near-identical
rhythm (root cause: `rhythm_density` assigns a single base note value).

Subject checker validated against subject09, subject17, subject19 (2026-03-12).
subject17 is the best; subject09 inversion unusable; subject19 severely constrained.

Design and specs complete. All interface contract gaps resolved.
Cell catalogue (`cells.py`) builds raw extraction but has no quality gate.
Episode planner does not use the catalogue; `fragment_from` extracts directly.

---

## Now

### ACTIVE: Replace `rhythm_density` with `notes_per_bar`

Affect specifies `notes_per_bar: [min, max]` (e.g. [3, 5] for Freude).
System enumerates all valid-duration partitions per zone. See full design
in previous revision of this file (git) or subject_architecture.md §21.

Files to change: domain.py, 8 affect YAMLs, brief_resolver.py, sg_constants.py,
sg_rhythm_enum.py (full rewrite), sg_generate.py, and 3 test files. See
subject_architecture.md §21 Phase 1 for zone-specific rhythm rules.

### Deferred fixes

- G8 in `episode_planner.md`: `imitation_offset_for` threshold wrong.
- F2 in `episode_renderer.md` step 3: index `spec.octaves[voice]` by
  fragment position `j`, not bar loop variable `i`.
- F3 in `cadence_renderer.md`: document template durations as fraction-of-bar.
- Delete diagnostic files: `diag_cs.py`, `diag_rhythm.py`, `diag_rank.py`,
  `diag_variety.py`, `diag_seeds.py`.
- Remove diagnostic prints from sg_generate.py.
- Old monolithic `data/rhetoric/affects.yaml` retains dispositio, energy_levels,
  key_characters, rhythm_patterns — dead code for affects section. Clean up.

---

## Next

### Cell catalogue: episode fitness validation

The cell catalogue (`cells.py`) extracts every 3-5 note subsequence from
subject, CS, answer, and all transforms, deduplicated by interval+duration.
`count_fragment_yield` reports ~1000 consonant pairs. This number is
meaningless — it counts pairs that don't clash at offset 0, not pairs
that can build episodes.

**Problem:** no quality gate between raw extraction and episode use. The
episode planner (`fragment_from`) bypasses the catalogue entirely, extracting
head/tail directly. The `CellStretchMap` type exists in the grammar but is
never populated. None of the fitness criteria that make a cell usable for
sequential episodes are evaluated.

**Required fitness tests for each cell:**

1. **Sequenceability by step.** Transpose the cell up and down by a diatonic
   second. At each level, check strong-beat consonance against the cell
   itself (self-sequence) and against every other candidate cell in the
   working set. Count the number of clean transposition levels (1st through
   5th). A cell clean at 0 levels is useless for episodes.

2. **Self-compatible at stretto.** Overlap the cell with itself at offsets of
   one beat, half bar, and full bar. Check for parallel perfect intervals at
   each offset. Record the set of clean offsets. Populate `CellStretchMap`
   with results.

3. **Pair compatibility matrix.** For every pair of cells (A, B), check
   two-voice consonance at multiple interval offsets (3rd, 6th, octave, 10th).
   Record which pairs combine and at which intervals. Cells with no valid
   pairings are dropped. Cells that combine with many others are ranked
   highest.

4. **Rhythmic complementarity.** For each pair, check that attack patterns
   are non-coincident on at least 30% of beats (PR-026 threshold). Pairs
   with identical attack profiles are downgraded.

**Output:** a compatibility matrix (cells × cells) scored by number of
valid combinations. Primary cell = kopfmotiv (cell A), secondary cell =
fortspinnung tail (cell B), per subject_architecture.md §18.2. Cells
tagged by zone of origin (currently all tagged `source_zone: "full"`).

**Replaces:** `count_fragment_yield` (delete or rewrite to use the matrix).

**Design:** pair_design.md §12 (Cell Compatibility Table). Cells are
substantial phrases (minimum 0.75 whole notes), extracted as original +
inversion only. Assembled into 2-bar episode blocks. Sliding-window
compatibility check on blocks. CellCompatibilityTable stored on
SubjectPair. Consumed by episode planner.

**Wires to episode planner:** replace `fragment_from` (direct extraction)
with catalogue lookup ranked by the compatibility matrix. Wire
`CellStretchMap` into `select_imitation_offset` (currently always None).
Tag cells by zone (kopfmotiv vs fortspinnung) using `zone_boundaries`
parameter already passed to `build_cell_catalogue` but currently ignored.

**Acceptance criterion:** a generated subject pair reports ≤10 episode-fit
cells (not ~1000 raw pairs), each with a sequenceability score 0-5 and a
list of compatible partners. The episode planner selects from this vetted
set, not from raw extraction.

---

## Roadmap

- **Subject09 CS revision:** inversion faulty in every key. Rewrite CS or
  restrict to statement + stretto offset=1/4.
- **Subject19 CS/stretto revision:** single stretto offset faulty in 9/11
  keys. Needs new CS or verified alternative offset.
- **PedalSpec:** not yet in domain.py or FormalPlan. Implement when pedal
  passages are added to planner.
- **Counterpoint checker:** cross-section boundary faults. Subject_checker
  handles within-entry; this handles rendered output. Spec before first
  musical evaluation.
- **Stub codebase + structural test suite:** deferred until global planner
  design settled. Include test_init_empty (L018) and test_filenames_unique
  (M006) in first test file.
- **Subject authoring tool:** standalone script in `tools/` that runs
  check_pair across CANONICAL_KEYS and prints validity table.
- **Nested tension arcs + dispositio mapping:** design written in
  planner_design.md. Replaces single piecewise-linear tension curve
  with global envelope × regional phase. Dispositio labels (exordium
  through peroratio) assigned from genre-specific templates in
  `data/rhetoric/dispositio/`. Transfer functions (tension → density,
  activity, register, integration) are affect-dependent, in affect YAML.
  Regional shape functions are data, indexed by dispositio label.
  arc_planner interface unchanged externally; internals replaced.
