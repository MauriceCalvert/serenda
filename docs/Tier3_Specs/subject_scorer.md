# Spec: subject_scorer.py

**Responsibility:** Assess a `GeneratedSubjectPair` using the per-genre
priority table from subject_architecture.md §18. Returns a `SubjectScore`.
Does not generate; does not modify the subject.

**File:** `subject_scorer.py`

---

## Constants

```python
FUGUE_WEIGHTS: tuple[float, ...] = (0.30, 0.25, 0.20, 0.12, 0.08, 0.05)
# Priority order: stretto_viability, inversion_consonance, tonal_answer_compat,
# cell_independence, melodic_quality, cell_sequenceability

INVENTION_WEIGHTS: tuple[float, ...] = (0.30, 0.25, 0.18, 0.12, 0.10, 0.05)
# Priority order: cell_sequenceability, inversion_consonance, harmonic_clarity,
# cell_independence, melodic_quality, stretto_viability
# (harmonic_clarity maps to tonal_answer_compat field in SubjectScore)

MIN_CELL_B_LENGTH: Fraction = Fraction(1, 4)  # minimum secondary cell length (one beat)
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

### `score_stretto_viability`

```python
def score_stretto_viability(
    pair:  GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> float:
```

Returns 1.0 if the Kopfmotiv passes all stretto checks (subject vs
subject and subject vs tonal answer, at `brief.stretto_offset`).
Returns 0.0 if either check fails. Intermediate values are not used:
stretto either works or it does not.

Uses the same `detect_parallel_faults` logic as `subject_checker`. The
degree sequences for the stretto overlap window come from
`pair.zones.kopfmotiv_end`. Reference registers are
`CHECKER_LEAD_REGISTER` and `CHECKER_CS_REGISTER` from `subject_checker`.

When `brief.stretto` is `"none"`, returns 1.0 (not required; not penalised).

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

If cell B is shorter than `MIN_CELL_B_LENGTH` (in duration), returns 0.0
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

### `test_score_stretto_viability_perfect`
Construct a `GeneratedSubjectPair` whose Kopfmotiv is known to pass
stretto (all consecutive intervals are unisons or thirds at stretto
overlap). Assert `result.stretto_viability == 1.0`.

### `test_score_stretto_viability_zero`
Construct a pair whose Kopfmotiv produces parallel octaves at the
stretto offset. Assert `result.stretto_viability == 0.0`.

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
