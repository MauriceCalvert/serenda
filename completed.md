# Completed

Player prepends here after each completed phase. Most recent first.

---

## T5 — Zone-Specific Rhythm Patterns | 2026-03-16T18:00

Added zone-specific rhythm enumeration: Kopfmotiv gets long-opening + uniform,
Kadenz gets cadential broadening (body → crotchet → minim), Fortspinnung
"running" gets uniform + strong-beat pillar variants. New constants
LONGER_DURATION and LONGER_2 in sg_constants.py. sg_generate.py passes
zone=zone_name. Six new/replaced tests. All checkpoint items verified.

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

## T1 — Infrastructure Types | 2026-03-15 (session start)

Created `src/domain.py` (15 frozen dataclasses, TREATMENT_VOCABULARY constant),
`src/key_journey_resolver.py` (resolve_journey, truncate_journey, 6 module-level constants),
and `tests/test_key_journey_resolver.py` (14 tests: 2 infra stubs + 12 from spec).
Chaz checkpoint passed (code review).

---

