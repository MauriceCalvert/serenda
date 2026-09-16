# Spec: answer_generator.py

> **SUPERSEDED (Stage F, 2026-09-03).** `src/subject_generator/answer_generator.py` was removed as
> a duplicate; the live tonal/real/octave answer transform is `src/counterpoint/answer.py`
> (`counterpoint.answer`, wrapped by `subject_dcp_answer.py`), tested by
> `tests/counterpoint/answer_derive_test.py` and `tests/subject_dcp_answer_test.py`. Kept for
> history. **The tonic/dominant REGION rule below is refuted** (2026-09-16): a tonal answer mutates only the
> head's structural degree 5 (`counterpoint.answer.tonal_notes`), measured over Bach's expositions.

**Responsibility:** Generate the tonal or real answer for a subject.
Replaces and supersedes `motifs/answer_generator.py`, which is not
carried forward into `src/`.

Three additions over the `motifs/` version (subject_architecture.md §23):
1. Real-answer path.
2. `opening_degree` awareness.
3. `subject_modulates` support.

**File:** `answer_generator.py`

---

## Constants

```python
TONAL_TRANSPOSITION_TONIC_REGION:    int = 4  # diatonic steps up (fifth)
TONAL_TRANSPOSITION_DOMINANT_REGION: int = 3  # diatonic steps up (fourth)
```

The tonic region is degrees {1, 2, 3, 4}; the dominant region is
{5, 6, 7}. These are the standard Bach-style tonal answer regions.

---

## Function: `generate_answer`

```python
def generate_answer(
    subject_degrees:    list[int],
    subject_durations:  list[Fraction],
    answer_type:        str,
    opening_degree:     int,
    subject_modulates:  bool,
    answer_key_path:    list[str] | None,
    home_key:           str,
) -> tuple[list[int], list[Fraction]]:
```

Returns `(answer_degrees, answer_durations)`.

**Real answer path** (`answer_type == "real"`):

Transpose every degree by +4 diatonic steps (a fifth). No mutation.
Durations are identical to `subject_durations`.

Rationale: a real answer is appropriate when the subject never crosses
the tonic-dominant boundary (§10). It is a strict transposition.

**Tonal answer path** (`answer_type == "tonal"`):

Apply the standard tonal mutation:
- Opening degree 1 → answer opens on degree 5: apply
  `TONAL_TRANSPOSITION_TONIC_REGION` to notes in the tonic region and
  `TONAL_TRANSPOSITION_DOMINANT_REGION` to notes in the dominant region.
- Opening degree 5 → answer opens on degree 1: regions are reversed.
  Apply `TONAL_TRANSPOSITION_DOMINANT_REGION` to the initial dominant
  region and `TONAL_TRANSPOSITION_TONIC_REGION` to the subsequent tonic
  region. The mutation point is still the first crossing of the
  tonic-dominant boundary.

The mutation point is located by `_find_mutation_point`. Degrees before
the mutation point use the opening-region transposition; degrees from
the mutation point onward use the other transposition.

Durations are identical to `subject_durations`.

**subject_modulates support:**

When `subject_modulates` is True, the answer modulates V→I using
`answer_key_path`. The Kadenz closing degree constraint changes: the
answer ends on degree 1 of the home key (= degree 5 of the dominant).
This is a constraint on the subject generator's Kadenz, not a
post-processing step here. `answer_generator` produces the degree
sequence; the Kadenz closing degree is checked by `subject_generator`
before calling this function.

When `subject_modulates` is True and `answer_key_path` is not None,
assert that `answer_key_path` is not empty.

Preconditions (assert):
- `len(subject_degrees) == len(subject_durations)`
- All `subject_degrees` in [1, 7].
- `answer_type` in `{"tonal", "real"}`.
- `opening_degree` in {1, 5}.
- If `subject_modulates` is True: `answer_key_path` is not None and
  not empty.
- If `subject_modulates` is False: `answer_key_path` is None.

All returned degrees are in [1, 7]. If any transposed degree falls
outside [1, 7] after wrapping (modulo 7), raise `ValueError` naming
the offending note index and degree.

---

## Function: `_find_mutation_point`

```python
def _find_mutation_point(
    degrees:        list[int],
    opening_degree: int,
) -> int:
```

Returns the index of the first note that crosses the tonic-dominant
boundary in the direction dictated by `opening_degree`.

- `opening_degree == 1`: boundary at degree 4→5. The mutation point
  is the index `i` where `degrees[i]` is the first note in the
  dominant region (degree >= 5) after an initial tonic-region segment.
- `opening_degree == 5`: boundary at degree 5→4. The mutation point
  is the index `i` where `degrees[i]` is the first note in the
  tonic region (degree <= 4) after an initial dominant-region segment.

If no boundary is crossed, returns `len(degrees)` (the transposition
is uniform throughout; for tonal answers with no crossing this means
the tonal answer degenerates to a real answer, which is a subject
design error caught by `detect_answer_type` in `subject_generator`).

---

## Function: `_region`

```python
def _region(degree: int, opening_degree: int) -> str:
```

Returns `"opening"` or `"other"` based on which harmonic region the
degree belongs to, relative to `opening_degree`.

- `opening_degree == 1`: degrees {1,2,3,4} → `"opening"`;
  degrees {5,6,7} → `"other"`.
- `opening_degree == 5`: degrees {5,6,7} → `"opening"`;
  degrees {1,2,3,4} → `"other"`.

---

## Function: `_transposition_for`

```python
def _transposition_for(degree: int, opening_degree: int) -> int:
```

Returns the diatonic transposition for `degree` given `opening_degree`:
- In the opening region: `TONAL_TRANSPOSITION_TONIC_REGION` (4 steps)
  when `opening_degree == 1`; `TONAL_TRANSPOSITION_DOMINANT_REGION`
  (3 steps) when `opening_degree == 5`.
- In the other region: the opposite value.

---

## Tests

### `test_real_answer_all_up_fifth`
`subject_degrees = [1, 2, 3, 2, 1]`, `answer_type = "real"`,
`opening_degree = 1`. Assert all answer degrees == subject degree + 4
(mod 7, 1-based).

### `test_real_answer_durations_unchanged`
Assert `answer_durations == subject_durations` for a real answer.

### `test_tonal_answer_opening_degree_1`
`subject_degrees = [1, 2, 3, 4, 5, 4, 3]`, `answer_type = "tonal"`,
`opening_degree = 1`. Tonic-region prefix (degrees 1,2,3,4) transposes
+4; dominant region (degree 5 onward) transposes +3. Assert:
- answer[0] == 5 (1+4)
- answer[1] == 6 (2+4)
- answer[2] == 7 (3+4)
- answer[3] == 1 (4+4 = 8 → wraps to 1 in 1-based: (4+4-1)%7+1 = 0%7+1 — check arithmetic)
- answer[4] == 1 (5+3 = 8 → wraps)

Wait — the actual test should verify against the domain model. Let me specify it correctly:

`subject_degrees = [5, 4, 3, 2, 3, 1, 7]`, `answer_type = "tonal"`,
`opening_degree = 1`. The first degree (5) is in the dominant region
after the boundary: actually, since opening_degree=1, the subject
*opens* in the tonic region. But here the first degree is 5 which is
dominant region — this would mean there's no initial tonic segment and
no mutation (degenerate case). Use a cleaner example:

`subject_degrees = [1, 2, 3, 5, 4, 3]`, `opening_degree = 1`.
Mutation point = 3 (degree 5 is first dominant-region note).
Degrees 0–2 get +4; degrees 3–5 get +3.
Expected: [5, 6, 7, 1, 7, 6].

Assert `answer_degrees == [5, 6, 7, 1, 7, 6]`.

### `test_tonal_answer_opening_degree_5`
`subject_degrees = [5, 6, 7, 4, 3]`, `opening_degree = 5`.
Mutation point = 3 (degree 4 is first tonic-region note after
dominant-region opening). Degrees 0–2 get +3; degrees 3–4 get +4.
Expected: [1, 2, 3, 1, 7].

Assert `answer_degrees == [1, 2, 3, 1, 7]`.

### `test_tonal_answer_durations_unchanged`
Assert `answer_durations == subject_durations` for a tonal answer.

### `test_answer_degrees_in_range`
Assert all answer degrees are in [1, 7] for a typical tonal answer.

### `test_find_mutation_point_opening_1`
`degrees = [1, 2, 5, 4]`, `opening_degree = 1`. Mutation at index 2.

### `test_find_mutation_point_opening_5`
`degrees = [5, 6, 3, 2]`, `opening_degree = 5`. Mutation at index 2.

### `test_find_mutation_point_no_crossing`
`degrees = [1, 2, 3, 2]`, `opening_degree = 1`. Returns `len(degrees) == 4`.

### `test_precondition_mismatched_lengths`
Assert `ValueError` when `len(subject_degrees) != len(subject_durations)`.

### `test_precondition_bad_answer_type`
Assert `ValueError` when `answer_type == "partial"`.

### `test_precondition_bad_opening_degree`
Assert `ValueError` when `opening_degree == 3`.

### `test_subject_modulates_requires_answer_key_path`
`subject_modulates = True`, `answer_key_path = None`. Assert assertion error.

### `test_no_modulation_forbids_answer_key_path`
`subject_modulates = False`, `answer_key_path = ["C", "G"]`. Assert assertion error.
