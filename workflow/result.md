## T3 Result: Kopfmotiv Search + Objective Scoring

### Code Changes

1. **`src/subject_generator/sg_objective.py`** (new) — 6 public functions:
   `compute_fragmentation_score`, `count_clean_inversion_keys`,
   `count_clean_stretto_offsets`, `count_transposable_levels`,
   `rank_candidates`, `score_kopfmotiv`. Plus `KopfmotivCandidate` dataclass
   and `CANONICAL_KEYS` constant.

2. **`src/subject_generator/sg_kopfmotiv.py`** (new) — `search_kopfmotiv`
   with exhaustive enumeration for N<=5, random sampling fallback for N>5.
   10 hard filters: opening degree, span, direction change, closing degree,
   strong-beat chord membership, inversion consonance, stretto compatibility,
   interval vocabulary, contour.

3. **`tests/sg_objective_test.py`** (new) — 7 check functions covering all
   scoring and ranking functions.

4. **`tests/sg_kopfmotiv_test.py`** (new) — 11 check functions covering
   exhaustive search, all filters, ranking, and degree range.

### Chaz Diagnosis

- All parallel-fault checks route through `subject_checker.build_voice_events`
  + `detect_parallel_faults` (MIDI-based, authoritative).
- Tonal answer generation uses `answer_generator.generate_answer` — no
  reimplementation of tonal mutation.
- `rank_candidates` sorts by per-genre priority tuple: fugue=(stretto, inv,
  trans, frag, score), invention=(trans, inv, frag, stretto, score).
- `score_kopfmotiv` normalises each component to [0,1] before weighting.
- Contour filter defaults to "mixed" (no constraint) since ResolvedBrief
  does not yet expose a contour field.
- No ortools dependency.
