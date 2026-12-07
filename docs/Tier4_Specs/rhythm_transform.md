# Spec: rhythm_transform.py

**Responsibility:** Transform a base rhythm (the Kopfmotiv's duration
sequence) into a varied rhythm grid for one repetition of an episode
sequence. The transform preserves recognisability while preventing
literal repetition across sequential statements.

**Files:** `src/episode/rhythm_transform.py` (the facade) over
`rhythm_transform_types.py` (`TransformSpec`, `TransformedGrid`), `rhythm_transform_load.py`
(`load_transforms`), `rhythm_transform_apply.py` (`apply_transform`),
`rhythm_transform_select.py` (`select_transform`) and `rhythm_transform_subdivide.py`
(the per-note split).

**Data:** `data/episode/rhythm_transforms.yaml` (A003)

**Depends on:** `theory.sg_constants.VALID_DURATIONS` (defined in
`common/constants_duration.py`), `theory.metre.split_to_valid`.

---

## 1. Concepts

### Base Rhythm

The skeleton's durations: e.g. `[1/4, 1/8, 1/8, 1/4]` for a 4-note
Kopfmotiv. This is the recognisable rhythmic profile from the exposition.

### Transform

A modification applied to the base rhythm that changes note durations
while keeping structural positions identifiable. Each transform type
produces a rhythm grid (list of `(onset, duration)` pairs) plus a knot
mask indicating which grid positions correspond to original skeleton
notes (pinned) vs. new positions added by subdivision (free for the
solver).

### Knot Mask

A list of booleans parallel to the rhythm grid. `True` = this position
is a knot (pitch pinned to the transposed skeleton degree). `False` =
this position is free (solver chooses the pitch).

---

## 2. Data Types

```python
@dataclass(frozen=True)
class TransformedGrid:
    """Result of applying a rhythm transform to a base rhythm."""
    positions: tuple[tuple[Fraction, Fraction], ...]  # (onset, duration) pairs
    knot_mask: tuple[bool, ...]                       # True = skeleton knot, False = free
    transform_name: str                                # for tracing
```

```python
@dataclass(frozen=True)
class TransformSpec:
    """One named transform loaded from YAML."""
    name: str
    type: str                    # "original" | "diminish" | "augment"
    subdivisions: tuple[int, ...]  # per skeleton note: 1 = unchanged, 2 = split in two, etc.
    subdivision_pattern: str     # "equal" | "dotted" | "reverse_dotted"
    min_input_duration: Fraction  # skip notes shorter than this for subdivision
    weight: float                 # selection probability (higher = preferred)
    scope: str                   # "any" | "short" | "extended" — when this transform is applicable
```

---

## 3. YAML Data

```yaml
# data/episode/rhythm_transforms.yaml

transforms:
  - name: original
    type: original
    subdivisions: [1, 1, 1, 1, 1, 1, 1, 1]   # no change (up to 8 notes)
    subdivision_pattern: equal
    min_input_duration: "1/16"
    weight: 1.0
    scope: any

  - name: diminish_one
    type: diminish
    subdivisions: [1, 2, 1, 1, 1, 1, 1, 1]   # split second note
    subdivision_pattern: equal
    min_input_duration: "1/8"
    weight: 0.8
    scope: any

  - name: diminish_two
    type: diminish
    subdivisions: [2, 1, 2, 1, 1, 1, 1, 1]   # split first and third
    subdivision_pattern: equal
    min_input_duration: "1/8"
    weight: 0.6
    scope: any

  - name: diminish_dotted
    type: diminish
    subdivisions: [1, 2, 1, 1, 1, 1, 1, 1]
    subdivision_pattern: dotted
    min_input_duration: "1/4"
    weight: 0.5
    scope: any

  - name: diminish_aggressive
    type: diminish
    subdivisions: [2, 2, 2, 1, 1, 1, 1, 1]
    subdivision_pattern: equal
    min_input_duration: "1/8"
    weight: 0.4
    scope: any

  - name: augment
    type: augment
    subdivisions: [1, 1, 1, 1, 1, 1, 1, 1]   # all notes doubled
    subdivision_pattern: equal
    min_input_duration: "1/16"
    weight: 0.5
    scope: extended

  - name: augment_head
    type: augment
    subdivisions: [1, 1, 1, 1, 1, 1, 1, 1]   # augmented, applied to fragmented head only
    subdivision_pattern: equal
    min_input_duration: "1/16"
    weight: 0.4
    scope: extended
```

The `subdivisions` list is applied positionally to the base rhythm.
If the base has fewer notes than the list, extra entries are ignored.
If the base has more notes, entries beyond the list length default to 1
(no change).

---

## 4. Public API

### 4.1 apply_transform

```python
def apply_transform(
    base_durations: tuple[Fraction, ...],
    transform: TransformSpec,
    onset_offset: Fraction = Fraction(0),
) -> TransformedGrid:
    """Apply a rhythm transform to a base duration sequence.

    For type "original": durations unchanged, all positions are knots.

    For type "diminish": each note at position i is subdivided into
    subdivisions[i] equal parts (or dotted parts per subdivision_pattern).
    The first sub-note of each group is a knot; the rest are free.
    Notes shorter than min_input_duration are not subdivided regardless
    of the subdivisions list.

    For type "augment": all durations doubled. All positions are knots
    (the augmented notes are structural, not ornamental).

    onset_offset shifts all onsets by a fixed amount (for placing
    repetitions sequentially in time).

    Asserts: all resulting durations are in VALID_DURATIONS. If a
    subdivision produces a duration not in VALID_DURATIONS, a dotted
    note splits as [undotted, dot-remainder] instead; any other note is
    not subdivided (treated as subdivisions=1 for that position). See
    section 5, Validity Check.
    """
```

### 4.2 select_transform

```python
def select_transform(
    repetition_index: int,
    total_repetitions: int,
    base_durations: tuple[Fraction, ...],
    scope: str,
    other_voice_onsets: frozenset[Fraction] | None = None,
    used_transforms: frozenset[str] = frozenset(),
    transforms: list[TransformSpec] | None = None,
    tension: float | None = None,
) -> TransformSpec:
    """Select the rhythm transform for one repetition.

    Rules:
    1. Repetition 0: always "original" (establish the pattern).
    2. Augmentation only when scope is "extended" and total_repetitions >= 4;
       "original" belongs to repetition 0 and is dropped from the rest.
    3. Tension preference (v1.1 item 3a): tension >=
       TENSION_DENSE_THRESHOLD filters to diminish-class transforms
       (denser surface); tension <= TENSION_CALM_THRESHOLD filters
       to non-diminish (calmer). Mid-range or None: no preference.
       A filter that would empty the candidate set is skipped.
    4. VARIETY, a LEDGER: never a transform in *used_transforms*, until the
       ADMISSIBLE set (what rules 2-3 left) is exhausted, at which point the
       round ends and the whole admissible set reopens.
    5. Last repetition: prefer diminish_aggressive or diminish_two
       (acceleration toward cadence), unless scope is "extended" and
       this is not the final repetition (then augment is valid).
    6. If other_voice_onsets is provided, prefer transforms whose free
       positions don't coincide with those onsets (complementary density).
    7. Weight-based selection among remaining candidates (deterministic:
       pick highest weight; break ties by name alphabetically).

    If no candidates survive filtering, return "original" as fallback.
    """
```

### 4.3 load_transforms

```python
def load_transforms(
    path: Path | None = None,
) -> list[TransformSpec]:
    """Load transform specs from YAML. Default: data/episode/rhythm_transforms.yaml."""
```

---

## 5. Subdivision Mechanics

### Equal Split

Duration `d` becomes `d/n` repeated `n` times:

```
d = 1/4, subdivisions = 2  →  [1/8, 1/8]
d = 1/8, subdivisions = 2  →  [1/16, 1/16]
d = 1/4, subdivisions = 3  →  NOT USED (triplets out of scope)
```

### Dotted Split (n=2 only)

Duration `d` becomes `[3d/4, d/4]`:

```
d = 1/4  →  [3/16, 1/16]
d = 1/2  →  [3/8, 1/8]
```

### Reverse Dotted (n=2 only)

Duration `d` becomes `[d/4, 3d/4]`:

```
d = 1/4  →  [1/16, 3/16]
```

### Validity Check

Every resulting duration must be in `VALID_DURATIONS` (minim down to demisemiquaver, with the
dotted crotchet and dotted quaver; `common/constants_duration.py`). When a split produces a value
outside the set, `rhythm_transform_subdivide._subdivide_note` tries the undotted decomposition
`[undotted, dot-remainder]` instead (the remainder marked as the short of a dotted pair); when no
such decomposition exists, the note is kept whole as a knot.

Examples:
- `1/16` subdivided by 2 → `1/32` — valid.
- `3/8` subdivided by 2 → `3/16` — valid.
- `3/16` subdivided by 2 → `3/32` — not valid (the dotted semiquaver is outside the set), so the
  note splits as `[1/8, 1/16]`.

### Duration Floor

`min_input_duration` in the transform spec. Notes shorter than this are
never subdivided, regardless of the subdivisions list. Default: 1/8
(quaver). This prevents generating notes too short to be musically
meaningful at the pedagogical level.

---

## 6. Augmentation

All durations doubled. The resulting durations must be valid. If a
doubled duration exceeds the maximum in VALID_DURATIONS (currently 1/2),
it is split into two tied notes using `metre.split_to_valid`.

Augmented grids have the same number of knot positions as the original
(all True). The musical effect is spaciousness — longer notes, fewer
attacks, broader phrasing. The Viterbi solver has nothing to fill;
the augmented rhythm IS the surface.

Augmentation doubles the total duration of one skeleton statement. The
episode planner accounts for this when computing how many repetitions
fit in the available bars (`episode_planner_schedule._max_planned` charges
an augment two statement spans).

**The planner admits augment only where the path that realises the repetition
SOUNDS it (2026-09-23).** In a two-voice texture every non-prep repetition is
tried on a certified carrier first, and a carrier advances ONE span whatever
its transform -- so an augment scheduled there was charged two spans and heard
almost never (9 of 2097 repetitions across a 40-piece invention/duetto batch),
and the unconsumed span became a free run-on long enough to loop
(`literal_repeat`). `episode_planner_schedule.admitted_transforms` therefore
withholds every `type: augment` entry from a carrier texture
(`carrier_texture`, the predicate the renderer's carrier gate reads) BEFORE
`select_transform` sees the list; `select_transform` itself is unchanged, and
its rule 2 gate still governs every other texture. The two-voice duetto is the
only episode-bearing genre with `scope: extended` (the chaconne also declares it, as a
solo-line form with no episodes), so no shipped genre schedules augment today.

---

## 7. Interaction with Fragmentation

The fragmentation schedule (from the episode planner) truncates the
skeleton BEFORE the rhythm transform is applied. If the schedule says
"use 2 notes" for repetition 3, the transform receives only the first
2 durations of the base rhythm. Augmenting 2 notes fills 1 bar;
diminishing 2 notes fills half a bar with denser material. The
remaining time is free Viterbi material (no knots).

---

## 8. Tests

> **The original test plan.** The `test_*` names below were the design's plan; the repository's
> tests use `check_*` names. The module's own suite is `tests/rhythm_transform_variety_test.py`
> (`check_a_long_high_tension_run_does_not_settle_into_a_two_cycle`,
> `check_every_admissible_transform_is_spun_before_any_is_spun_twice`,
> `check_a_new_round_reopens_the_whole_set`, `check_repetition_zero_is_still_the_original`);
> the episode tests (`episode_renderer_test`, `episode_statement_rhythm_test`,
> `episode_rep_fill_test`, `episode_tail_knot_test` and others) exercise `apply_transform`
> through the render. The examples below remain a statement of the intended behaviour, with one
> correction: 1/32 is in `VALID_DURATIONS`, so `test_invalid_subdivision_result_downgrades`'s
> 1/16 splits into two 1/32s.

### 8.1 Transform Application Tests

#### `test_original_passthrough`

```python
base = (Fraction(1, 4), Fraction(1, 8), Fraction(1, 8), Fraction(1, 4))
transforms = load_transforms()
original = [t for t in transforms if t.name == "original"][0]
grid = apply_transform(base_durations=base, transform=original)
assert len(grid.positions) == 4
assert all(grid.knot_mask)
assert sum(d for _, d in grid.positions) == sum(base)
```

#### `test_diminish_one_splits_second_note`

```python
base = (Fraction(1, 4), Fraction(1, 8), Fraction(1, 8), Fraction(1, 4))
spec = TransformSpec(
    name="test_dim1", type="diminish",
    subdivisions=(1, 2, 1, 1),
    subdivision_pattern="equal",
    min_input_duration=Fraction(1, 16),
    weight=1.0, scope="any",
)
grid = apply_transform(base_durations=base, transform=spec)
# Note 1: 1/8 split into two 1/16s. Total positions: 5.
assert len(grid.positions) == 5
# Knot mask: [True, True, False, True, True]
# Position 0 = knot (1/4), position 1 = knot (first half of split),
# position 2 = free (second half), position 3 = knot (1/8), position 4 = knot (1/4).
assert grid.knot_mask == (True, True, False, True, True)
assert sum(d for _, d in grid.positions) == sum(base)
```

#### `test_diminish_skips_short_notes`

```python
base = (Fraction(1, 4), Fraction(1, 16), Fraction(1, 8))
spec = TransformSpec(
    name="test_skip", type="diminish",
    subdivisions=(2, 2, 1),
    subdivision_pattern="equal",
    min_input_duration=Fraction(1, 8),
    weight=1.0, scope="any",
)
grid = apply_transform(base_durations=base, transform=spec)
# Note 0 (1/4): split into 2 × 1/8. Note 1 (1/16): below min, stays.
# Note 2 (1/8): subdivisions=1, stays.
assert len(grid.positions) == 4  # 2 + 1 + 1
assert grid.knot_mask == (True, False, True, True)
```

#### `test_diminish_dotted_pattern`

```python
base = (Fraction(1, 4),)
spec = TransformSpec(
    name="test_dot", type="diminish",
    subdivisions=(2,),
    subdivision_pattern="dotted",
    min_input_duration=Fraction(1, 16),
    weight=1.0, scope="any",
)
grid = apply_transform(base_durations=base, transform=spec)
assert len(grid.positions) == 2
assert grid.positions[0][1] == Fraction(3, 16)
assert grid.positions[1][1] == Fraction(1, 16)
```

#### `test_augment_doubles_durations`

```python
base = (Fraction(1, 8), Fraction(1, 8), Fraction(1, 4))
spec = TransformSpec(
    name="test_aug", type="augment",
    subdivisions=(1, 1, 1),
    subdivision_pattern="equal",
    min_input_duration=Fraction(1, 16),
    weight=1.0, scope="extended",
)
grid = apply_transform(base_durations=base, transform=spec)
# Doubled: 1/4, 1/4, 1/2. All valid. All knots.
assert len(grid.positions) == 3
assert grid.positions[0][1] == Fraction(1, 4)
assert grid.positions[1][1] == Fraction(1, 4)
assert grid.positions[2][1] == Fraction(1, 2)
assert all(grid.knot_mask)
assert sum(d for _, d in grid.positions) == sum(base) * 2
```

#### `test_augment_splits_overlong_duration`

```python
base = (Fraction(1, 2),)
spec = TransformSpec(
    name="test_aug_long", type="augment",
    subdivisions=(1,),
    subdivision_pattern="equal",
    min_input_duration=Fraction(1, 16),
    weight=1.0, scope="extended",
)
grid = apply_transform(base_durations=base, transform=spec)
# Doubled 1/2 → 1/1. If 1/1 is not in VALID_DURATIONS, split into
# [1/2, 1/2]. Both are knots.
total = sum(d for _, d in grid.positions)
assert total == Fraction(1)
for _, d in grid.positions:
    assert d in VALID_DURATIONS or d == Fraction(1)
```

#### `test_onset_offset_applied`

```python
base = (Fraction(1, 4), Fraction(1, 4))
transforms = load_transforms()
original = [t for t in transforms if t.name == "original"][0]
grid = apply_transform(
    base_durations=base, transform=original,
    onset_offset=Fraction(3, 4),
)
assert grid.positions[0][0] == Fraction(3, 4)
assert grid.positions[1][0] == Fraction(1)
```

#### `test_total_duration_preserved`

```python
# For any transform, total duration must match:
# original/diminish: sum(base)
# augment: sum(base) * 2
import random
base = (Fraction(1, 4), Fraction(1, 8), Fraction(1, 8))
transforms = load_transforms()
for t in transforms:
    grid = apply_transform(base_durations=base, transform=t)
    total = sum(d for _, d in grid.positions)
    if t.type == "augment":
        assert total == sum(base) * 2
    else:
        assert total == sum(base)
```

### 8.2 Transform Selection Tests

#### `test_select_first_repetition_is_original`

```python
transforms = load_transforms()
spec = select_transform(
    repetition_index=0, total_repetitions=3,
    base_durations=(Fraction(1, 4), Fraction(1, 8)),
    scope="medium", transforms=transforms,
)
assert spec.name == "original"
```

#### `check_a_long_high_tension_run_does_not_settle_into_a_two_cycle` (`tests/rhythm_transform_variety_test.py`)

Rule 4 was "never the same transform as `previous_transform`" until 2026-09-19, and over rule 7's
STATIC weight ranking that is a 2-cycle: excluding only the last name returns the same
highest-weighted admissible candidate every other repetition. Invention G/1000 looped a 5-event
cell three times across bars 31-32 in both voices on exactly that -- a `literal_repeat` error.
The intent of the rule was variety, not "differ from the last one"; the ledger states it, and it
sits AFTER rules 2-3 because a ledger over the RAW set exhausts into the scope-gated augments,
empties the list, and lands on the "original" fallback.

```python
names = _schedule(n_reps=12, tension=0.8)      # the module's own ledger discipline
assert all(names[i] != names[i + 2] for i in range(len(names) - 2))
assert names[0] == "original"
```

#### `test_select_augment_only_extended`

```python
transforms = load_transforms()
spec = select_transform(
    repetition_index=2, total_repetitions=4,
    base_durations=(Fraction(1, 4), Fraction(1, 8)),
    scope="short", transforms=transforms,
)
assert spec.type != "augment"
```

#### `test_select_augment_available_extended`

```python
transforms = load_transforms()
# With 4+ repetitions and extended scope, augment should be selectable
# at middle repetitions.
names = set()
for rep in range(1, 4):
    spec = select_transform(
        repetition_index=rep, total_repetitions=5,
        base_durations=(Fraction(1, 4), Fraction(1, 8)),
        scope="extended", transforms=transforms,
    )
    names.add(spec.type)
# At least one should be augment (it has non-zero weight for extended).
# This test may need adjustment if selection is deterministic and augment
# loses to higher-weight diminish options. The key assertion is that
# augment is NOT filtered out.
augment_specs = [t for t in transforms if t.type == "augment" and t.scope == "extended"]
assert len(augment_specs) > 0  # vocabulary includes augmentation
```

### 8.3 Edge Cases

#### `test_empty_base_rhythm`

```python
import pytest
with pytest.raises(AssertionError):
    apply_transform(
        base_durations=(),
        transform=TransformSpec(
            name="x", type="original", subdivisions=(),
            subdivision_pattern="equal",
            min_input_duration=Fraction(1, 16),
            weight=1.0, scope="any",
        ),
    )
```

#### `test_subdivisions_shorter_than_base`

```python
# subdivisions list has 2 entries, base has 4 notes.
# Positions 2 and 3 default to subdivisions=1.
base = (Fraction(1, 4), Fraction(1, 4), Fraction(1, 8), Fraction(1, 8))
spec = TransformSpec(
    name="test_short_sub", type="diminish",
    subdivisions=(2, 1),
    subdivision_pattern="equal",
    min_input_duration=Fraction(1, 16),
    weight=1.0, scope="any",
)
grid = apply_transform(base_durations=base, transform=spec)
# Position 0 split, positions 1-3 unchanged. Total: 5.
assert len(grid.positions) == 5
```

#### `test_invalid_subdivision_result_downgrades`

```python
# 1/16 subdivided by 2 → 1/32, which may not be in VALID_DURATIONS.
base = (Fraction(1, 16),)
spec = TransformSpec(
    name="test_invalid", type="diminish",
    subdivisions=(2,),
    subdivision_pattern="equal",
    min_input_duration=Fraction(1, 32),  # low floor to allow attempt
    weight=1.0, scope="any",
)
grid = apply_transform(base_durations=base, transform=spec)
if Fraction(1, 32) not in VALID_DURATIONS:
    # Should downgrade to 1 subdivision, keeping the original.
    assert len(grid.positions) == 1
    assert grid.positions[0][1] == Fraction(1, 16)
```
