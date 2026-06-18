# Completed

## 2026-03-16 — T4 (CP-SAT): Solver + Pipeline + Integration

Created `src/subject_generator/sg_solver.py` (CP-SAT model builder with 7 hard constraints + 4 objective terms) and `src/subject_generator/sg_generate.py` (full pipeline: phases 0-5 producing GeneratedSubjectPair). Added `contour` field to ResolvedBrief and brief_resolver. Created `tests/sg_solver_test.py` (9 checks) and `tests/sg_generate_test.py` (8 checks). R014 relaxation: inversion consonance falls back to chord tones when empty.

## 2026-03-16 — T3 (CP-SAT): Kopfmotiv Search + Objective Scoring

Created `src/subject_generator/sg_objective.py` (KopfmotivCandidate, 6 scoring/ranking functions) and `src/subject_generator/sg_kopfmotiv.py` (search_kopfmotiv with exhaustive enumeration + 10 hard filters). Created `tests/sg_objective_test.py` (7 checks) and `tests/sg_kopfmotiv_test.py` (11 checks). All parallel-fault checks use subject_checker MIDI path. Ranking: fugue prefers stretto, invention prefers sequenceability.

## 2026-03-16 — T2 (CP-SAT): Rhythm Enumeration + Constants

Created `src/subject_generator/sg_rhythm_enum.py` with `enumerate_rhythm_patterns` (4 archetypes: running, dotted, suspensive, mixed) and `classify_beats`. Added 8 CP-SAT constants to `sg_constants.py`. Created `tests/sg_rhythm_enum_test.py` with 10 check functions.

**Chaz:** Running produces single equal-value pattern. Dotted fills with long-short pairs. Suspensive enumerates barline-crossing merges via `_barlines_in_zone`. Mixed enumerates 2^(n-1)-1 bar assignments. Strong-beat filter exempts suspensive/mixed (idiom ties across strong beats). All patterns assert VALID_DURATIONS and exact-sum invariants.

## CS Rhythm Pre-filtering | 2026-03-16

Added `score_rhythmic_complementarity` to `sg_rhythm_enum.py`: scores CS rhythm
candidates by fraction of non-trivial onsets that fall between fixed-voice onsets.
`_solve_best_cs_safe` in `sg_generate.py` now sorts CS rhythms by complementarity
score descending and caps at `CS_RHYTHM_CANDIDATES_MAX` (50). Reduces solver calls
from ~1476 to <=50 for a 2-bar 4/4 subject. Three new tests in `sg_rhythm_enum_test.py`.

Bob: CS attacks now interleave with subject attacks rather than doubling. Two
genuinely independent rhythmic streams. Generation fast enough for iteration.

Chaz: Scoring function is O(n) onset arithmetic. Cap eliminates homophonic
doublings (score 0.0) and single-onset rhythms. Top 50 by complementarity retained.

---

## Rhythm variety diagnosis + generate_n + scoring fix | 2026-03-16

**generate_n:** Rewrote `sg_generate.py`. `generate()` now calls `generate_n(top_n=1)`.
`generate_n` collects ALL feasible (kopfmotiv × fort × kad) combinations, deduplicates
by degree sequence, sorts by score, returns top N with CS/answer/codetta per subject.
`_solve_best_cs` renamed `_solve_best_cs_safe`, returns None instead of asserting.
Diagnostic logging throughout pipeline.

**subject_writer.py:** Now calls `generate_n(top_n=N)` for one seed, writes one
file per subject. Filenames: `{affect}_{key}_{seed}_{rank}.mid`.

**KopfmotivCandidate scoring:** Added `n_distinct_durations` field. Rhythm variety
(normalised 0–1) included in weighted score with 15% weight. `rank_candidates` sort
key includes `n_distinct_durations`. 3-note long-opening kopfmotiv `[crotchet,
quaver, quaver]` now outranks 4-note uniform `[quaver×4]` when other metrics tie.

**invention.genre.yaml:** `subject_length_bars: [2, 2]` (was [2, 4]).

**Diagnosis result (10 subjects, seed 42):** All 10 have different degree sequences.
But only 2 rhythmic templates exist: the kopfmotiv opener + uniform quavers + cadential
broadening. Root cause: the `rhythm_density` system assigns a single base duration
(quaver at "moderate") and zone adjustments only lengthen — they never subdivide.
With 1 fortspinnung pattern and 1 kadenz pattern, the body is identical for all
subjects. The solver is deterministic, so identical constraints produce identical results.

**Design conclusion: `rhythm_density` must be replaced with `notes_per_bar`.** See
todo.md for the full design.

## CS INFEASIBLE Fix — KopfmotivCandidate degree/duration mismatch | 2026-03-16

**Root cause:** `generate()` hardcoded `km_rhythm = km_patterns[0]`, but the
winning kopfmotiv candidate could use a different rhythm pattern (different note
count). With 2 kopfmotiv patterns (3-note long-opening, 4-note uniform), a
4-degree winner paired with the 3-note rhythm produced 12 degrees / 11 durations.
The shifted onset mapping put degree 6 over chord V at onsets 1.0 and 1.5, where
no V chord tone {2,5,7} is consonant with degree 6 at distance 7. Every CS rhythm
was killed at those strong beats.

**Fix (4 files):**
- `sg_objective.py`: Added `durations: tuple[Fraction, ...]` to `KopfmotivCandidate`.
  `score_kopfmotiv` stores the candidate's durations.
- `sg_generate.py`: `km_rhythm = list(km.durations)` instead of `km_patterns[0]`.
- `sg_generate.py`: `_solve_best_cs` now passes `zone="fortspinnung"` and `zone_onset`
  to `enumerate_rhythm_patterns`, and tries both complementary and subject-own density
  (deduped). Independent improvement, not the root cause.
- `sg_objective_test.py`: Added `durations` field to test `KopfmotivCandidate` constructions.

**Result:** 129 tests, 129 passed, 0 failed.

---

## T5 — Zone-Specific Rhythm Patterns | 2026-03-16T18:00

Added zone-specific rhythm enumeration: Kopfmotiv gets long-opening + uniform,
Kadenz gets cadential broadening (body → crotchet → minim), Fortspinnung
"running" gets uniform + strong-beat pillar variants. New constants
LONGER_DURATION and LONGER_2 in sg_constants.py. sg_generate.py passes
zone=zone_name. Six new/replaced tests. All rhythm/solver/kopfmotiv tests pass
(121 passed). **8 sg_generate integration tests FAIL** — see below.

Post-T5 status: sg_rhythm_enum tests all pass, but `_solve_best_cs` in
sg_generate.py now returns INFEASIBLE for every CS rhythm pattern. Root cause:
the subject's duration structure changed (Kopfmotiv now has a crotchet opening,
Kadenz has broadened minim), but `_solve_best_cs` still calls
`enumerate_rhythm_patterns` without `zone=` (defaults to "fortspinnung"), and
uses `_complementary_density` (moderate→sparse = all crotchets). The CS rhythm
does not match the subject's new mixed-duration structure, making pairwise
consonance constraints at common offsets unsatisfiable.

---

## Post-T4 Fixes (conductor, not via brief) | 2026-03-16

- **sg_solver.py**: `num_workers=1` for determinism (was 0 = auto, non-deterministic).
- **sg_solver.py**: "descending" contour changed from `d[0] >= d[-1]` to strict
  non-ascending at every consecutive pair via `degree_distance` wrapping. Prevents
  ascending scale runs through octave boundary (e.g. 5,6,7,1,2,3,4,5).
- **sg_solver_test.py**: contour test updated to check per-step invariant.
- **tools/subject_writer.py**: added `key_signature` meta message to MIDI tempo track.
- **tools/subject_writer.py**: `_degrees_to_midi` now accepts `register` parameter;
  all voices clamped to harpsichord actuator ranges (RIGHT_HAND_RANGE 53-89,
  LEFT_HAND_RANGE 29-65).
- **tests/sg_rhythm_enum_test.py**: `check_init_empty` fixed to read file content
  (not `dir(src)`); `check_filenames_unique` excludes `__init__.py`.
- **tests/key_journey_resolver_test.py**: `check_filenames_unique` excludes `__init__.py`.
- **docs/Tier2_Design/subject_architecture.md**: §5 clarified archetype scope
  (Fortspinnung only); §21 Phase 1 rewritten with zone-specific rhythm rules.
- **docs/Tier3_Specs/subject_generator.md**: sg_rhythm_enum section rewritten with
  zone parameter and zone-specific logic; test section updated; LONGER_DURATION
  and LONGER_2 added to Constants section.

---

## T4 — CP-SAT Solver + Pipeline Rewrite | 2026-03-16

Created `src/subject_generator/sg_solver.py` (CP-SAT model builder: chord membership,
step resolution, tonic recurrence, closing degree, max leap, contour, parallel-fifth
avoidance, figure placement/oscillation/ascending/contrary-motion objectives).
Rewrote `src/subject_generator/sg_generate.py` (full pipeline: Phases 0–F, CS1/CS2
generation, answer + codetta). Added `contour` field to `ResolvedBrief` in domain.py
and threaded through brief_resolver.py. Solver set to `num_workers=1` for determinism.
Tests: 9 solver + 8 integration, all passing. 124 tests total, 0 failures.

---

## T3 — Kopfmotiv Search + Objective Scoring | 2026-03-16

Created `src/subject_generator/sg_objective.py` (count_clean_stretto_offsets,
count_clean_inversion_keys, count_transposable_levels, compute_fragmentation_score,
rank_candidates, score_kopfmotiv). Created `src/subject_generator/sg_kopfmotiv.py`
(exhaustive enumeration with 10 hard filters, KopfmotivCandidate dataclass,
search_kopfmotiv with per-genre ranking). Tests: 7 objective + 11 kopfmotiv.

---

## T2 — Rhythm Enumeration + CP-SAT Constants | 2026-03-16

Created `src/subject_generator/sg_rhythm_enum.py` (enumerate_rhythm_patterns for
running/dotted/suspensive/mixed archetypes, classify_beats). Added CP-SAT pipeline
constants to sg_constants.py (KOPFMOTIV_TOP_K, SOLVER_TIME_LIMIT_MS, objective
weights). Tests: 9 rhythm + 2 infra stubs.

---

