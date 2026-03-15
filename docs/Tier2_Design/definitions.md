# Definitions and Conventions

This document is the single authoritative reference for every numeric
and representational convention used throughout the system. Where any
other document contradicts this one, this one is correct and the other
must be fixed.

No document, spec, YAML file, or comment may define or imply a convention
that is not stated here. If something is missing, add it here first, then
reference it everywhere else.

---

## 1. Duration System

### 1.1 The unit

The whole note has duration **1** (`Fraction(1)`). All other durations
are fractions of a whole note. This is standard proportional notation:
the name of a note tells you its fraction.

| Name | Fraction | Float |
|---|---|---|
| Whole note (semibreve) | `Fraction(1)` | 1.0 |
| Dotted minim | `Fraction(3, 4)` | 0.75 |
| Minim (half note) | `Fraction(1, 2)` | 0.5 |
| Dotted crotchet | `Fraction(3, 8)` | 0.375 |
| Crotchet (quarter note) | `Fraction(1, 4)` | 0.25 |
| Dotted quaver | `Fraction(3, 16)` | 0.1875 |
| Quaver (eighth note) | `Fraction(1, 8)` | 0.125 |
| Dotted semiquaver | `Fraction(3, 32)` | 0.09375 |
| Semiquaver (sixteenth note) | `Fraction(1, 16)` | 0.0625 |
| Demisemiquaver (thirty-second) | `Fraction(1, 32)` | 0.03125 |

Any duration not in this table is illegal in brava (L006, `VALID_DURATIONS`).
Triplet durations and the breve are out of scope.

### 1.2 What is not the unit

A crotchet is **not** 1. A beat is **not** 1. These conventions appear in
some software (e.g. MIDI ticks-per-quarter) but are not used here. Any
code or comment that says "crotchet = 1" or "beat = 1" is wrong.

---

## 2. Bar Length

Bar length is derived from the time signature. It is the total duration
of one bar expressed in whole-note units.

```
bar_length = numerator / (denominator / 4) / 4
           = numerator * Fraction(1, denominator)
```

More directly: the denominator names the note value that gets one beat;
the numerator counts how many of those beats fill a bar.

| Time signature | Denominator note | Beats | Bar length |
|---|---|---|---|
| 4/4 | crotchet = `Fraction(1,4)` | 4 | `4 × Fraction(1,4) = Fraction(1)` |
| 3/4 | crotchet = `Fraction(1,4)` | 3 | `3 × Fraction(1,4) = Fraction(3,4)` |
| 6/8 | quaver = `Fraction(1,8)` | 6 | `6 × Fraction(1,8) = Fraction(3,4)` |
| 2/2 | minim = `Fraction(1,2)` | 2 | `2 × Fraction(1,2) = Fraction(1)` |
| 3/2 | minim = `Fraction(1,2)` | 3 | `3 × Fraction(1,2) = Fraction(3,2)` |

Note that 4/4 and 2/2 have the same bar length (`Fraction(1)`) but
different beat structure. Bar length alone does not identify a time
signature; the full metre field is needed for beat-position logic.

The current subjects all use 4/4. `bar_length = Fraction(1)` throughout
until 3/4 subjects exist.

---

## 3. Metre Representation

The time signature is stored as a pair of integers `[numerator, denominator]`.

```
metre: [4, 4]   # 4/4
metre: [3, 4]   # 3/4
metre: [6, 8]   # 6/8
```

`bar_length` is **derived** from `metre`, never stored independently in
data files. Code that needs `bar_length` computes it as:

```python
bar_length = Fraction(metre[0], metre[1]) * 4
# equivalently: Fraction(metre[0]) * Fraction(4, metre[1])
```

The factor of 4 converts from beat-denominator units to whole-note units.

In Python the conversion is:

```python
from fractions import Fraction
def bar_length_from_metre(numerator: int, denominator: int) -> Fraction:
    return Fraction(numerator, denominator) * 4
```

YAML subject files store `metre: [4, 4]`. `bar_length` does not appear
in YAML files.

---

## 4. Onset and Beat Position

### 4.1 Piece onset

All note onsets are measured from the start of the piece in whole-note
units. Bar 1, beat 1 = `Fraction(0)`. Onsets are always non-negative.

```
onset = (bar - 1) * bar_length + beat_offset_within_bar
```

where `beat_offset_within_bar` is measured in whole-note units from the
start of the bar (not from beat 1).

### 4.2 Bar numbering

Bars are **1-based**. The first bar of the piece is bar 1. Bar index 0
does not exist.

```python
bar_number = int(onset // bar_length) + 1   # 1-based
```

### 4.3 Beat offset within a bar

Beat offsets within a bar are measured in whole-note units from the
bar's start onset.

For 4/4 (`bar_length = Fraction(1)`):

| Beat | Offset |
|---|---|
| Beat 1 | `Fraction(0)` |
| Beat 2 | `Fraction(1, 4)` |
| Beat 3 | `Fraction(1, 2)` |
| Beat 4 | `Fraction(3, 4)` |

For 3/4 (`bar_length = Fraction(3, 4)`):

| Beat | Offset |
|---|---|
| Beat 1 | `Fraction(0)` |
| Beat 2 | `Fraction(1, 4)` |
| Beat 3 | `Fraction(1, 2)` |

Strong beats in 4/4 are beats 1 and 3: offsets `Fraction(0)` and
`Fraction(1, 2)`. Weak beats are beats 2 and 4: offsets `Fraction(1, 4)`
and `Fraction(3, 4)`.

Strong beats in 3/4 are beat 1 only: offset `Fraction(0)`.

### 4.4 What "beat offset" means in skeleton entries

The `skeleton` field of `SubjectPair` lists `(beat_offset, vertical_interval)`
pairs where `beat_offset` is measured from the start of the subject's
first bar in whole-note units. For a 2-bar 4/4 subject, the four
strong beats are at offsets `Fraction(0)`, `Fraction(1, 2)`, `Fraction(1)`,
`Fraction(3, 2)`.

In YAML: `"0/1"`, `"1/2"`, `"1/1"`, `"3/2"`.

---

## 5. Fraction Formatting in YAML

All `Fraction` values in YAML are written as `"N/D"` strings. The
loader calls `Fraction(string)` to parse them. Examples:

| Value | YAML |
|---|---|
| `Fraction(1, 4)` | `"1/4"` |
| `Fraction(1, 2)` | `"1/2"` |
| `Fraction(3, 4)` | `"3/4"` |
| `Fraction(1)` | `"1/1"` |
| `Fraction(3, 2)` | `"3/2"` |

`"4/1"` is never correct for a bar length or duration; `Fraction(4)` is
not a note value in the whole-note system. If you see `"4/1"` in a YAML
file, it is a bug.

Bare integers (e.g. `"1"`) are accepted by `Fraction()` and may appear
in YAML for whole-number values, but `"1/1"` is preferred for clarity.

---

## 6. Diatonic Degree Convention

Degrees are **1-based**: tonic = 1, supertonic = 2, …, leading tone = 7.
Zero is never a valid degree; it almost always means a 0-based indexing
error has occurred. The `degree_and_octave_to_midi` function asserts
`degree != 0` separately from the range check.

```
1 = tonic       (do)
2 = supertonic  (re)
3 = mediant     (mi)
4 = subdominant (fa)
5 = dominant    (sol)
6 = submediant  (la)
7 = leading tone / subtonic (ti / te)
```

The degree convention applies to `subject_degrees`, `cs_degrees`,
`cs2_degrees`, `fragment_degrees`, and the `degree` field on `Note`.

---

## 7. Octave Convention

Octave numbers follow the MIDI standard (Yamaha convention): middle C
(MIDI pitch 60) is C4. The formula is:

```
midi_pitch = (octave + 1) * 12 + pitch_class
```

where `pitch_class` is 0 (C) through 11 (B).

| Note | Octave | MIDI |
|---|---|---|
| C-1 | -1 | 0 |
| C4 (middle C) | 4 | 60 |
| A4 (concert A) | 4 | 69 |
| C9 | 9 | 120 |

Valid octave range in brava: -1 through 9 (`MIDI_OCTAVE_MIN`, `MIDI_OCTAVE_MAX`).

Octave must always be **explicit**. No function may infer an octave from
proximity, register bounds, or any other context (L025). The planner
computes and stores octaves in specs; the renderer reads them.

---

## 8. MIDI Pitch Convention

All pitches in the system are **concert-pitch MIDI integers** (0–127).
Transposing instruments are handled exclusively at output time. The
planning and rendering layers never see written pitch for transposing
instruments.

The valid range is `MIDI_PITCH_MIN = 0` through `MIDI_PITCH_MAX = 127`.
Every MIDI pitch computation is followed by a range assert.

---

## 9. Key String Convention

Keys are represented as strings:

```
Major: uppercase root letter, optional accidental
       e.g. "C", "G", "F#", "Bb", "Eb"

Minor: lowercase root letter + accidental (if any) + "m"
       e.g. "Am", "Em", "F#m", "Bm", "Bbm", "Cm"
```

Sharps: `#`. Flats: `b`. Double accidentals are not used.

The root is always one or two characters; the mode suffix `"m"` for minor
is always lowercase. There is no space. `"A minor"` is not a key string;
it is a display format used only in file headers.

---

## 10. Voice Index Convention

Voices are **0-based** integer indices. Voice 0 is conventionally the
highest-sounding voice (soprano, right hand); voice 1 is the next lower
(bass, left hand in a 2-voice texture). For N voices: voice 0 is highest,
voice N-1 is lowest, by convention.

Voice index 0 does not mean "the subject voice". The subject (lead voice)
is identified by `EntrySpec.lead_voice`, which may be any voice index.

### Track numbering

The word "track" has two distinct meanings depending on context:

**In `.note` files:** `track = note.voice` (0-based). Soprano = track 0,
bass = track 1. This is the value in the `track` column of the CSV.

**In MIDI files and DAW display:** The MIDI type-1 file has `voice_count + 1`
tracks. Track 0 is the tempo track. Voice 0 is written to MIDI track 1;
voice 1 is written to MIDI track 2. DAWs typically display tracks
**1-based**, so the tempo track is display-track 1, soprano is
display-track 2, and bass is display-track 3.

Consequence: **bass (voice 1) appears as track 3 in a DAW, not track 1.**
This is not a bug; it is the inevitable result of the tempo track
occupying MIDI track 0 combined with 1-based DAW display.

Summary for a 2-voice piece:

| Voice | `.note` track column | MIDI track index | DAW display track (1-based) |
|---|---|---|---|
| 0 (soprano) | 0 | 1 | 2 |
| 1 (bass) | 1 | 2 | 3 |
| — (tempo) | — | 0 | 1 |

---

## 11. Bar Length in Code vs YAML

Summary of where each representation appears:

| Location | What is stored | Example (4/4) |
|---|---|---|
| YAML subject files | `metre: [numerator, denominator]` | `metre: [4, 4]` |
| `SubjectPair.bar_length` | `Fraction` in whole-note units | `Fraction(1)` |
| `FormalPlan.bar_length` | `Fraction` in whole-note units | `Fraction(1)` |
| Note durations | `Fraction` in whole-note units | `Fraction(1, 4)` for crotchet |
| Note onsets | `Fraction` in whole-note units | `Fraction(0)` for bar 1 beat 1 |
| YAML durations | `"N/D"` fraction strings, whole-note units | `"1/4"` for crotchet |
| YAML beat offsets (skeleton, stretto) | `"N/D"` fraction strings, whole-note units | `"1/2"` for beat 3 of 4/4 |

`bar_length` is never stored as `Fraction(4)`. In 4/4, `bar_length = Fraction(1)`.

---

## 12. Note-writer and MusicXML Time Header

The time header `"4/4"` in `.note` files and `<beats>N</beats>` in
MusicXML are derived from the metre, **not** from `bar_length` directly.

For a `FormalPlan` with `bar_length = Fraction(1)` (4/4):

- `.note` time header: `"4/4"` (i.e. the original metre numerator and
  denominator, stored alongside `bar_length` in `FormalPlan.metre`).
- MusicXML `<beats>`: 4 (the numerator).
- MusicXML `<beat-type>`: 4 (the denominator).

`FormalPlan` carries a `metre: tuple[int, int]` field alongside
`bar_length` for this purpose. The `bar_length` alone is insufficient
to reconstruct the time signature (4/4 and 2/2 have the same
`bar_length`; 3/4 and 6/8 have the same `bar_length`).

---

## 13. Template Duration Convention (Cadences)

Duration values in `data/cadences/templates.yaml` are stored as
**fraction-of-bar** strings: `"1/2"` means half a bar, not a minim.

At render time, `cadence_renderer` converts to whole-note units:

```python
duration_beats = Fraction(template_duration_string) * bar_length
```

For 4/4 (`bar_length = Fraction(1)`): `"1/2"` → `Fraction(1, 2)` = minim. ✓
For 3/4 (`bar_length = Fraction(3, 4)`): `"1/2"` → `Fraction(3, 8)` = dotted crotchet. ✓

The multiplication is mandatory. Using the raw template fraction as a
beat duration is a bug (it would produce note durations 4× too short in
4/4, as `Fraction(1, 2)` raw is a minim in the whole-note system but a
half-bar in templates.yaml — these happen to be the same in 4/4 only).
The conversion is documented here to make the intent unambiguous.

---

## 14. Imitation Offset Convention

`EpisodeSpec.imitation_offset` and `EntrySpec.delay` (stretto) are
measured in **whole-note units**, consistent with all other durations.

For a 4/4 episode with a one-bar imitation offset:
`imitation_offset = Fraction(1)` (one whole bar = one whole note in 4/4).

For a half-bar offset in 3/4:
`imitation_offset = Fraction(3, 8)` (half of `bar_length = Fraction(3, 4)`).

---

## 15. MIDI Tick Convention

MIDI files express durations in **ticks**. The MIDI standard defines
ticks per quarter note (ticks per crotchet), not ticks per whole note.
Brava uses `TICKS_PER_QUARTER = 480`.

Because brava durations are in whole-note units and MIDI ticks count
crotchets, the conversion requires a factor of 4:

```
ticks = whole_note_duration * 4 * TICKS_PER_QUARTER
```

| Note | Whole-note value | Ticks (at 480 tpq) |
|---|---|---|
| Whole note (semibreve) | `Fraction(1)` | 1920 |
| Minim (half note) | `Fraction(1, 2)` | 960 |
| Crotchet (quarter note) | `Fraction(1, 4)` | 480 |
| Quaver (eighth note) | `Fraction(1, 8)` | 240 |
| Semiquaver (sixteenth) | `Fraction(1, 16)` | 120 |

The MIDI tempo event specifies microseconds **per crotchet** (not per
whole note). At 120 BPM: `60_000_000 // 120 = 500_000` µs per crotchet.

The parameter to `beats_to_ticks` is named `ticks_per_quarter` to make
the MIDI convention explicit. The word "beat" is avoided because in
brava's whole-note system a "beat" is ambiguous, whereas "quarter" is
unambiguous (it means crotchet).

## 16. Piece Start and End

```
Piece starts at onset:  Fraction(0)  (bar 1, beat 1)
Piece ends at onset:    total_bars * bar_length
```

A note is within the piece if `Fraction(0) <= onset < total_bars * bar_length`.
Any note with `onset >= total_bars * bar_length` is outside the piece and
must be dropped by the renderer (R016). This is an exclusive upper bound:
a note that starts exactly at the piece end is dropped.
