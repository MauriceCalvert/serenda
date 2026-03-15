# Spec: instrument.py

**Responsibility:** Load instruments from YAML, provide range-checking and
transposition utilities. No musical decisions.

**File:** `instrument.py`
**Data:** `data/instruments/*.yaml`

---

## Class: InstrumentLib

### `InstrumentLib.load(data_dir: Path) -> InstrumentLib`

Reads all `*.yaml` files from `data_dir / "instruments"`. Returns a
populated library. Raises `FileNotFoundError` if the directory does not
exist. Raises `ValueError` for any file that fails validation.

Each YAML file has the following structure (example: harpsichord.yaml):

```yaml
name: harpsichord
actuators:
  - name: right_hand
    range: [53, 89]     # MIDI, concert pitch
    ...
  - name: left_hand
    range: [29, 65]
    ...
```

Each actuator maps to one `Instrument`. The instrument name is
`"{file_stem}_{actuator_name}"`, e.g. `"harpsichord_right_hand"`.
For non-keyboard instruments with a single actuator, the name is
just the file stem.

`transposition` is 0 for all instruments in the current data files.
The field is reserved for transposing instruments to be added later.

### `InstrumentLib.get(name: str) -> Instrument`

Returns a loaded Instrument by name. Raises `KeyError` if not found.

### `InstrumentLib.all_names() -> list[str]`

Returns all loaded instrument names, sorted alphabetically.

---

## Functions

### `pitch_in_range(instrument: Instrument, concert_pitch: int) -> bool`

Returns True if `concert_pitch` is within `[instrument.sounding_low,
instrument.sounding_high]` (inclusive).

### `written_to_concert(instrument: Instrument, written_pitch: int) -> int`

Returns `written_pitch - instrument.transposition`.

### `concert_to_written(instrument: Instrument, concert_pitch: int) -> int`

Returns `concert_pitch + instrument.transposition`.

### `validate_scoring(scoring: Scoring, voice_count: int) -> None`

Raises `ValueError` if:
- `scoring.assignments` does not contain exactly keys `{0, …, voice_count-1}`
- `scoring.preferences` does not contain exactly the same keys
- any preference value not in `{"high", "mid", "low"}`

---

## Known instrument ranges (from data files, for test fixtures)

| Name | sounding_low | sounding_high |
|---|---|---|
| harpsichord_right_hand | 53 (F3) | 89 (F6) |
| harpsichord_left_hand  | 29 (F1) | 65 (F4) |
| piano_right_hand | 60 (C4) | 96 (C7) |
| piano_left_hand  | 36 (C2) | 72 (C5) |
| violin | 55 (G3) | 103 (G7) |

---

## Tests

### `test_load_harpsichord`
Load from the standard data path. Assert `"harpsichord_right_hand"` is in
`all_names()` and its `sounding_low == 53`, `sounding_high == 89`.

### `test_load_harpsichord_left`
Assert `"harpsichord_left_hand"` has `sounding_low == 29`,
`sounding_high == 65`.

### `test_pitch_in_range_true`
Assert `pitch_in_range(harpsichord_right, 60)` is True.

### `test_pitch_in_range_false_low`
Assert `pitch_in_range(harpsichord_right, 52)` is False.

### `test_pitch_in_range_false_high`
Assert `pitch_in_range(harpsichord_right, 90)` is False.

### `test_non_transposing_roundtrip`
For any non-transposing instrument, assert
`written_to_concert(inst, p) == p` for any pitch `p`.

### `test_validate_scoring_wrong_count`
Assert `validate_scoring` raises `ValueError` when a voice index is missing.

### `test_validate_scoring_bad_preference`
Assert `validate_scoring` raises `ValueError` for a preference not in
the three permitted strings.

### `test_get_unknown_raises`
Assert `InstrumentLib.get("nonexistent")` raises `KeyError`.
