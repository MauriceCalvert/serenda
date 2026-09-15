# Spec: note_writer.py (ARCHIVED 2026-09-15, operator ruling)

> **MODULE ABSENT (corrected 2026-09-15).** No `src/note_writer.py` exists and no commit ever
> added one, and the format below is not what the engine writes. The live writer is
> `_write_note(events, metre, path)` in `src/exordium/exordium_buildmid.py`, behind the
> `NoteWriter` Protocol port with production singleton `NOTE_WRITER` (re-exported by
> `exordium.exordium_writer`), passed as `driver.compose(note_writer=...)` and faked by
> `BufferNoteWriter` in `src/common/testing/fakes.py`; contract test
> `tests/note_writer_contract_test.py`. It writes no `##` metadata headers and has no
> `extended` switch: one fixed column header `offset,midi,duration,track,bar,beat,pitch`, with
> onset and duration as whole-note decimals (`common.note_event.note_decimal`). The `.note`
> dialects a reader accepts are described in `src/checker/note_stream_reader.py`. Kept for
> history.

**Responsibility:** Write a `.note` CSV file for human inspection of a
completed piece. No musical decisions. Pure serialisation of `Note` list
plus `FormalPlan` metadata. The `.note` file is the primary human-readable
diagnostic artifact (D003).

**File:** `src/note_writer.py`

---

## Format

A `.note` file is UTF-8, Unix line endings, no trailing comma on any
line. It consists of:
- Structured `##` key-value metadata headers.
- Optional free-text `#` comment lines.
- One column-header line listing exactly the columns that are present.
- One data row per note, with exactly as many comma-separated fields
  as the column header declares.

Any reader must parse the column-header line and adapt to whichever
columns are present. No schema version flag is required.

---

## Sort order

Rows are sorted by `offset` ascending, then `midinote` descending. At
any given time position, the highest-sounding note appears first
(score order: soprano before bass).

---

## Metadata headers

```
## key: C major
## time: 4/4
## genre: invention
## voices: 2
```

| Field | Source |
|---|---|
| `key` | derived from `plan.entries[0].local_key` — see Key Header Format |
| `time` | `f"{int(plan.bar_length)}/4"` |
| `genre` | `plan.genre` |
| `voices` | `plan.voice_count` |

`anacrusis` is omitted: sérenda does not use anacrusis bars.

---

## Mandatory columns

Always present. Data required for every row.

| Column | Type | Source |
|---|---|---|
| `offset` | float | `float(note.onset)` — beats from piece start |
| `midinote` | integer | `note.pitch` — concert-pitch MIDI |
| `duration` | fraction string | `note.duration`, formatted `"N/D"` (e.g. `"1/4"`, `"3/8"`) |
| `track` | integer | `note.voice` — 0-based voice index |

---

## Optional analytical columns

Written only when `extended=True`. A column is included in the header
and in every row if and only if at least one row has a non-empty value
for that column. A column where all rows would be empty is omitted
entirely — neither from the header nor from any row. Rows have no
trailing comma; the field count equals the number of declared columns
exactly.

| Column | Type | Source | Sparse? |
|---|---|---|---|
| `bar` | integer | `int(note.onset // plan.bar_length) + 1`, 1-based | no — present on every row |
| `beat` | float | `float(note.onset % plan.bar_length) + 1.0`, 1-based | no — present on every row |
| `notename` | string | see Notename Derivation | no — present on every row |
| `degree` | integer | `note.degree`, 1-based diatonic (1–7) | no — present on every row |
| `harmony` | string | always empty in sérenda (no per-beat harmony data) | **omitted entirely** |
| `phrase` | string | non-empty at first note of each section only | yes — blank elsewhere |
| `cadence` | string | `CadenceSpec.cadence_type`, non-empty only at cadence resolution bar | yes — blank elsewhere |

`harmony` is always omitted because sérenda does not compute per-beat
harmony; the column has no data for any row.

The presence rule means a minimal extended file with no cadences still
includes `phrase` (every piece has sections) but omits `cadence` (no
cadences in that plan, so all rows would be empty). The header exactly
reflects what is present.

---

## `write_note` function

```python
def write_note(
    notes: list[Note],
    plan: FormalPlan,
    path: Path,
    extended: bool | None = None,
) -> None:
```

`extended` controls whether optional analytical columns are written:
- `True`: write all available optional columns (subject to the
  column-presence rule above).
- `False`: write only the four mandatory columns.
- `None` (default): equivalent to `utils.debugging()` — True when a
  debugger is attached, False otherwise.

Asserts `path.parent.exists()` before writing.
Asserts `len(notes) > 0`.

Writes header block then CSV body. Does not use `csv.writer`; writes
string lines directly to preserve the `## ` header prefix.

Steps:
1. Resolve `extended`: if `None`, set to `utils.debugging()`.
2. Sort notes by `(onset, -pitch)` — ascending onset, descending pitch.
3. Determine the active column list. Start with the four mandatory
   columns. If `extended`:
   a. Build candidate optional columns in the order: `bar`, `beat`,
      `notename`, `degree`, `phrase`, `cadence`.
   b. For each candidate, compute its value for every note. If at
      least one note yields a non-empty string, include the column.
      Otherwise skip it.
4. Write `##` headers (key, time, genre, voices).
5. Write the column-header line using only the active columns,
   comma-separated, no trailing comma.
6. For each note (in sorted order), write a row with one field per
   active column, comma-separated, no trailing comma. Empty optional
   fields are written as empty string (two consecutive commas for a
   mid-row empty; no trailing comma for a trailing empty field — omit
   the field's value but not the comma before it if it is not the last
   column).

---

## Phrase labels

Each note maps to exactly one section by onset. The section label
depends on type:

| Section type | Format | Example |
|---|---|---|
| `EntrySpec` | `"entry [<local_key>]"` | `"entry [G]"` |
| `EpisodeSpec` | `"episode [<from_key> -> <to_key>]"` | `"episode [C -> Am]"` |
| `CadenceSpec` | `"cadence [<local_key>]"` | `"cadence [G]"` |

The `phrase` column is non-empty only on the first note (by sort order)
whose onset equals the section's start onset. All other notes in the
section have an empty phrase field.

Section extent lookup: build `(start_onset, end_onset, label)` tuples.

- Start onset: `(section.bar - 1) * plan.bar_length`, where `bar` is
  `EntrySpec.bar`, `EpisodeSpec.start_bar`, or
  `CadenceSpec.bar - CadenceSpec.bars + 1`.
- End onset: `start_onset + bars * plan.bar_length`, where `bars` is
  `EntrySpec.entry_bars`, `EpisodeSpec.bars`, or `CadenceSpec.bars`.

A note at onset `o` belongs to the section where
`start_onset <= o < end_onset`. In a plan that has passed
`_validate_coverage`, every note maps to exactly one section.

---

## Cadence column

Non-empty only on the first note (by sort order) whose onset falls in
a cadence resolution bar. The value is `CadenceSpec.cadence_type`.
All other notes in that bar, and all notes outside cadence bars, have
an empty cadence field.

A note's bar: `int(note.onset // plan.bar_length) + 1`.
A cadence's resolution bar: `CadenceSpec.bar`.

---

## Notename derivation

```python
PITCH_CLASS_NAMES[pitch % 12] + str(pitch // 12 - 1)
```

where `PITCH_CLASS_NAMES` is imported from `common.constants` (`common.note_event.midi_name`).
e.g. pitch 79 → `"G5"`, pitch 61 → `"C#4"`.

Sharps throughout; enharmonic spelling is not the concern of a
diagnostic artifact.

---

## Key header format

Derived from `plan.entries[0].local_key`:
- `"C"` → `"C major"`, `"Am"` → `"A minor"`, `"F#m"` → `"F# minor"`.

Root: characters up to (not including) a trailing `"m"`, capitalised.
Mode: `"major"` if key string does not end with `"m"`, else `"minor"`.

---

## Time header format

`f"{plan.metre[0]}/{plan.metre[1]}"`. Reads directly from `FormalPlan.metre`
(`tuple[int, int]`). No assertion on `bar_length` is needed; the metre tuple
is always well-formed if the plan was constructed by `planner.plan`.

---

## Duration format

`Fraction` formatted as `"N/D"` using `f"{d.numerator}/{d.denominator}"`.
A whole note (`Fraction(1)`) is written as `"1/1"`. Asserts duration is
in `music_math.VALID_DURATIONS` before formatting.

---

## Tests

### `test_write_note_creates_file`
Assert the output file exists after `write_note`.

### `test_write_note_header_key_major`
For a C major plan: assert line 1 is `"## key: C major"`.

### `test_write_note_header_key_minor`
For an A minor plan: assert line 1 is `"## key: A minor"`.

### `test_write_note_header_time_4_4`
For a plan with `metre=(4, 4)`: assert the `time` header is `"## time: 4/4"`.

### `test_write_note_mandatory_only_column_header`
With `extended=False`: assert column header line is
`"offset,midinote,duration,track"`.

### `test_write_note_extended_column_header_includes_analytical`
With `extended=True` and a plan that has at least one cadence and one
entry: assert the column header contains `bar`, `beat`, `notename`,
`degree`, `phrase`, `cadence` (in that order after the mandatory four).

### `test_write_note_extended_omits_empty_columns`
With `extended=True` and a plan with no cadences: assert `cadence` does
not appear in the column header.

### `test_write_note_no_trailing_comma`
Assert no line in the file ends with `","`.

### `test_write_note_row_field_count_matches_header`
Assert every data row has exactly as many comma-separated fields as the
column header.

### `test_write_note_row_count`
Assert the file has exactly `(header line count) + len(notes)` lines.

### `test_write_note_sorted_by_offset_pitch_desc`
Assert rows are sorted ascending by offset then descending by midinote.

### `test_write_note_mandatory_data_never_empty`
With `extended=False`: assert all four fields are non-empty in every
data row.

### `test_write_note_bar_beat`
For a note with `onset=Fraction(1)` and `bar_length=Fraction(1)`:
assert `bar == 2` and `beat == 1.0`.

### `test_write_note_phrase_entry`
For a note whose onset equals an `EntrySpec` start onset with
`local_key="G"`: assert its phrase field is `"entry [G]"`.

### `test_write_note_phrase_episode`
For a note whose onset equals an `EpisodeSpec` start onset with
`from_key="C"` and `to_key="Am"`: assert phrase field is
`"episode [C -> Am]"`.

### `test_write_note_phrase_non_start_empty`
For a note whose onset is inside (not at the start of) a section:
assert its phrase field is empty.

### `test_write_note_cadence_first_note_only`
For a cadence resolution bar: assert exactly one note has a non-empty
cadence field, and it is the first note by sort order in that bar.

### `test_write_note_harmony_column_absent`
Assert `"harmony"` does not appear in the column header, even with
`extended=True`. Sérenda has no harmony data.

### `test_write_note_extended_default_follows_debugging`
Monkeypatch `utils.debugging` to return `True`; call `write_note`
without the `extended` argument; assert the column header includes
analytical columns.

### `test_write_note_final_entry_phrase`
Construct a plan where the last section is an EntrySpec (no subsequent
section). Assert its first note has a non-empty phrase field (uses
`spec.entry_bars`, not a gap heuristic).
