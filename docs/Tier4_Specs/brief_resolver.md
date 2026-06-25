# Spec: brief_resolver.py

**Responsibility:** Load a genre YAML file and an affect YAML file, overlay
the caller's brief dict, run the nine-step dependency chain from
subject_architecture.md §9, and return a fully-resolved `ResolvedBrief`.
This is the entry point for every subject generation run.

**File:** `brief_resolver.py`
**Data:**
- `data/genres/<name>.yaml`
- `data/rhetoric/affects/<name>.yaml`

---

## Constants

```python
DEFAULT_SEED: int = 42

VALID_STRETTO:         frozenset[str] = frozenset({"none","optional","expected","required"})
VALID_HARMONIC_RHYTHM: frozenset[str] = frozenset({"bar","half_bar","beat"})
VALID_SCOPE:           frozenset[str] = frozenset({"short","medium","extended"})
VALID_CODETTA:         frozenset[str] = frozenset({"none","optional","required"})
VALID_ARCHETYPES:      frozenset[str] = frozenset({"scalar","triadic","chromatic","compound","sequence"})
VALID_CHROMATICISM:    frozenset[str] = frozenset({"none","chromatic_passing","augmented_sixth"})
VALID_RHYTHMIC_ARCH:   frozenset[str] = frozenset({"running","dotted","suspensive","mixed"})
```

---

## Function: `resolve`

```python
def resolve(
    genres_dir:  Path,
    affects_dir: Path,
    brief:       dict,
) -> ResolvedBrief:
```

Executes the dependency chain (subject_architecture.md §9) and returns a
`ResolvedBrief`. The `brief` dict is a sparse overlay: any field present
in `brief` overrides the genre file value for that field. Fields absent
from `brief` take their genre file defaults.

**Step 1 — Load genre file and overlay brief.**

Locate `genres_dir / f"{brief['genre']}.yaml"`. Raises `FileNotFoundError`
if absent. Load as dict. Overlay field by field with `brief` values.
If `brief` does not contain `"genre"`, raise `ValueError("brief must contain genre")`.
Validate all genre-level fields against their type and constraint (see
domain.md `ResolvedBrief` and the genre schema in subject_architecture.md §7).
Raise `ValueError` naming the offending field on the first failure.

After overlay, the following fields are available:
`metre`, `voice_count`, `subject_length_bars`, `inversion_distances`,
`stretto`, `opening_degree`, `harmonic_rhythm`, `scope`,
`development_journey_major`, `development_journey_minor`, `archetype_bias`,
`opening_octave`, `codetta`, `subject_modulates`, `answer_interval`,
`exordium`, `instrument_profile`, `default_affect`.

`instrument_profile` is parsed into an `InstrumentProfile` frozen dataclass.
If `requires_rest` is True and `breath_unit` is absent from the YAML,
raise `ValueError("instrument_profile.breath_unit required when requires_rest is true")`.
If `requires_rest` is False, set `breath_unit = None`.

**Step 2 — Resolve affect.**

If `brief` contains `"affect"`, use that value. Otherwise use
`default_affect` from the genre file. Locate
`affects_dir / f"{affect_name.lower()}.yaml"`. Raises `FileNotFoundError`
if absent. Parse into an `IntervalVocabulary` and extract
`rhythmic_archetype`, `rhythm_density`, `sequenceability_weight`, `mode`.

Validate:
- `mode` in `{"major", "minor"}`.
- `rhythm_density` in `VALID_RHYTHM_DENSITY` (`{"dense", "moderate", "sparse"}`).
- `rhythmic_archetype` in `VALID_RHYTHMIC_ARCH`.
- `sequenceability_weight` in `[0.0, 1.0]`.
- `step_bias` and `ascending_bias` in `[0.0, 1.0]`.
- `chromaticism` in `VALID_CHROMATICISM`.

**Step 3 — Choose home key and build subject_key_path.**

If `brief` contains `"home_key"`, use it. Otherwise choose randomly from
the affect's `key_set` using `random.Random(seed).choice(key_set)`.
`seed` comes from `brief.get("seed", DEFAULT_SEED)`.

Use `mode` to select the correct journey list: if `mode == "major"`,
use `key_journey_major`; if `mode == "minor"`, use `key_journey_minor`.
If `brief` contains `"key_journey"`, use that list directly (no
scope truncation).

Truncate to `scope` stops using `key_journey_resolver.truncate_journey`.
Call `key_journey_resolver.resolve_journey(home_key, truncated_journey)`
→ `subject_key_path`.

If `subject_modulates` is True, build `answer_key_path` by calling
`resolve_journey` with the reversed journey (inverted journey: reverse
the list of Roman numeral labels). If `subject_modulates` is False,
set `answer_key_path = None`.

**Step 4 — Choose archetype.**

If `brief` contains `"archetype"`, validate it is in `VALID_ARCHETYPES`
and use it; set `archetype_pinned = True`. Otherwise choose randomly from
`archetype_bias` using `random.Random(seed + 1).choice(archetype_bias)` and
leave `archetype_pinned = False`.

`archetype_pinned` is the determinism gate for the imitative kopfmotiv
archetype steer (#0101): the steer biases subject SELECTION toward the pinned
family only when the value was explicitly pinned, never on a seed draw. Corpus
pieces do not pin `archetype`, so the engraved corpus stays byte-identical (A005)
and only pinned lab outputs change.

**Step 5 — Determine answer type from opening_degree.**

This is not stored in `ResolvedBrief`; it is determined during generation
by the degree sequence. `opening_degree` is stored and passed to the
generator, which uses it to locate the mutation zone (subject_architecture.md §10).

**Step 6 — subject_modulates consequences.**

Already handled in step 3 (`answer_key_path`). Logged here for clarity:
when `subject_modulates` is True, the generator's Kadenz closing degree
constraint and the CS harmonic skeleton derivation change. These are
enforced in `subject_generator`, not here.

**Step 7 — Stretto offset is not resolved here.**

Not stored in `ResolvedBrief`. The stretto offset is per Kopfmotiv
candidate: `stretto_offset = sum(km.durations)`, computed by the
subject generator when the candidate is scored. Downstream consumers
derive it from the zone boundary
(`sum(pair.subject_durations[:pair.zones.kopfmotiv_end])`;
subject_architecture.md §15).

**Step 8 — Derive strong beat positions from metre.**

Not stored in `ResolvedBrief`; derived at generation time by
`subject_generator` from `metre`.

**Step 9 — Build and return ResolvedBrief.**

All fields now fixed. Construct and return `ResolvedBrief` with all
fields populated. No field may be None except `answer_key_path`
(when `subject_modulates` is False).

**L021 warning.** If any brief field, when combined with genre defaults,
makes generation impossible, log an L021 warning before returning.
Impossible combinations caught here (not at generation time):
- `stretto == "required"` and `archetype == "sequence"`:
  sequence archetypes have spans up to 9 semitones, exceeding the
  fugue Kopfmotiv span limit of 5 semitones.
  Warning message: `"stretto=required with archetype=sequence: span limit 5st will reject all sequence heads; consider archetype=scalar or stretto=expected"`.
- `inversion_distances` has two entries and `stretto == "required"`:
  triple-inversion constraint simultaneously with required stretto
  is very restrictive. Not forbidden, but warn:
  `"inversion_distances=[9,11] with stretto=required: combined consonance check is highly restrictive; expect frequent relaxation"`.

---

## Tests

### `test_resolve_minimal_major`
`resolve(genres_dir, affects_dir, {"genre": "invention"})` returns a
`ResolvedBrief` with `genre == "invention"` and `mode == "major"`.

### `test_resolve_minimal_minor`
`resolve(genres_dir, affects_dir, {"genre": "fugue_3", "affect": "Klage"})` returns
a `ResolvedBrief` with `mode == "minor"`.

### `test_resolve_brief_overrides_genre`
With brief `{"genre": "invention", "harmonic_rhythm": "beat"}`,
assert `resolved.harmonic_rhythm == "beat"`.

### `test_resolve_affect_override`
With brief `{"genre": "invention", "affect": "Klage"}`, assert
`resolved.mode == "minor"`.

### `test_resolve_home_key_in_brief`
With brief `{"genre": "invention", "home_key": "G"}`, assert
`resolved.home_key == "G"`.

### `test_resolve_seed_determinism`
Two calls with identical brief (no home_key) and same seed produce
the same `ResolvedBrief`.

### `test_resolve_seed_variation`
Two calls with briefs differing only in `seed` may produce different
`home_key` (probabilistic; test that the mechanism works by using seeds
that select different indices of a multi-element key_set).

### `test_resolve_subject_modulates_builds_answer_path`
With brief `{"genre": "invention", "subject_modulates": true}`, assert
`resolved.answer_key_path` is not None and has the same length as
`resolved.subject_key_path`.

### `test_resolve_no_modulation_answer_path_none`
Default invention brief: assert `resolved.answer_key_path is None`.

### `test_resolve_unknown_genre`
`resolve(genres_dir, affects_dir, {"genre": "nonexistent"})` raises
`FileNotFoundError`.

### `test_resolve_unknown_affect`
`resolve(genres_dir, affects_dir, {"genre": "invention", "affect": "Unknown"})` raises
`FileNotFoundError`.

### `test_resolve_missing_genre_key`
`resolve(genres_dir, affects_dir, {})` raises
`ValueError("brief must contain genre")`.

### `test_resolve_bad_harmonic_rhythm`
Brief with `"harmonic_rhythm": "triplet"` raises `ValueError`.

### `test_resolve_scope_truncates_journey`
With scope `"short"` (3 stops), assert `len(resolved.subject_key_path) == 3`.

### `test_resolve_explicit_key_journey_overrides_scope`
Brief with `"key_journey": ["I", "V"]` produces
`len(resolved.subject_key_path) == 2` regardless of scope.

### `test_resolve_l021_warning_stretto_sequence`
Brief `{"genre": "fugue_3", "archetype": "sequence"}` triggers L021
warning (captured via logging). Assert `resolved` is still returned.

### `test_resolve_instrument_profile_requires_rest_no_breath_unit`
Construct a minimal genre YAML with `requires_rest: true` and no
`breath_unit` field. Assert `resolve` raises `ValueError`.
