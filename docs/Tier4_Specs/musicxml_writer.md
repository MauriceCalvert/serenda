> **SUPERSEDED (2026-07-03)** by [`notation_output.md`](notation_output.md) --
> the complete publication-grade MusicXML + LilyPond spec. This file describes the
> original dumb serialiser (voice->part, sharps-only spelling) and is kept only for
> the divisions/lyric-contract detail the new spec still references. Do not build from
> this file. The live writer (`src/output/musicxml_writer.py`) writes at
> `DIVISIONS_PER_QUARTER = 96` (`src/output/mx_support.py`), so the 32nd values this file
> leaves unsupported (16 divisions per quarter, `NotImplementedError`) are written today.

# Spec: musicxml_writer.py

**Responsibility:** Write a `.musicxml` file for notation viewing
(e.g. MuseScore, Sibelius, Dorico). No musical decisions. Pure
serialisation. Uses `xml.etree.ElementTree` from the standard library;
no external dependencies.

**File:** `src/musicxml_writer.py` (corrected 2026-09-15: the live writer is
`src/output/musicxml_writer.py`, built to `notation_output.md` S5, not to this spec)

---

## Output format

MusicXML 3.1 Part-wise (`<score-partwise version="3.1">`). One
`<score-part>` per voice; each part contains one `<measure>` per bar.

### Voice-to-part mapping

Voice 0 is part `"P1"`, voice 1 is part `"P2"`, and so on. Part names
are `"Voice 1"`, `"Voice 2"`, etc. (1-based).

### Key and time signatures

Written in the first measure of every part:

- Key: `<key><fifths>N</fifths><mode>major|minor</mode></key>`. The
  `fifths` value is derived by `key_to_fifths(local_key)` where
  `local_key = plan.entries[0].local_key`.
- Time: `<time><beats>N</beats><beat-type>4</beat-type></time>` where
  `N = plan.metre[0]` and `<beat-type>` is `plan.metre[1]`.
  Reads from `FormalPlan.metre` (`tuple[int, int]`). The old formula
  `int(plan.bar_length)` is removed; it returned 1 for 4/4 under the
  whole-note convention, producing `<beats>1</beats>` — wrong.
  The `plan.bar_length.denominator == 1` assert is removed for the same
  reason (fails for 3/4 where `bar_length = Fraction(3, 4)`).

### Divisions

All durations are expressed in terms of divisions per quarter note.
Use 16 divisions per quarter note (sufficient for semiquavers; covers
all durations in `VALID_DURATIONS` down to `Fraction(1, 16)`).

| Duration | Beats | Divisions |
|---|---|---|
| Fraction(1,1) | 1 | 16 |
| Fraction(3,4) | 3/4 | 12 |
| Fraction(1,2) | 1/2 | 8 |
| Fraction(3,8) | 3/8 | 6 |
| Fraction(1,4) | 1/4 | 4 |
| Fraction(3,16) | 3/16 | 3 |
| Fraction(1,8) | 1/8 | 2 |
| Fraction(1,16) | 1/16 | 1 |

`Fraction(3,32)` and `Fraction(1,32)` require divisions = 32 to
express as integers. If either duration appears in the note list,
raise `NotImplementedError` with message `"32nd-note export not yet
supported"`. These durations are valid in sérenda but rare in baroque
keyboard textures; the restriction can be lifted by changing
DIVISIONS_PER_QUARTER to 32 when needed.

Asserts that `duration_to_divisions(d, DIVISIONS_PER_QUARTER) * plan.metre[0]` is an
integer for all `d` in `VALID_DURATIONS` before writing (every valid duration must
fit an integer number of times in one bar so the measure-duration check can be enforced).

### Rests

A voice may be silent in some beats of a bar (fugal texture). Fill
gaps with `<rest/>` notes. A gap is any span within a bar not covered
by a sounding note in that voice.

Gap-filling: for each bar, for each voice, collect the sounding notes
sorted by onset. Identify uncovered spans; insert a rest `<note>` for
each span. A rest note has `<rest/>` instead of `<pitch>`, a duration
computed from the span, and no tied flags. If the span duration is not
in `VALID_DURATIONS`, split it into the largest valid durations that
fit greedily (e.g. a 3-beat gap in 4/4 = dotted minim `Fraction(3,4)`
+ ... wait, 3 beats = minim + crotchet = `Fraction(1,2)` + `Fraction(1,4)`)
following the same splitting logic used by episode_renderer.

### Pitch encoding

For each sounding note, emit `<pitch><step>X</step><octave>N</octave>
<alter>A</alter></pitch>` where:
- `step`: letter A–G from pitch class.
- `octave`: `pitch // 12 - 1`.
- `alter`: `-1` for flat, `0` for natural, `1` for sharp (omit element
  if 0).

Use sharps throughout (consistent with `.note` file). The `alter`
element is emitted only when non-zero.

### Duration type names

| Fraction | MusicXML type |
|---|---|
| Fraction(1,1) | `whole` |
| Fraction(3,4) | `half` (dotted) |
| Fraction(1,2) | `half` |
| Fraction(3,8) | `quarter` (dotted) |
| Fraction(1,4) | `quarter` |
| Fraction(3,16) | `eighth` (dotted) |
| Fraction(1,8) | `eighth` |
| Fraction(1,16) | `16th` |

Dotted notes use `<dot/>` inside the note element.

---

## Analytical lyrics (`extended=True`)

When `extended=True`, analytical annotations are embedded as MusicXML
`<lyric>` elements on sounding notes (not on rests). Three lyric lines
are used, identified by `number` attribute:

| `number` | Content | When non-empty |
|---|---|---|
| `"1"` | Scale degree (`note.degree` as string, e.g. `"3"`) | Every sounding note |
| `"2"` | Phrase label (same format as `.note` phrase column) | First note at each section start onset |
| `"3"` | Cadence label (`CadenceSpec.cadence_type`) | First note (by onset then pitch desc) in cadence resolution bar |

Each `<lyric>` element contains a single `<text>` child with the
annotation string. Empty annotations are omitted entirely — no `<lyric>`
element is emitted for an empty line on a given note.

```xml
<note>
  <pitch>...</pitch>
  <duration>4</duration>
  <type>quarter</type>
  <lyric number="1"><text>3</text></lyric>
  <lyric number="2"><text>entry [G]</text></lyric>
</note>
```

Lyric line 1 is always present on sounding notes (degree is always
known). Lines 2 and 3 follow the same sparsity rules as the `phrase`
and `cadence` columns in the `.note` file: they appear on one note per
event, blank elsewhere.

The section-extent and cadence-bar logic for determining which note
carries the phrase and cadence labels is identical to the logic in
`note_writer`. Both modules derive it from `spec.entry_bars`,
`spec.bars`, and `spec.bar`, and must produce identical label
assignments for a given plan.

---

## Functions

### `write_musicxml`

```python
def write_musicxml(
    notes: list[Note],
    plan: FormalPlan,
    path: Path,
    extended: bool | None = None,
) -> None:
```

`extended` controls whether analytical `<lyric>` elements are inserted:
- `True`: insert lyrics on sounding notes as described above.
- `False`: no `<lyric>` elements.
- `None` (default): equivalent to `utils.debugging()` — True when a
  debugger is attached, False otherwise.

Asserts `path.parent.exists()`.
Asserts `len(notes) > 0`.
Builds the ElementTree in memory; writes with
`ElementTree.write(path, encoding="unicode", xml_declaration=True)`.

### `key_to_fifths`

```python
def key_to_fifths(key: str) -> int:
```

Returns the MusicXML `<fifths>` integer for a key string. Major keys:

| Key | Fifths |
|---|---|
| `"Cb"` | -7 |
| `"Gb"` | -6 |
| `"Db"` | -5 |
| `"Ab"` | -4 |
| `"Eb"` | -3 |
| `"Bb"` | -2 |
| `"F"` | -1 |
| `"C"` | 0 |
| `"G"` | 1 |
| `"D"` | 2 |
| `"A"` | 3 |
| `"E"` | 4 |
| `"B"` | 5 |
| `"F#"` | 6 |
| `"C#"` | 7 |

Minor keys: same root → same fifths value (MusicXML mode element
distinguishes). Strips trailing `"m"` before lookup. Asserts key root
is in the table.

### `duration_to_divisions`

```python
def duration_to_divisions(
    duration: Fraction,
    divisions_per_quarter: int,
) -> int:
```

Returns `round(float(duration) * divisions_per_quarter)`. Asserts
the result is exact (no rounding error) — i.e.
`Fraction(result, divisions_per_quarter) == duration`.

### `pitch_to_step_octave_alter`

```python
def pitch_to_step_octave_alter(pitch: int) -> tuple[str, int, int]:
```

Returns `(step, octave, alter)`. Uses sharps:
pitch class 0=C, 1=C#, 2=D, 3=D#, 4=E, 5=F, 6=F#, 7=G, 8=G#,
9=A, 10=A#, 11=B.

---

## Tests

### `test_write_musicxml_creates_file`
Assert the output file exists after `write_musicxml`.

### `test_write_musicxml_root_element`
Parse the output XML; assert root tag is `"score-partwise"` with
attribute `version="3.1"`.

### `test_write_musicxml_part_count`
For a 2-voice plan: assert the score has exactly 2 `<part>` elements.

### `test_write_musicxml_measure_count`
Assert each part has exactly `plan.total_bars` measures.

### `test_write_musicxml_key_signature`
Assert the first measure of each part contains a `<key>` element
with correct `<fifths>` value.

### `test_write_musicxml_time_signature`
Assert the first measure of each part contains a `<time>` element
with correct `<beats>` value.

### `test_write_musicxml_measure_duration`
For each measure in each part: assert the sum of all note and rest
durations (in divisions) equals `plan.metre[0] * DIVISIONS_PER_QUARTER`.

### `test_write_musicxml_no_lyrics_by_default_outside_debugger`
Monkeypatch `utils.debugging` to return `False`; call `write_musicxml`
without `extended`; assert the output contains no `<lyric>` elements.

### `test_write_musicxml_lyrics_when_extended_true`
Call `write_musicxml(..., extended=True)`; parse the output; assert at
least one sounding note has a `<lyric number="1">` element containing
the note's degree as text.

### `test_write_musicxml_no_lyrics_when_extended_false`
Call `write_musicxml(..., extended=False)`; assert the output contains
no `<lyric>` elements.

### `test_write_musicxml_lyric_degree_value`
For a note with `degree=3`, `extended=True`: assert its `<lyric
number="1"><text>` is `"3"`.

### `test_write_musicxml_lyric_phrase_at_section_start`
For a note whose onset equals an `EntrySpec` start onset with
`local_key="G"`, `extended=True`: assert it has `<lyric number="2">
<text>entry [G]</text>`.

### `test_write_musicxml_lyric_phrase_absent_mid_section`
For a note inside (not at the start of) a section, `extended=True`:
assert no `<lyric number="2">` element is present on that note.

### `test_write_musicxml_lyric_cadence_first_note_only`
For a cadence resolution bar, `extended=True`: assert exactly one note
in that bar has `<lyric number="3">`, and it is the first by onset then
pitch descending.

### `test_write_musicxml_no_lyric_on_rests`
With `extended=True`: assert no rest note element contains a `<lyric>`
child.

### `test_write_musicxml_extended_default_follows_debugging`
Monkeypatch `utils.debugging` to return `True`; call `write_musicxml`
without `extended`; assert `<lyric>` elements are present.

### `test_key_to_fifths_c_major`
Assert `key_to_fifths("C") == 0`.

### `test_key_to_fifths_g_major`
Assert `key_to_fifths("G") == 1`.

### `test_key_to_fifths_f_minor`
Assert `key_to_fifths("Fm") == -4`.

### `test_duration_to_divisions_quarter`
Assert `duration_to_divisions(Fraction(1, 4), 16) == 4`.

### `test_duration_to_divisions_dotted_half`
Assert `duration_to_divisions(Fraction(3, 4), 16) == 12`.

### `test_pitch_to_step_octave_alter_c4`
Assert `pitch_to_step_octave_alter(60) == ("C", 4, 0)`.

### `test_pitch_to_step_octave_alter_fsharp5`
Assert `pitch_to_step_octave_alter(78) == ("F", 5, 1)`.
