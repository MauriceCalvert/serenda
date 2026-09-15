# Spec: midi_writer.py (ARCHIVED 2026-09-15, operator ruling)

> **MODULE ABSENT (corrected 2026-09-15).** No `src/midi_writer.py` exists and no commit ever
> added one; `notes_to_track`, `beats_to_ticks` and `validate_notes` below exist nowhere in
> `src/`, and there is no `output_port.py` to wrap them. The live `.mid` writer is
> `_write_mid(events, metre, home_key, path, tempo_bpm, ...)` in
> `src/exordium/exordium_buildmid.py`, behind the `MidiWriter` Protocol port with production
> singleton `REAL_MID_WRITER` (re-exported by `exordium.exordium_writer`), passed as
> `driver.compose(mid_writer=...)` and faked by `BufferMidiWriter` in
> `src/common/testing/fakes.py`. Tests: `tests/midi_writer_test.py`,
> `tests/midi_writer_port_test.py`. Kept for history.

**Responsibility:** Convert a list of Notes and Scoring to a MIDI file.
Apply instrument transpositions at output time. No musical decisions.
This module is an implementation detail of `MidiOutputPort` in
`output_port.py`; the domain never imports it directly (A006).

**File:** `src/midi_writer.py`
**Library:** `mido`

---

## Functions

### `write_midi(notes: list[Note], scoring: Scoring, tempo: int, metre: tuple[int, int], path: Path) -> None`

Writes a type-1 MIDI file (one track per voice plus one tempo track).

`metre` is `(numerator, denominator)`, e.g. `(4, 4)`. It is written
as a MIDI `time_signature` meta-message so DAWs display correct bar lines.
`bar_length` is not a parameter; the MIDI format has no concept of
bar length and duration conversion is handled entirely by `beats_to_ticks`.

Steps:
1. `validate_notes(notes, scoring)`.
2. Append a `time_signature` meta-message to the tempo track.
3. Append a `set_tempo` meta-message to the tempo track.
4. Group notes by `note.voice`.
5. For each voice, call `notes_to_track(voice_notes, scoring.assignments[voice], tempo)`.
6. Write to `path` with `TICKS_PER_QUARTER = 480` ticks per crotchet (MIDI convention).

`tempo` is BPM. MIDI tempo event = `60_000_000 // tempo` microseconds
per beat.

Raises `FileNotFoundError` if the parent directory of `path` does not
exist. Raises `ValueError` if `notes` is empty.

Note: `FormalPlan` is not accepted by this function. The MIDI format
carries no metadata beyond pitch, duration, and tempo. `write_midi` is
called by `MidiOutputPort.write`, which receives `plan` via the
`OutputPort` interface but does not forward it here.

### `notes_to_track(notes: list[Note], instrument: Instrument, tempo: int) -> object`

Returns a `mido.MidiTrack`. Notes sorted by onset before conversion.

Applies `concert_to_written(instrument, note.pitch)` to each note.
Notes whose written pitch falls outside [0, 127] after transposition
are skipped with a warning log entry. In the current data files all
instruments have `transposition == 0`, so this path is unreachable;
it exists for future transposing instruments only.

### `beats_to_ticks(beats: Fraction, ticks_per_quarter: int) -> int`

Converts a duration in **whole-note units** to MIDI ticks.

Formula: `round(float(beats) * 4 * ticks_per_quarter)`.

The factor of 4 converts from whole-note units to crotchet units
(MIDI's native unit). One whole note = 4 crotchets = `4 * ticks_per_quarter` ticks.

The parameter is named `ticks_per_quarter` (not `ticks_per_beat`) to
make the MIDI convention explicit and prevent confusion with sérenda's
whole-note duration system.

### `validate_notes(notes: list[Note], scoring: Scoring) -> None`

Raises `ValueError` if:
- Any note's voice is not in `scoring.assignments`.
- Any note's pitch is outside [0, 127].
- Any note has `duration <= Fraction(0)`.
- Any note has `onset < Fraction(0)`.

These are renderer invariants; violations here indicate a bug in a
renderer. The correct long-term fix is for each renderer to assert
these invariants before returning, making `validate_notes` a redundant
final check.

---

## Tests

### `test_write_midi_creates_file`
Assert the output file exists after `write_midi`.

### `test_write_midi_track_count`
Assert the MIDI file has `voice_count + 1` tracks (one per voice plus
tempo track).

### `test_beats_to_ticks_whole_note`
Assert `beats_to_ticks(Fraction(1), 480) == 1920`.
(Whole note = 4 crotchets = 4 × 480 ticks.)

### `test_beats_to_ticks_minim`
Assert `beats_to_ticks(Fraction(1, 2), 480) == 960`.
(Minim = 2 crotchets = 2 × 480 ticks.)

### `test_beats_to_ticks_crotchet`
Assert `beats_to_ticks(Fraction(1, 4), 480) == 480`.
(Crotchet = 1 crotchet = 480 ticks.)

### `test_beats_to_ticks_quaver`
Assert `beats_to_ticks(Fraction(1, 8), 480) == 240`.
(Quaver = 0.5 crotchets = 240 ticks.)

### `test_beats_to_ticks_rounding`
Assert `beats_to_ticks(Fraction(1, 12), 480) == 160`.
(Triplet quaver approximation; round(4 × 480 / 12) = round(160.0) = 160.)

### `test_validate_notes_bad_voice`
Assert `validate_notes` raises `ValueError` for an unknown voice index.

### `test_validate_notes_zero_duration`
Assert `validate_notes` raises `ValueError` for `duration == Fraction(0)`.

### `test_validate_notes_negative_onset`
Assert `validate_notes` raises `ValueError` for `onset < Fraction(0)`.

### `test_notes_to_track_applies_transposition`
For a transposing instrument (transposition=2): assert MIDI note numbers
in the track are 2 higher than the concert pitches.

### `test_notes_to_track_out_of_range_skipped`
For concert pitch 126, transposition=2 (written=128): assert the note
is absent from the track and no exception is raised.
