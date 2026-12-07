# Spec: key_journey_resolver.py

**Responsibility:** Convert a Roman-numeral key journey and a concrete
home key into a list of concrete key strings. No musical decisions;
pure lookup arithmetic.

**File:** `src/planner/key_journey_resolver.py`

The label table (`ROMAN_OFFSETS`) is also the alphabet
`imitative.imitative_journey` filters mined key-area tokens by, so a label
added here widens that alphabet.

---

## Function: `resolve_journey`

```python
def resolve_journey(
    home_key: str,
    journey:  list[str],
) -> list[str]:
```

Maps each Roman numeral label in `journey` to a concrete key string
relative to `home_key`. Returns a list of the same length as `journey`.

**Inputs:**

- `home_key`: a key string per definitions.md §9, e.g. `"C"`, `"Am"`.
- `journey`: a list of Roman numeral labels as they appear in genre
  YAML files, e.g. `["I", "V", "vi", "ii", "I"]` for major or
  `["i", "III", "v", "iv", "i"]` for minor.

**Output:** a list of key strings, e.g. `["C", "G", "Am", "Dm", "C"]`.

**Algorithm:**

1. Parse `home_key` to extract the root pitch class (semitones from C,
   0–11) and mode (`"major"` or `"minor"`).
2. For each label in `journey`, look up the semitone offset and
   destination mode from the lookup table below.
3. Compute `destination_root_semitone = (home_root + offset) % 12`.
4. Convert to a key string using the pitch-class-to-name table
   (choosing the enharmonic spelling that avoids double accidentals
   and minimises accidentals overall, consistent with the home key's
   spelling).
5. Append the mode suffix: none for major, `"m"` for minor.

**Lookup table — semitone offset and destination mode per Roman numeral
label.** Labels used in the genre files are the only ones required; any
label not in this table causes `ValueError`.

| Label | Semitone offset from home root | Destination mode |
|-------|-------------------------------|-----------------|
| I     | 0                             | major           |
| ii    | 2                             | minor           |
| iii   | 4                             | minor           |
| IV    | 5                             | major           |
| V     | 7                             | major           |
| vi    | 9                             | minor           |
| VII   | 10                            | major           |
| i     | 0                             | minor           |
| III   | 3                             | major           |
| iv    | 5                             | minor           |
| v     | 7                             | minor           |
| VI    | 9                             | major           |
| bVI   | 8                             | major           |

Labels are case-sensitive and read from the home's own degree, not from
the key signature: `VI` is the MAJOR key +9 (from a minor home, the
raised sixth: F minor to D major), and `bVI` the major key +8, the flat
submediant (F minor to D-flat, F-sharp minor to D, E minor to C), the
cello prelude's third middle key in minor
(`data/grammars/cello_prelude/frame.yaml` `keys.third`).

**Enharmonic spelling policy.** Use sharps when the home key uses
sharps (G, D, A, E, B, F#, C#); use flats when the home key uses flats
(F, Bb, Eb, Ab, Db, Gb). For C major / A minor, use sharps (`SHARP_KEYS`:
C G D A E B F# C# and Am Em Bm F#m C#m G#m D#m A#m; every other home spells
with flats). The
destination key string uses the same accidental convention as the home
key. This is a hard rule, not a preference — the renderer and subject
checker use the key string directly for pitch lookup, so the spelling
must be unambiguous.

Preconditions (each refused with `ValueError` naming the fault):
- `home_key` parses as a valid key string (root in A–G, optional `#`
  or `b`, optional `m`).
- `journey` is non-empty.
- All labels in `journey` are in the lookup table.

---

## Function: `truncate_journey`

```python
def truncate_journey(
    journey: list[str],
    scope:   str,
) -> list[str]:
```

Returns a prefix of `journey` of length determined by `scope`:

| scope      | stops returned |
|------------|---------------|
| `"short"`    | 3              |
| `"medium"`   | 4              |
| `"extended"` | all            |

If `len(journey) < stops`, returns the full journey (no error).
Raises `ValueError` if `scope` not in the three permitted values
(`SCOPE_LENGTHS`).

Its callers today are its tests: each Form supplies its own journey labels
(`CompositionModel.journey_labels`, brief_resolver.md step 3), and the
imitative route length is the corpus-typical one. It stands as the scope
rule's one statement.

---

## Tests

`tests/key_journey_resolver_test.py` (each `test_<name>` below is
`check_<name>`, the `pytest.ini` convention). It also carries
`check_resolve_flat_submediant` (`bVI`: Fm -> Db, F#m -> D, Em -> C) and
`check_the_table_s_twelve_labels_resolve_by_their_offsets`.

### `test_resolve_major_canonical`
`resolve_journey("C", ["I", "V", "vi", "ii", "I"])` == `["C", "G", "Am", "Dm", "C"]`.

### `test_resolve_minor_canonical`
`resolve_journey("Am", ["i", "III", "v", "iv", "i"])` == `["Am", "C", "Em", "Dm", "Am"]`.

### `test_resolve_sharp_home`
`resolve_journey("G", ["I", "V", "vi"])` == `["G", "D", "Em"]`.

### `test_resolve_flat_home`
`resolve_journey("Bb", ["I", "IV", "V"])` == `["Bb", "Eb", "F"]`.

### `test_resolve_minor_home_sharp`
`resolve_journey("Em", ["i", "III", "v"])` == `["Em", "G", "Bm"]`.

### `test_resolve_unknown_label`
`resolve_journey("C", ["I", "X"])` raises `ValueError`.

### `test_resolve_invalid_home_key`
`resolve_journey("H", ["I"])` raises `ValueError` (H is not a valid root).

### `test_truncate_short`
`truncate_journey(["I","V","vi","ii","I"], "short")` == `["I","V","vi"]`.

### `test_truncate_medium`
`truncate_journey(["I","V","vi","ii","I"], "medium")` == `["I","V","vi","ii"]`.

### `test_truncate_extended`
`truncate_journey(["I","V","vi","ii","I"], "extended")` == `["I","V","vi","ii","I"]`.

### `test_truncate_short_journey`
`truncate_journey(["I","V"], "medium")` == `["I","V"]` (no error when journey shorter than scope).

### `test_truncate_bad_scope`
`truncate_journey(["I","V"], "huge")` raises `ValueError`.
