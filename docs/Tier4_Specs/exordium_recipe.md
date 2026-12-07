# Spec: exordium_recipe.py

**Responsibility:** Load an exordium recipe YAML file by name, validate it
against the recipe schema, and return a frozen dataclass. Resolve symbolic
onsets and material references against a `GeneratedSubjectPair` and
`ResolvedBrief` to produce a list of `ExordiumEvent` ready for rendering.

**File:** `src/exordium/exordium_recipe.py`
**Data:** `data/exordia/*.yaml`

*(Corrected 2026-09-15: the file moved from `src/exordium_recipe.py` at `8e57b76e`.
`resolve_material` and `VALID_MATERIALS` now live in the sibling
`src/exordium/exordium_recipe_material.py`, re-imported by `exordium_recipe.py`; the three
dataclasses are in `src/common/domain_exordium.py`; `compute_pitch_levels` is imported from
`theory.harmony`; the recipe interpreter the last section asks for in `exordium_writer.py` was
`_build_exordium_events` in `src/exordium/exordium_events.py`, deleted 2026-09-15 (#0375) with the
demo CLI it served. The production exposition path is `render_exordium` in
`src/exordium/exordium_span.py`.)*

*(2026-09-30: `render_exordium` renders several of the plan's ENTRY spans in one window -- the
subject's and the answer's -- so its suspension tie stops at each entry's start (`entry_starts`,
R016). A subject ending on the pitch its countersubject opens on re-strikes it at the answer's
barline instead of holding across it: duetto Am/1013 and Gm/1013 had shipped a `span_boundary`
error there.)*

**Design:** `docs/archive/exordium_design.md` §11 (archived).
**Vocabulary:** definitions.md (Exordium Recipes, Materials, Symbolic Onsets).

---

## Constants

```python
EXORDIA_DIR: Path = _ROOT / "data" / "exordia"

# exordium_recipe_material.py
VALID_MATERIALS: frozenset[str] = frozenset({
    "subject", "answer", "counter_subject", "counter_subject_with_answer",
    "counter_subject_2", "subject_inverted", "silent",
})

VALID_SYMBOLIC_ONSETS: frozenset[str] = frozenset({
    "0", "subject_end", "answer_end", "third_entry_end",
    "stretto_offset", "half_subject",
})
```

Recipes shipped in `data/exordia/`: `standard_exposition`, `stretto_exposition`,
`inverted_answer`, `three_part_exposition`, `four_part_exposition`.

---

## Data Types

### ExordiumEventSpec

One event in a recipe, as loaded from YAML (unresolved).

```python
@dataclass(frozen=True)
class ExordiumEventSpec:
    voice:    int     # 0-based voice index
    material: str     # from VALID_MATERIALS
    onset:    str     # symbolic onset string
```

### ExordiumRecipe

A complete recipe as loaded from YAML.

```python
@dataclass(frozen=True)
class ExordiumRecipe:
    name:        str
    voice_count: tuple[int, int]          # (min, max) supported
    events:      tuple[ExordiumEventSpec, ...]
```

### ExordiumEvent

A resolved event ready for rendering. All symbolic references
replaced with concrete values.

```python
@dataclass(frozen=True)
class ExordiumEvent:
    voice:        int              # 0-based voice index
    material:     str              # from VALID_MATERIALS
    onset:        Fraction         # resolved whole-note offset
    degrees:      list[int]        # 1-based diatonic degrees
    durations:    list[Fraction]   # whole-note units
    pitch_levels: list[int]        # cumulative diatonic offsets
    alteration:   list[int] | None = None  # per-note semitone alteration; None = diatonic
```

All three dataclasses live in `src/common/domain_exordium.py`, re-exported
through the `common.domain` facade.

---

## Function: `load_recipe`

```python
def load_recipe(
    name: str,
    exordia_dir: Path = EXORDIA_DIR,
) -> ExordiumRecipe:
```

Load `exordia_dir / f"{name}.yaml"`. Parse YAML. Validate:
- `name` field matches filename stem.
- `voice_count` is `[min, max]` with 1 <= min <= max <= 8.
- `events` is a non-empty list.
- Each event has `voice` (int >= 0), `material` (in VALID_MATERIALS),
  `onset` (in VALID_SYMBOLIC_ONSETS or parseable as a Fraction string).
- No two events share the same `(voice, onset)` pair.

Raises `FileNotFoundError` if the file does not exist.
A validation failure is an `AssertionError` naming the offending field
(a malformed Fraction onset string raises `ValueError` from `Fraction`).

Returns a frozen `ExordiumRecipe`.

---

## Function: `resolve_onset`

```python
def resolve_onset(
    onset_str: str,
    pair: GeneratedSubjectPair,
) -> Fraction:
```

Resolve a symbolic onset string to a concrete `Fraction`.

| Input | Resolution |
|---|---|
| `"0"` | `Fraction(0)` |
| `"subject_end"` | `sum(pair.subject_durations)` |
| `"answer_end"` | `sum(pair.subject_durations) + sum(pair.answer_durations)` |
| `"third_entry_end"` | `2 * sum(pair.subject_durations) + sum(pair.answer_durations)` (the fourth entry of a four-part exposition) |
| `"stretto_offset"` | `pair.stretto_offset` (assert not None) |
| `"half_subject"` | `sum(pair.subject_durations) / 2` |
| Fraction string | `Fraction(onset_str)` |

Assert that the result is non-negative.

---

## Function: `resolve_material`

```python
def resolve_material(
    material: str,
    pair: GeneratedSubjectPair,
) -> tuple[list[int], list[Fraction], list[int], list[int] | None]:
```

Return `(degrees, durations, pitch_levels, alteration)` for the given
material (`src/exordium/exordium_recipe_material.py`). `alteration` is the
per-note semitone colour (mined chromatics), `None` for a wholly diatonic
line.

| Material | degrees | durations | pitch_levels | alteration |
|---|---|---|---|---|
| `subject` | pair.subject_degrees | pair.subject_durations | pair.subject_pitch_levels | pair.subject_alteration |
| `answer` | `second_entry(pair)[0]`: the answer | pair.answer_durations | `answer_pitch_levels(...)` (the subject's contour moved; never rebuilt from degrees) | the answer's |
| `counter_subject` | pair.cs1_degrees | pair.cs1_durations | pair.cs1_pitch_levels | pair.cs1_alteration |
| `counter_subject_with_answer` | `second_entry(pair)[1]`: cs1 transposed with the answer | pair.cs1_durations | the countersubject's contour moved by its per-note step: the fifth, or the fourth where a tonal answer's fourth run holds the note at its attack and its strongest point (`counterpoint.answer_countersubject`) | transposed exactly with its accidentals (#0436) |
| `counter_subject_2` | pair.cs2_degrees | pair.cs2_durations | pair.cs2_pitch_levels | pair.cs2_alteration |
| `subject_inverted` | `melodic_inversion(...)` degrees | pair.subject_durations | the subject's own levels negated (`melodic_inversion`) | `None` (left diatonic) |
| `silent` | `[]` | `[]` | `[]` | `None` |

`counter_subject_with_answer` asserts `pair.answer_clean` (subject selection
refuses a pair whose transported CS1 clashes with the answer).
`counter_subject_2` asserts the pair carries a second countersubject (generated
only for three or more voices).

`subject_inverted` is `theory.harmony_degrees.melodic_inversion` over the subject's OWN pitch levels
(rebased on its head): each level is negated and the degree follows from it, so every leap keeps
its size upside down. *(Corrected 2026-09-24: the levels were rebuilt from the inverted degrees by
`compute_pitch_levels`, the shortest diatonic path, which flipped every leap of a fifth or wider.)*

Assert material is in VALID_MATERIALS.

---

## Function: `resolve_recipe`

```python
def resolve_recipe(
    recipe: ExordiumRecipe,
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> list[ExordiumEvent]:
```

Resolve all events in the recipe against the pair and brief.

1. Assert `brief.thematic_voices` is within `recipe.voice_count` range.
2. For each `ExordiumEventSpec` in `recipe.events`:
   a. Assert the event's voice index is below `brief.thematic_voices`.
   b. Call `resolve_onset` to get the concrete onset.
   c. Call `resolve_material` to get degrees, durations, pitch_levels, alteration.
   d. Construct an `ExordiumEvent`.
3. Sort the result by onset (a stable sort, so events at one onset keep
   their recipe order).
4. Return the sorted list.

## Function: `answer_voices`

```python
def answer_voices(name: str, exordia_dir: Path = EXORDIA_DIR) -> frozenset[int]:
```

The voices a recipe states the ANSWER in -- the exposition entries the
planner keys to the dominant (#0436).

---

## Tests

`tests/exordium_recipe_test.py`. `pytest.ini` collects `check_*`, so each
`test_<name>` below is the check `check_<name>`. The file also carries
`check_resolve_material_carries_alteration`,
`check_event_notes_applies_alteration` and
`check_resolve_material_subject_inverted_reflects_the_subjects_own_leaps`.

### `test_load_standard_exposition`
`load_recipe("standard_exposition")` returns an `ExordiumRecipe`
with 3 events, voice_count=(2,4), name="standard_exposition".

### `test_load_stretto_exposition`
`load_recipe("stretto_exposition")` returns an `ExordiumRecipe`
with 3 events. The second event has onset="stretto_offset".

### `test_load_inverted_answer`
`load_recipe("inverted_answer")` returns an `ExordiumRecipe`
with 3 events. The second event has material="subject_inverted".

### `test_load_nonexistent`
`load_recipe("nonexistent")` raises `FileNotFoundError`.

### `test_load_invalid_material`
A recipe YAML with material="bagpipes" raises `ValueError`.

### `test_load_duplicate_voice_onset`
A recipe with two events at (voice=0, onset="0") raises `ValueError`.

### `test_resolve_onset_zero`
`resolve_onset("0", pair)` returns `Fraction(0)`.

### `test_resolve_onset_subject_end`
`resolve_onset("subject_end", pair)` returns sum of subject_durations.

### `test_resolve_onset_stretto`
`resolve_onset("stretto_offset", pair)` returns `pair.stretto_offset`.

### `test_resolve_onset_fraction_string`
`resolve_onset("1/2", pair)` returns `Fraction(1, 2)`.

### `test_resolve_material_subject`
Returns pair.subject_degrees, pair.subject_durations, pair.subject_pitch_levels.

### `test_resolve_material_silent`
Returns three empty lists and `None` alteration.

### `test_resolve_recipe_standard`
Given a standard_exposition recipe and a valid pair, returns 3
ExordiumEvents sorted by onset, with correct degrees and durations.

### `test_resolve_recipe_voice_count_mismatch`
A recipe with voice_count=(3,4) and a brief with voice_count=2
raises AssertionError.

---

## Historical: the integration instructions (done)

> The three "Changes to ..." sections below were the integration
> instructions of the original design and are a historical record. They
> are carried out: the brief resolver reads the recipe name
> (`brief_resolver_journey._resolve_exordium`, default
> `standard_exposition`; the imitative model's `prepare_exordium` loads it)
> and stores it as `ResolvedBrief.exordium` (`brief_resolver.py`,
> `exordium=journey.exordium_name`); the genre files name their recipe,
> per voice-count variant where a genre has several (`invention.yaml`:
> `standard_exposition`, `three_part_exposition`, `four_part_exposition`);
> and the exposition is seated by `exordium_span.seat_exposition`.

## Changes to brief_resolver.py

Add one step after the genre file is loaded and before building
ResolvedBrief:

1. Read `exordium` field from merged dict. Default: `"standard_exposition"`.
2. Call `load_recipe(name=exordium_name, exordia_dir=EXORDIA_DIR)` to
   validate the recipe exists and is well-formed.
3. Store the name string (not the loaded recipe) on ResolvedBrief.

Add to `ResolvedBrief`:
```python
exordium: str  # recipe name, e.g. "standard_exposition"
```

The recipe is loaded again at render time by the exordium writer
or opening generator. The resolver validates existence only.

---

## Changes to genre YAML files

Add one line to each genre file:

```yaml
# invention.yaml
exordium: standard_exposition

# fugue.yaml
exordium: standard_exposition
```

---

## Changes to exordium_writer.py

Replace `_build_exordium_events` with a generic recipe interpreter:

1. Call `load_recipe(brief.exordium)`.
2. Call `resolve_recipe(recipe, pair, brief)`.
3. Seat the events as ONE register decision (#0464, as built:
   `exordium_span.seat_exposition`): walk the first voice's ranked opening octaves
   (`_exposition_octaves` -- nearest in band first, inside the compass) and, for each, the lower
   voices' stack (a key-octave below, then one octave further, `_STACK_DROPS`), and take the
   first register at which every event seats (`_find_safe_octave` dodges each event against the
   voices it sounds with).
4. Return the event list.

The octave-finding logic is a single ranking, `_ranked_octaves`, that takes any degree
sequence (it replaced `_pick_subject_octave`, `_find_safe_cs_octave` and, at #0464,
`_pick_voice_octave`).
