# Spec: cross_key_checker.py (ARCHIVED 2026-09-15, operator ruling)

> **NOT BUILT (verified 2026-09-15).** No `cross_key_checker.py` has ever been committed. The
> `subject_checker` facade it composes was removed in Stage F (`subject_checker.md`); the four
> helpers it calls and the two reference registers survive in
> `src/subject_generator/subject_checker_voices.py`. `ResolvedBrief` (`src/common/domain_brief.py`)
> carries `subject_modulates` and `answer_key_path` but no `stretto_offset`, so the wrapper below
> names a field that does not exist. Kept as the unbuilt design.

**Responsibility:** Detect parallel perfect intervals between the subject
voice in one key and the answer voice in a different key, at the
modulation point in the exposition. Generalises `subject_checker`'s
vertical-interval check to handle two voices transposed to different
keys simultaneously.

This check applies only when the subject and answer overlap — i.e.
when stretto is used in the exposition and `subject_modulates` is True,
or when the answer enters before the subject finishes. It does not replace
`subject_checker`; it supplements it.

**File:** `cross_key_checker.py`

---

## When this checker runs

During the exposition of a modulating-subject piece, the subject
(in the home key) and the answer (in the dominant, modulating back to
the tonic) overlap for the duration of the stretto window. The
vertical intervals at common offsets are computed from MIDI pitches
in their respective keys. A parallel fault here is structurally
equivalent to one within a single key.

For non-modulating subjects (`subject_modulates = False`), the answer
is simply the subject transposed to the dominant within the home-key
framework. The cross-key check reduces to the stretto check already
performed by `subject_checker.check_treatment` with
`treatment="stretto"`. Do not duplicate that check here. This module
is called only when `brief.subject_modulates` is True.

---

## Reference Registers

Reuses `CHECKER_LEAD_REGISTER` and `CHECKER_CS_REGISTER` from
`subject_checker`. Import them; do not redefine.

---

## Data Types

### `CrossKeyFault`

```python
@dataclass(frozen=True)
class CrossKeyFault:
    onset_from:     Fraction  # onset of earlier common offset
    onset_to:       Fraction  # onset of later common offset
    interval_st:    int       # raw MIDI semitone distance at onset_to
    subject_key:    str
    answer_key:     str
    stretto_offset: Fraction  # beat offset of the answer's entry
```

---

## Functions

### `check_cross_key_overlap`

```python
def check_cross_key_overlap(
    subject_degrees:    list[int],
    subject_durations:  list[Fraction],
    subject_key:        str,
    answer_degrees:     list[int],
    answer_durations:   list[Fraction],
    answer_key:         str,
    stretto_offset:     Fraction,
) -> list[CrossKeyFault]:
```

Builds voice events for the subject (onset=0, key=`subject_key`,
register=`CHECKER_LEAD_REGISTER`) and the answer (onset=`stretto_offset`,
key=`answer_key`, register=`CHECKER_CS_REGISTER`) using
`subject_checker.build_voice_events`.

Finds common offsets using `subject_checker.find_common_offsets`.

Computes the interval sequence using `subject_checker.compute_interval_sequence`.

Detects parallel faults using `subject_checker.detect_parallel_faults`
with `treatment="cross_key"`, the two key strings, and
`stretto_offset`.

Returns the list of faults, each wrapped as `CrossKeyFault` (converting
`ParallelFault` fields to `CrossKeyFault` fields: `subject_key` and
`answer_key` replace `treatment`).

Preconditions (assert):
- `len(subject_degrees) == len(subject_durations)`
- `len(answer_degrees) == len(answer_durations)`
- `stretto_offset > Fraction(0)` (an offset of 0 is a unison entry,
  not a stretto)

### `check_exposition_overlap`

```python
def check_exposition_overlap(
    pair:           GeneratedSubjectPair,
    brief:          ResolvedBrief,
) -> list[CrossKeyFault]:
```

Convenience wrapper. Calls `check_cross_key_overlap` using:
- `subject_degrees = pair.subject_degrees`
- `subject_key = brief.home_key`
- `answer_degrees = pair.answer_degrees`
- `answer_key = brief.answer_key_path[1]` (the dominant key, index 1
  of the answer key path)
- `stretto_offset = brief.stretto_offset`

Returns early with `[]` when `brief.subject_modulates` is False
(no cross-key overlap to check).

---

## Tests

### `test_no_overlap_empty`
Subject duration = 1 bar, `stretto_offset` = 1 bar (no temporal
overlap). Assert empty fault list.

### `test_same_key_matches_subject_checker`
When `subject_key == answer_key`, `check_cross_key_overlap` must return
the same faults as `subject_checker.check_treatment` with
`treatment="stretto"` for the same degrees, key, and offset.

### `test_different_keys_parallel_octave`
Construct subject degrees [1, 3] in "C" and answer degrees [5, 7]
in "G" (same pitch classes, different octave due to key difference).
Manually verify the MIDI pitches produce parallel octaves at the
stretto window. Assert one `CrossKeyFault` returned.

### `test_different_keys_contrary_no_fault`
Construct subject and answer moving in contrary motion at the cross-key
boundary. Assert empty fault list.

### `test_check_exposition_overlap_no_modulation`
With `brief.subject_modulates = False`, assert `check_exposition_overlap`
returns `[]` without calling `build_voice_events`.

### `test_check_exposition_overlap_with_modulation`
With `brief.subject_modulates = True`, assert `check_exposition_overlap`
calls through to `check_cross_key_overlap` and returns any faults found.

### `test_precondition_zero_offset`
`stretto_offset = Fraction(0)` with any non-empty degree sequences.
Assert assertion error raised.
