# Spec: subject_library.py

> **SUPERSEDED (Stage F, 2026-09-03).** `subject_library*.py` was removed in the Stage F
> dead-code sweep (the DCP sweep replaced the hand-authored `SubjectPair` library). The committed
> subject library is now `data/counterpoint/subjects/` (see its `_readme.md`), governed by
> `docs/Tier3_Design/counterpoint_solver_legal_set.md`. Kept for history; scheduled for deletion
> after Stage G.

**Responsibility:** Load, store, and validate SubjectPair objects. Enforce
the invertibility skeleton invariant. Provide access by name.

**File:** `subject_library.py`
**Data:** `data/subject_src/corpus/*.yaml` (for future subject generation;
          subject pairs themselves are stored as YAML in `data/subjects/`)

---

## Class: SubjectLibrary

### `SubjectLibrary.load(path: Path) -> SubjectLibrary`

Reads all `*.yaml` files from `path` (a directory of subject pair files,
one per subject). Returns a populated library. Raises `FileNotFoundError`
if `path` does not exist. Raises `ValueError` for any file that fails
validation.

### `SubjectLibrary.all_names() -> list[str]`

Returns the names of all loaded subjects, sorted alphabetically.

### `SubjectLibrary.get(name: str) -> SubjectPair`

Returns the named SubjectPair. Raises `KeyError` if not found.

---

## Functions

### `validate_pair(pair: SubjectPair) -> None`

Checks the following, raising `ValueError` with a descriptive message on
the first failure:

1. `inversion_interval` is in {7, 9, 11}.
2. `answer_type` is "tonal" or "real".
3. `len(subject_degrees) == len(subject_durations)`.
4. `len(cs_degrees) == len(cs_durations)`.
5. All `subject_degrees` and `cs_degrees` are in [1, 7].
6. Subject durations sum to a whole number of bars (a multiple of
   `bar_length`).
7. CS durations sum to the same total as subject durations.
8. Every `skeleton` entry has a vertical interval in
   `consonance_set(inversion_interval)`.
9. Every `skeleton` entry also satisfies the inverted consonance:
   `(inversion_interval - vertical_interval) % 7` is in
   `consonance_set(inversion_interval)`.
10. `harmonic_annotation` has exactly one entry per bar of the subject.
11. `tonal_answer_mutations` entries all have note indices within bounds
    of `subject_degrees`.
12. Every `stretto_offsets` quality is in [0.0, 1.0].
13. Every `stretto_offsets` beat offset is > 0 and < total subject duration.
14. cs2 fields are either all None or all non-None; raises `ValueError`
    if only some are None.
15. If cs2 fields are present: `cs2_inversion_interval` is in {7, 9, 11};
    `len(cs2_degrees) == len(cs2_durations)`; all `cs2_degrees` in [1, 7];
    cs2 durations sum equals subject durations sum; every `cs2_skeleton`
    entry passes the same consonance check as the main skeleton, using
    `cs2_inversion_interval`.

### `consonance_set(inversion_interval: int) -> frozenset[int]`

Returns the set of valid vertical intervals (mod 7, diatonic steps) for
the given inversion distance. An interval is safe if it is consonant in
BOTH the original position and the inverted position (Taneyev's Jv
system, pair_design.md §6). This implements PR-020 (no fifths at Jv = -7)
and PR-022 (variable intervals treated as dissonant).

| inversion_interval | Jv   | valid verticals mod 7 | named intervals |
|---|---|---|---|
| 7 (octave)  | -7  | {0, 2, 5}    | unisons, thirds, sixths |
| 9 (tenth)   | -9  | {0, 2, 4, 5} | unisons, thirds, fifths, sixths |
| 11 (twelfth)| -11 | {0, 2, 4}    | unisons, thirds, fifths |

At Jv = -7: the fifth (4 mod 7) is EXCLUDED because it inverts to a
fourth (-3 mod 7), which is dissonant above the bass in two-part writing
(PR-020). The sixth (5 mod 7) inverts to a third, which is consonant.

At Jv = -11: the sixth (5 mod 7) is EXCLUDED because it inverts to a
seventh, which is dissonant. The fifth (4 mod 7) is included because it
inverts to a consonant interval at this distance.

For compound Jv (multiple distances required simultaneously), use
`combined_safe_intervals` in sg_harmony.py, which computes the
intersection of all consonance sets (PR-023).

Raises `ValueError` if `inversion_interval` not in {7, 9, 11}.

### `inversion_check(vertical: int, inversion_distance: int) -> bool`

Returns True if both `vertical % 7` and
`(inversion_distance - vertical) % 7` are in
`consonance_set(inversion_distance)`.

---

## Tests

### `test_validate_pair_good`
Assert `validate_pair` does not raise for a correctly constructed
SubjectPair fixture.

### `test_validate_pair_bad_inversion_interval`
Assert `validate_pair` raises `ValueError` when `inversion_interval == 8`.

### `test_validate_pair_mismatched_lengths`
Assert `validate_pair` raises `ValueError` when
`len(subject_degrees) != len(subject_durations)`.

### `test_validate_pair_degree_out_of_range`
Assert `validate_pair` raises `ValueError` when a degree is 0 or 8.

### `test_validate_pair_skeleton_fourth`
Assert `validate_pair` raises `ValueError` when a skeleton entry has
vertical interval 3 (a fourth) for inversion at the octave.

### `test_validate_pair_inversion_breaks_consonance`
Assert `validate_pair` raises `ValueError` for a skeleton entry whose
inversion-flipped interval is not in the consonance set, even though
the direct interval is.

### `test_consonance_set_octave`
Assert `consonance_set(7)` == `frozenset({0, 2, 4, 5})`.

### `test_consonance_set_twelfth`
Assert `consonance_set(11)` == `frozenset({0, 2, 4})`.

### `test_consonance_set_bad_interval`
Assert `consonance_set(8)` raises `ValueError`.

### `test_inversion_check_valid_third`
Assert `inversion_check(2, 7)` is True.
(vertical 2 = third; flipped = 7-2 = 5 = sixth; both in {0,2,4,5}.)

### `test_inversion_check_invalid_fourth`
Assert `inversion_check(3, 7)` is False.
(vertical 3 = fourth; 3 not in {0,2,4,5}.)

### `test_library_load_and_get`
Load a library from a directory containing one valid fixture file.
Assert `all_names()` returns that subject's name and `get()` returns
the SubjectPair.

### `test_library_get_unknown`
Assert `SubjectLibrary.get("nonexistent")` raises `KeyError`.

### `test_validate_pair_stretto_quality_out_of_range`
Assert `validate_pair` raises `ValueError` when a stretto quality > 1.0.

### `test_validate_pair_stretto_offset_zero`
Assert `validate_pair` raises `ValueError` when a stretto offset == 0.

### `test_validate_pair_cs2_partial_none`
Assert `validate_pair` raises `ValueError` when `cs2_degrees` is not None
but `cs2_durations` is None.

### `test_validate_pair_cs2_all_none`
Assert `validate_pair` does not raise when all four cs2 fields are None.

### `test_validate_pair_cs2_full`
Assert `validate_pair` does not raise for a correctly constructed pair
with all cs2 fields populated and valid.
