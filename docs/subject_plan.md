# Subject Generator Build Plan

Each task is one Claude Code chat. Tick the checkbox when done.
Dependencies must be complete before starting the next task.

---

## T1 — Infrastructure types
- [x] done

**Files to create:**
- `src/domain.py`
- `src/key_journey_resolver.py`

**Specs:**
- `docs/Tier3_Specs/domain.md` — all types in the Subject Generator Types section
- `docs/Tier3_Specs/key_journey_resolver.md` — full spec

**Dependencies:** none

**Notes:**
`domain.py` is pure dataclasses, no logic. Include all types: `SubjectPair`,
`EntrySpec`, `EpisodeSpec`, `CadenceSpec`, `DramaturgicArc`, `FormalPlan`,
`Instrument`, `Scoring`, `Note`, `SubjectZones`, `GeneratedSubjectPair`,
`ResolvedBrief`, `InstrumentProfile`, `IntervalVocabulary`, `SubjectScore`.
Treatment vocabulary constant. Key string convention comment.

`key_journey_resolver.py` has two functions: `resolve_journey` and
`truncate_journey`. Pure lookup arithmetic. Write all tests from the spec.

---

## T2 — Bring existing code forward + answer generator
- [x] done

**Files to create:**
- `src/thematic_transform.py`  (copy from `motifs/thematic_transform.py`, fix imports)
- `src/stretto_analyser.py`    (copy from `motifs/stretto_analyser.py`, fix imports)
- `src/stretto_constraints.py` (copy from `motifs/stretto_constraints.py`, fix imports)
- `src/harmonic_grid.py`       (copy from `motifs/harmonic_grid.py`, fix imports)
- `src/answer_generator.py`    (rewrite of `motifs/answer_generator.py`)

**Specs:**
- `docs/Tier3_Specs/answer_generator.md` — full spec

**Dependencies:** T1

**Notes:**
The four copy-forward files need import paths changed from `motifs.*` to
`src.*` (or relative imports within `src/`). No logic changes to those four.

`answer_generator.py` is a rewrite, not a copy. Three additions over the
`motifs/` version (subject_architecture.md §23):
1. Real-answer path (`answer_type == "real"` transposes +4 diatonic throughout).
2. `opening_degree` awareness (regions flip when `opening_degree == 5`).
3. `subject_modulates` support (assert `answer_key_path` present/absent as
   required; no degree-sequence logic change needed here).

Write all tests from the spec.

---

## T3 — Brief resolver
- [x] done

**Files to create:**
- `src/brief_resolver.py`

**Data files to create** (if not already present):
- `data/genres/invention.genre.yaml`
- `data/genres/fugue_3.genre.yaml`
- `data/rhetoric/affects.yaml`

**Specs:**
- `docs/Tier3_Specs/brief_resolver.md` — full spec
- `docs/Tier2_Design/subject_architecture.md` §3, §7, §9, §19

**Dependencies:** T1, T2 (needs `key_journey_resolver`)

**Notes:**
The dependency chain (§9) has 8 steps. Implement them in order.
Steps 5 and 6 are noted as "not stored here / handled in generator" —
implement the parts that are: opening_degree stored, answer_key_path
built when `subject_modulates` is True.

Genre YAML files and affects YAML must be created if absent. Schemas
are in subject_architecture.md §7 and §19. The two representative
affects (Freude, Klage) are the minimum needed for tests; write them all.

Write all tests from the spec. L021 warnings use Python `logging.warning`.

---

## T4 — Subject generator stubs
- [x] done

**Files to create:**
- `src/subject_generator.py`

**Specs:**
- `docs/Tier3_Specs/subject_generator.md` — full spec (all functions)

**Dependencies:** T1, T2, T3

**Notes:**
Every function body is `raise NotImplementedError`. Public API docstrings
present. All constants defined. All type hints present.

Functions to stub:
`generate`, `build_harmonic_skeleton`, `select_strong_beat_degrees`,
`apply_rhythmic_archetype`, `fill_weak_beats`,
`verify_stretto_and_inversion`, `kopfmotiv_from_template`,
`generate_codetta`, `generate_cs1`, `generate_cs2`,
`apply_relaxation`, `compute_zone_boundaries`, `detect_answer_type`.

Run the test suite after stubs are written. All tests should fail with
`NotImplementedError`, none with import errors or type errors.

---

## T5 — Layers 1–4
- [x] done

**Files to modify:**
- `src/subject_generator.py`

**Specs:**
- `docs/Tier3_Specs/subject_generator.md` — Layer 1, Layer 2, Layer 3, Layer 4
- `docs/Tier2_Design/subject_architecture.md` §20 (harmonic vocabulary), §14 (minor degrees)

**Dependencies:** T4

**Notes:**
Implement in layer order. Each layer must pass its own tests before
moving to the next.

Layer 1 (`build_harmonic_skeleton`): uses harmonic vocabulary table from
§20. First slot = tonic. Last slot = dominant/leading-tone prep.
Returns Roman numeral list.

Layer 2 (`select_strong_beat_degrees`): chord-tone membership check +
inversion-distance consonance check (§11 table) at every strong beat.
Tonic recurrence constraint (§10). Kopfmotiv span constraint (§15).
Kadenz closing degree constraint. Natural-minor constraint (§14).
Raises `ValueError` on exhaustion.

Layer 3 (`apply_rhythmic_archetype`): four archetypes (`running`,
`dotted`, `suspensive`, `mixed`). Fortspinnung internal boundary
requirement must be asserted before returning. Breath point insertion
when `requires_rest` is True.

Layer 4 (`fill_weak_beats`): passing and neighbour tones at weak beats.
Natural-minor constraint applies here too.

Also implement `compute_zone_boundaries` and `detect_answer_type` —
both are needed by tests at this stage.

---

## T6 — Layer 5, templates, relaxation
- [x] done

**Files to modify:**
- `src/subject_generator.py`

**Specs:**
- `docs/Tier3_Specs/subject_generator.md` — Layer 5, Kopfmotiv templates, Relaxation protocol
- `docs/Tier2_Design/subject_architecture.md` §15

**Dependencies:** T5

**Notes:**
`verify_stretto_and_inversion`: Check A (inversion consonance at all
strong beats, all distances); Check B (stretto check, subject vs subject
then subject vs tonal answer). Uses `stretto_analyser` / `stretto_constraints`
from T2. Returns bool.

`kopfmotiv_from_template`: random walk using `SAFE_STEP_INTERVALS +
SAFE_LEAP_INTERVALS`. Span ≤ `KOPFMOTIV_SPAN_FUGUE`. Direction change
required. Closing degree must be chord tone. Bounded retries.
Only called when `brief.stretto == "required"`.

`apply_relaxation`: three steps in order: coarsen harmonic_rhythm,
widen subject_length_bars, increase stretto_offset. Returns modified
`ResolvedBrief`. Raises `RuntimeError` if step >= `MAX_RELAXATION_STEPS`.

---

## T7a -- generate_cs1
- [x] done

**Files to modify:** `src/subject_generator.py`
**Brief:** `workflow/task.md` (current)
**Dependencies:** T6

**Notes:** Implement `generate_cs1` only. Strong-beat consonance at all
inversion distances simultaneously. CS rhythm interlocks with subject --
no matching attack profiles for two or more consecutive strong beats.
Tests: `test_generate_cs1_consonant_at_strong_beats`,
`test_generate_cs1_independent_of_cs2`.

---

## T7b -- generate_cs2
- [x] done

**Files to modify:** `src/subject_generator.py`
**Brief:** `workflow/task_t7b.md`
**Dependencies:** T7a

**Notes:** Implement `generate_cs2` only. Three distances: d1, d2, d2-d1.
All three checked simultaneously at every strong beat. The d2-d1 check
(the ninth) is the most restrictive. Test:
`test_generate_cs2_consonant_all_distances`.

---

## T7c -- generate_codetta
- [x] done

**Files to modify:** `src/subject_generator.py`
**Brief:** `workflow/task_t7c.md`
**Dependencies:** T6 (independent of T7b; can run in parallel)

**Notes:** Implement `generate_codetta` only. Steps of 1 diatonic degree
only. No leaps. Returns None when not needed. Length 1-2 bars.

---

## T7d -- top-level generate
- [x] done

**Files to modify:** `src/subject_generator.py`
**Brief:** `workflow/task_t7d.md`
**Dependencies:** T7a, T7b, T7c

**Notes:** Wire all five layers, CS generation, codetta, relaxation loop,
and answer generation into a single `generate` call. Deterministic,
non-mutating. Raises `RuntimeError` on exhausted relaxation. Full test
suite (T4-T7) must pass.

---

## T8 — Checker and scorer
- [x] done

**Files to create:**
- `src/subject_checker.py`
- `src/subject_scorer.py`

**Specs:**
- `docs/Tier3_Specs/subject_checker.md` — full spec
- `docs/Tier3_Specs/subject_scorer.md` — full spec

**Dependencies:** T7 (needs `GeneratedSubjectPair` from a working generator)

**Notes:**
`subject_checker.py`: `build_voice_events`, `find_common_offsets`,
`compute_interval_sequence`, `detect_parallel_faults`, `check_treatment`,
`check_pair`. Scope is statement and stretto treatments only. Transforms
(inversion etc.) are not checked here — that is the development
generator's responsibility (documented in the spec).

`subject_scorer.py`: six component scorers plus `score`. Genre type
derived from `brief.stretto`. Weight tables `FUGUE_WEIGHTS` and
`INVENTION_WEIGHTS` as constants.

Both files: write all tests from their respective specs.

---

## Status summary

| Task | Content | Done |
|------|---------|------|
| T1 | `domain.py`, `key_journey_resolver.py` | [x] |
| T2 | Copy motifs, rewrite `answer_generator.py` | [x] |
| T3 | `brief_resolver.py` + YAML data files | [x] |
| T4 | `subject_generator.py` stubs | [x] |
| T5 | Layers 1–4 | [x] |
| T6 | Layer 5, templates, relaxation | [x] |
| T7a | `generate_cs1` | [x] |
| T7b | `generate_cs2` | [x] |
| T7c | `generate_codetta` | [x] |
| T7d | top-level `generate` | [x] |
| T8 | `subject_checker.py`, `subject_scorer.py` | [x] |
