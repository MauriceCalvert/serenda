# Spec: subject_scorer.py

> **SUPERSEDED (Stage F, 2026-09-03).** `subject_scorer.py` is retired; scoring/ranking now
> lives in the DCP sweep (`subject_generator.subject_dcp_*`) and the counterpoint solver's
> objective. The live authority is `docs/Tier3_Design/counterpoint_solver_legal_set.md`. Kept
> for history; scheduled for deletion after Stage G.

**Responsibility:** Assess a `GeneratedSubjectPair` using the per-genre
priority table from subject_architecture.md §18 and the pair quality
metrics from pair_design.md §4 and pair_rules.md. Returns a `SubjectScore`.
Does not generate; does not modify the subject.

**File:** `subject_scorer.py`

---

## Constants

> `FUGUE_WEIGHTS` / `INVENTION_WEIGHTS` are module constants in
> `subject_scorer.py`. This scorer is DIAGNOSTIC-ONLY — it ranks subjects for
> the `subject_stats` report; NO composition path reads it (the pipeline's pair
> ranking is `objective_pair_quality.score_pair_quality`). The vectors were
> moved out of `sg_tunables.yaml` by the knob diet 2026-07-21 because a
> calibration file that promises "editing here CHANGES generator output" must
> not carry a knob that never touches generation.
>
> Finding 0171 removed the vacuous `stretto_viability` term (it was always
> 1.0 -- head `[0, L)` and its delayed copy `[L, 2L)` never overlap at offset
> `L` -- so it entered `overall` as a per-genre constant and could not change
> the ranking). Both vectors are now FIVE-wide. The `SubjectScore` pair-design
> fields (`cs_rhythmic_complementarity` .. `cs_stretto_compatibility`) carry
> defaults and are NOT summed into `overall`.

```python
FUGUE_WEIGHTS: tuple[float, ...] = (
    0.25,  # inversion_consonance
    0.20,  # tonal_answer_compat
    0.12,  # cell_independence
    0.08,  # melodic_quality (subject)
    0.05,  # cell_sequenceability (kopfmotiv only)
)
# Priority order: invertibility first (fugue), then answer/pair quality

INVENTION_WEIGHTS: tuple[float, ...] = (
    0.30,  # cell_sequenceability (kopfmotiv only)
    0.25,  # inversion_consonance
    0.18,  # tonal_answer_compat / harmonic_clarity
    0.12,  # cell_independence
    0.10,  # melodic_quality (subject)
)
# Priority order: sequenceability first (invention), then invertibility

# Declared once for the whole package in subject_generator/subject_cell_b.py (#0198);
# the checker's cell-B gate reads the same name.
MIN_CELL_B_DURATION: Fraction = Fraction(1, 4)  # minimum secondary cell duration (one beat)
MIN_INDEPENDENCE_THRESHOLD: float = 0.50      # fraction of positions that must differ
```

---

## Function: `score`

```python
def score(
    pair:       GeneratedSubjectPair,
    brief:      ResolvedBrief,
) -> SubjectScore:
```

Computes all component scores, then combines them using the per-genre
weight table. Returns a `SubjectScore`.

`genre_type` is derived from `brief.stretto`:
- `"required"` or `"expected"` → `"fugue"`, use `FUGUE_WEIGHTS`.
- `"optional"` or `"none"` → `"invention"`, use `INVENTION_WEIGHTS`.

`overall` is computed as `sum(weight * component for weight, component in zip(weights, components))`
where `components` are in the weight-table order for the genre type.

---

## Component scorers

> `score_stretto_viability` was removed (finding 0171): it always returned 1.0
> and could not change the ranking. The shared "build two voices -> common
> offsets -> parallel detect" probe now lives once in
> `subject_checker_voices.pair_has_parallel_fault`.

### `score_inversion_consonance`

```python
def score_inversion_consonance(
    pair:  GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> float:
```

Counts strong-beat positions in `pair.subject_degrees` that are
consonant at all distances in `brief.inversion_distances` simultaneously
(§11 table). Returns `consonant_count / total_strong_beats`.

Strong beats are derived from `brief.metre` (definitions.md §4.3).

### `score_tonal_answer_compat`

For fugue: checks that the tonal answer's Kopfmotiv passes stretto
against the subject Kopfmotiv. Returns 1.0 if no parallel faults;
0.0 otherwise.

For invention: measures harmonic clarity — the fraction of strong beats
where the degree is an unambiguous chord tone of the implied harmony
(§20). Returns `chord_tone_count / total_strong_beats`.

```python
def score_tonal_answer_compat(
    pair:       GeneratedSubjectPair,
    brief:      ResolvedBrief,
    genre_type: str,
) -> float:
```

### `score_cell_independence`

```python
def score_cell_independence(
    pair: GeneratedSubjectPair,
) -> float:
```

Extracts cell A (Kopfmotiv) and cell B (secondary cell) using the
extraction algorithm from subject_architecture.md §18:

**Cell A:** `pair.subject_degrees[0 : pair.zones.kopfmotiv_end]`.

**Cell B:**
1. Locate `pair.zones.fortspinnung_end` (= `pair.zones.kadenz_end` start
   — i.e., the note index where the Kadenz begins, from
   `pair.zones.fortspinnung_end`).
2. Working backwards from that index, find the last note whose onset
   falls on a metrically strong beat and is not tied from the preceding
   note.
3. Cell B = `pair.subject_degrees[boundary : pair.zones.kadenz_end]`.

If cell B is shorter than `MIN_CELL_B_DURATION` (in duration), returns 0.0
(no secondary cell defined).

**Fortspinnung boundary guarantee.** The generation constraint in
`subject_generator.apply_rhythmic_archetype` ensures at least one internal
metrical boundary exists in the Fortspinnung other than the cell B boundary.
The extractor can therefore rely on finding a valid cell B boundary without
exhausting the Fortspinnung. A subject that fails this constraint is rejected
at generation time and never reaches the scorer.

Independence is measured as:
- Count positions 0..min(len(A), len(B))-1 where the diatonic interval
  from `A[i]` to `A[i+1]` differs from `B[i]` to `B[i+1]`.
- Divide by `min(len(A)-1, len(B)-1)`. Call this `interval_independence`.
- Check rhythm: if `pair.subject_durations` shows the two cells have
  different rhythmic profiles (e.g. one running, one suspensive),
  add 0.2 bonus (capped at 1.0). Two cells are rhythmically distinct if
  their most common duration value differs.
- Return `min(interval_independence + rhythm_bonus, 1.0)`.

### `score_melodic_quality`

```python
def score_melodic_quality(
    pair:  GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> float:
```

Heuristic check on the degree sequence as a melody. Returns a value in
[0, 1]. Penalises (each penalty reduces score by 0.1, floor 0.0):
- Any augmented or diminished melodic interval not resolved by step
  (law R015).
- Consecutive same-direction leaps of a fourth or larger (R014 row 7).
- More than four consecutive steps in the same direction without a
  change (monotony test).
- Subject spans fewer than 4 semitones across its full range (too narrow).

Does not penalise dissonances that are passing tones resolving correctly.

### `score_cell_sequenceability`

```python
def score_cell_sequenceability(
    pair:  GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> float:
```

Assesses whether cell A (Kopfmotiv) can be transposed by a third or
fifth to produce correct voice-leading against itself.

Tests transposition by a diatonic third (2 steps) and by a diatonic
fifth (4 steps). For each transposition interval `t`:
1. Build two event lists: cell A at offset 0, cell A transposed by `t`
   at offset 0 (simultaneous, not offset in time).
2. Find common offsets and compute interval sequence as in `subject_checker`.
3. Detect parallel perfect intervals.

Returns:
- 1.0 if both transpositions are fault-free.
- 0.5 if one of the two is fault-free.
- 0.0 if both have faults.

This score is multiplied by `brief.sequenceability_weight` when
computing the invention-genre `overall` score (the weight table already
encodes this; no double-weighting).

### `score_cs_rhythmic_complementarity`

```python
def score_cs_rhythmic_complementarity(
    pair: GeneratedSubjectPair,
) -> float:
```

Returns the rhythmic complementarity between subject and CS using
`sg_rhythm_enum.score_rhythmic_complementarity` (a raw fraction in [0, 1]; it
applies no threshold). The former `COMPLEMENTARITY_MIN` (0.3) tunable this text
described was dead — no consumer — and was removed by the knob diet 2026-07-21;
`score_rhythmic_complementarity` never gated on it.

### `score_cs_melodic_quality`

```python
def score_cs_melodic_quality(
    pair:  GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> float:
```

Same heuristic as `score_melodic_quality` but applied to
`pair.cs_degrees` and `pair.cs_durations`. The CS is assessed as an
independent melody (pair_design.md §4.1). Penalises the same faults:
augmented/diminished intervals not resolved by step, consecutive
same-direction leaps, monotony, narrow range.

Additionally penalises (0.1 each):
- More than two consecutive repeated pitches (PR-004).
- No single melodic climax — the highest pitch appears more than once
  (PR-007).

### `score_pair_sequenceability`

```python
def score_pair_sequenceability(
    pair:  GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> float:
```

Tests the full subject+CS pair (not just the kopfmotiv) at diatonic
transposition levels 1 through 5 (pair_design.md §11.2, PR-047). At
each level, transpose both voices and check for parallel fifths/octaves
between them. Returns:
- 1.0 if clean at >= `SEQUENCEABLE_LEVELS_PREFERRED` (4) levels.
- 0.75 if clean at `SEQUENCEABLE_LEVELS_MIN` (3) levels.
- 0.5 if clean at 2 levels.
- 0.0 if clean at < 2 levels.

### `score_fragment_yield`

```python
def score_fragment_yield(
    pair: GeneratedSubjectPair,
) -> float:
```

Counts validated two-voice fragments from the pair's cell catalogue
(subject_architecture.md §18.6, PR-055). Uses
`sg_cells.count_fragment_yield`. Returns:
- 1.0 if yield >= 20 fragments.
- Linearly interpolated for 10 <= yield < 20.
- 0.0 if yield < `FRAGMENT_YIELD_MIN` (10).

### `score_cs_stretto_compatibility`

```python
def score_cs_stretto_compatibility(
    pair:  GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> float:
```

Checks the CS against the incoming subject at each viable stretto offset
(PR-043). For each offset in `pair.stretto_offsets`, detect parallel
faults between the CS and the incoming subject at that offset. Returns
`clean_offsets / total_offsets`. When no stretto offsets exist (stretto
not viable), returns 1.0 (not required; not penalised).

---

## Tests

### `test_score_returns_type`
`score(pair, brief)` returns a `SubjectScore`.

### `test_score_overall_in_range`
`result.overall` is in [0.0, 1.0].

### `test_score_components_in_range`
Each component field of `SubjectScore` is in [0.0, 1.0].

### `test_score_genre_type_fugue`
For `brief.stretto == "required"`, assert `result.genre_type == "fugue"`.

### `test_score_genre_type_invention`
For `brief.stretto == "optional"`, assert `result.genre_type == "invention"`.

### `test_weight_vectors_are_five_wide`
After finding 0171 removed the vacuous stretto term, assert
`len(FUGUE_WEIGHTS) == 5` and `len(INVENTION_WEIGHTS) == 5` (fails if a
sixth weight is re-added).

### `test_removed_stretto_term_preserves_argmax`
Score several fugue candidates; assert re-adding the removed per-genre
constant to every `overall` leaves the argmax unchanged, with a varying-term
negative control that CAN flip it (ranking-invariance, falsifiable).

### `test_score_inversion_consonance_all_safe`
Construct a pair with all strong-beat degrees in the combined safe set
for the given `inversion_distances`. Assert `result.inversion_consonance == 1.0`.

### `test_score_inversion_consonance_partial`
Construct a pair with half the strong-beat degrees on a fourth (not in
safe set for octave inversion). Assert `result.inversion_consonance == 0.5`.

### `test_score_cell_independence_identical_cells`
Construct a pair where Kopfmotiv and secondary cell have identical
degree sequences and identical rhythms. Assert
`result.cell_independence <= MIN_INDEPENDENCE_THRESHOLD`.

### `test_score_cell_independence_distinct_cells`
Construct a pair with clearly distinct cells (e.g. running quavers
vs suspensive crotchets, no shared intervals). Assert
`result.cell_independence >= 0.7`.

### `test_score_cell_b_too_short`
Construct a pair with an extremely short secondary cell (< one beat).
Assert `result.cell_independence == 0.0`.

### `test_score_melodic_quality_penalises_augmented`
Construct a degree sequence with an augmented second not resolved by
step. Assert `result.melodic_quality < 1.0`.

### `test_score_melodic_quality_clean`
Construct a clean scalar degree sequence (no augmented intervals,
no consecutive leaps). Assert `result.melodic_quality == 1.0`.

### `test_score_sequenceability_both_clean`
Construct a cell that sequences cleanly at both thirds and fifths.
Assert `result.cell_sequenceability == 1.0`.

### `test_score_sequenceability_one_clean`
Construct a cell that sequences cleanly at a fifth but not a third.
Assert `result.cell_sequenceability == 0.5`.

### `test_score_overall_weighted`
Assert `result.overall` equals the manually computed weighted sum
of the component scores using the appropriate weight table.

### `test_score_overall_weighted_11_components`
Assert that the weight table has 11 entries (6 original + 5 pair-design)
and that they sum to 1.0 for both FUGUE_WEIGHTS and INVENTION_WEIGHTS.

### `test_score_cs_complementarity_high`
Construct a pair where subject has [1/4]*4 and CS has [1/8]*8 (many
CS onsets between subject onsets). Assert
`result.cs_rhythmic_complementarity >= 0.8`.

### `test_score_cs_complementarity_lockstep`
Construct a pair where subject and CS have identical rhythm [1/4]*4.
All CS onsets coincide with subject onsets. Assert
`result.cs_rhythmic_complementarity == 0.0`.

### `test_score_cs_complementarity_below_threshold`
(Obsolete: there is no `COMPLEMENTARITY_MIN` threshold — the 0.3 tunable was
dead and removed by the knob diet 2026-07-21. `score_rhythmic_complementarity`
returns the raw fraction; it only returns 0.0 when every CS onset coincides with
a fixed-voice onset, as in the test above.)

### `test_score_cs_melodic_quality_clean`
Construct a CS with clean scalar motion, no augmented intervals, no
consecutive same-direction leaps, single climax. Assert
`result.cs_melodic_quality >= 0.9`.

### `test_score_cs_melodic_quality_repeated_notes`
Construct a CS with three consecutive repeated pitches (PR-004 violation).
Assert `result.cs_melodic_quality < 1.0`.

### `test_score_cs_melodic_quality_no_climax`
Construct a CS where the highest pitch appears three times (PR-007
violation). Assert `result.cs_melodic_quality < 1.0`.

### `test_score_pair_sequenceability_clean_at_4`
Construct a pair that transposes cleanly (no parallel fifths/octaves)
at 4 diatonic levels. Assert
`result.pair_sequenceability == 1.0`.

### `test_score_pair_sequenceability_clean_at_2`
Construct a pair clean at only 2 transposition levels. Assert
`result.pair_sequenceability == 0.5`.

### `test_score_pair_sequenceability_none`
Construct a pair that produces parallel fifths at every transposition
level. Assert `result.pair_sequenceability == 0.0`.

### `test_score_fragment_yield_abundant`
Construct a pair with >= 20 validated two-voice fragments in the cell
catalogue. Assert `result.fragment_yield == 1.0`.

### `test_score_fragment_yield_minimum`
Construct a pair with exactly 10 fragments (FRAGMENT_YIELD_MIN). Assert
`result.fragment_yield > 0.0`.

### `test_score_fragment_yield_below_minimum`
Construct a pair with < 10 fragments. Assert
`result.fragment_yield == 0.0`.

### `test_score_cs_stretto_compat_all_clean`
Construct a pair where the CS produces no parallel faults against the
incoming subject at any stretto offset. Assert
`result.cs_stretto_compatibility == 1.0`.

### `test_score_cs_stretto_compat_half_clean`
Construct a pair where the CS is clean at 1 of 2 stretto offsets.
Assert `result.cs_stretto_compatibility == 0.5`.

### `test_score_cs_stretto_compat_no_stretto`
Construct a pair with empty stretto_offsets (stretto not viable). Assert
`result.cs_stretto_compatibility == 1.0` (not required; not penalised).
