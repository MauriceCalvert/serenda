# Spec: music_math.py

> **MODULE ABSENT (corrected 2026-09-15).** No `src/music_math.py` exists and no commit ever
> added one; of the functions below, `degree_and_octave_to_midi`, `degree_to_pitch_class`,
> `key_scale_pitch_classes`, `assert_valid_duration`, `is_valid_duration`, `bar_onset` and
> `beats_per_bar` are defined nowhere in `src/`. The live homes of this responsibility are
> `src/theory/` (`theory.harmony_scale.parse_key`; `theory.harmony_scale.degrees_to_midi_with_octave`,
> list-based with explicit pitch levels and an opening octave; `theory.metre.bar_length`,
> `theory.metre.bar_and_beat`), `src/common/constants_duration.py` (`VALID_DURATIONS`) and
> `common.note_event.note_decimal`. `docs/Tier1_Normative/laws.md` L005 and L025 named
> `music_math` until their 2026-09-15 amendment. Kept for history.

**Responsibility:** All pitch arithmetic, key parsing, duration constants,
and beat arithmetic. No musical decisions. No I/O. Pure functions and
constants. Every module that needs any of these imports from here; no
reimplementation elsewhere (L005).

**File:** `src/music_math.py`

---

## Constants

### `MIDI_OCTAVE_MIN: int = -1`

The lowest MIDI octave. C at octave -1 is MIDI pitch 0.

### `MIDI_OCTAVE_MAX: int = 9`

The highest MIDI octave at which any pitch class can still produce a
valid MIDI pitch. C9 = MIDI 108. Pitch classes above 7 at octave 9
would exceed MIDI 127; the post-computation range assert in
`degree_and_octave_to_midi` catches these.

### `DEGREE_MIN: int = 1`

Lowest valid 1-based diatonic degree.

### `DEGREE_MAX: int = 7`

Highest valid 1-based diatonic degree.

### `MIDI_PITCH_MIN: int = 0`

Lowest valid MIDI pitch.

### `MIDI_PITCH_MAX: int = 127`

Highest valid MIDI pitch.

### `VALID_DURATIONS: frozenset[Fraction]`

The complete set of note durations permitted in output. All durations
used when constructing a `Note` must be members of this set (L006).
Canonical source: `src/common/constants_duration.py`, re-exported by
`common.constants` and by `theory.sg_constants`.

```python
VALID_DURATIONS: frozenset[Fraction] = frozenset({
    Fraction(1, 2),    # minim
    Fraction(3, 8),    # dotted crotchet
    Fraction(1, 4),    # crotchet
    Fraction(3, 16),   # dotted quaver
    Fraction(1, 8),    # quaver
    Fraction(1, 16),   # semiquaver
    Fraction(1, 32),   # demisemiquaver
})
```

Triplet durations and the breve are intentionally excluded; baroque
instrumental counterpoint does not use them in this system. The floor is
the demisemiquaver, reinstated by operator ruling 2026-08-03 (Bach
composes 1/32 runs: 7 of the 50 mined head gestures carry one). The legal
grid `output.score_source` asserts is `LEGAL_GRID = min(VALID_DURATIONS)`
(1/32), the note-carry floor; the generator itself composes on the coarser
1/16 (`GENERATOR_DURATIONS`). The dotted semiquaver (3/32) is outside the
set by decision. *(The 2026-07-27 reading this section carried, a 1/16 floor
with 32nd values left to ornament signs and humanisation, is the ruling the
2026-08-03 one reversed.)*

The ceiling is the minim. Longer values reach the score only as the
cadential broadening of a final tonic to a full bar, declared separately
as `CADENCE_BROADENING_DURATIONS` (`common.constants_notation`) — an
addition on top of this set, not a widening of it.

*(Corrected 2026-07-27, finding #0195. This section previously listed a
ten-value set, matching neither the code nor L006, and named a
`andante/shared/constants.py` that does not exist in this project.)*

---

## Functions

### `assert_valid_duration(duration: Fraction, context: str = "") -> None`

Asserts that `duration` is in `VALID_DURATIONS`. `context` is included
in the assertion message to identify the call site. Every renderer that
constructs a `Note` calls this before the constructor (L006).

### `bar_onset(bar: int, bar_length: Fraction) -> Fraction`

Returns the beat onset of `bar` (1-based). `bar_onset(1, …) == Fraction(0)`.
Asserts `bar >= 1`.

### `beats_per_bar(bar_length: Fraction) -> Fraction`

Returns the number of crotchet beats in a bar. Accepts `bar_length` in
whole-note units (the canonical representation: `Fraction(1)` for 4/4,
`Fraction(3, 4)` for 3/4). Returns `bar_length * 4`. Single point of
truth for this conversion (L017); prevents ad-hoc multiplication elsewhere.

Examples: `beats_per_bar(Fraction(1)) == Fraction(4)` (4/4);
`beats_per_bar(Fraction(3, 4)) == Fraction(3)` (3/4).

### `degree_and_octave_to_midi(degree: int, octave: int, key: str, raise_degree_7: bool) -> int`

Returns the MIDI pitch for a diatonic degree at an explicitly supplied
octave. All four parameters are mandatory; no defaults exist.

**What `raise_degree_7` does.** A piano keyboard has black and white
keys. Moving one key to the right (whether black or white) is one
semitone up. When `raise_degree_7=True`, the pitch of degree 7 is
moved one key to the right. That is the entire operation.

Why it exists: in a minor key, degree 7 sits two semitones below
degree 1 (the home note). One semitone is a tighter gap, and a note
that is only one semitone below the home note has a strong tendency to
resolve upward into it — the ear expects it to arrive. Two semitones
is a looser gap with less pull. So at a cadence in a minor key you
typically want the raised version; in the middle of a phrase the
unraised version is more natural. The function does not make that
decision; the caller does.

In a major key degree 7 is already one semitone below degree 1;
`raise_degree_7=True` adds a semitone that would not exist in the
scale, producing a wrong note. Pass `False` for major keys.

The parameter does nothing other than this one arithmetic step: add 1
to the pitch class of degree 7 when the key is minor. No other degree
is affected.

**No defaults.** The caller must supply every parameter. Omitting any
one is a compile-time error.

**Determinism.** Given the same four inputs this function always returns
the same output. It performs no search, no proximity comparison, and no
octave inference.

**Precondition asserts** (all fire before any computation):

1. `isinstance(degree, int)` — rejects `float`, `None`, and subclasses.
   Message: `"degree must be int, got <type>"`.

2. `degree != 0` — distinct from the range check. A zero degree is almost
   always a 0-based indexing mistake.
   Message: `"degree is 0: degrees are 1-based (1=tonic, 7=leading tone); "
   "a 0-based degree is a programming error"`.

3. `DEGREE_MIN <= degree <= DEGREE_MAX` — rejects degrees outside [1, 7].
   Message: `"degree <n> outside [1, 7]"`.

4. `isinstance(octave, int)` — rejects `float` and `None`.
   Message: `"octave must be int, got <type>"`.

5. `MIDI_OCTAVE_MIN <= octave <= MIDI_OCTAVE_MAX` — rejects octaves
   outside [-1, 9].
   Message: `"octave <n> outside [MIDI_OCTAVE_MIN, MIDI_OCTAVE_MAX]"`.

6. `isinstance(key, str) and len(key) > 0` — rejects empty string and
   non-string.
   Message: `"key must be a non-empty str, got <value!r>"`.

7. `isinstance(raise_degree_7, bool)` — rejects integer `0` and `1` and
   `None`. This is the most important type check: passing `0` or `1`
   instead of `False` or `True` is a common mistake that passes all
   other guards silently.
   Message: `"raise_degree_7 must be bool (True/False), not <type>; "
   "int 0/1 is not accepted"`.

**Computation:**

```
pitch_class = degree_to_pitch_class(
    degree=degree, key=key, raise_degree_7=raise_degree_7
)
midi = (octave + 1) * 12 + pitch_class
```

**Postcondition assert** (fires after computation):

8. `MIDI_PITCH_MIN <= midi <= MIDI_PITCH_MAX` — catches degree/octave
   combinations that are theoretically valid individually but together
   produce a pitch outside the MIDI range (e.g. B9 = MIDI 131).
   Message: `"MIDI pitch <midi> out of range [0, 127]: "
   "degree=<d>, octave=<o>, key=<k>, raise_degree_7=<s>, "
   "pitch_class=<pc>"`.

**In major keys** `raise_degree_7` has no effect (degree 7 is already the
leading tone); it must still be passed. The function does not assert
on the combination `(major key, raise_degree_7=True)`; it is silently
correct.

**`place_near` is forbidden.** This function never looks at prior
notes, register bounds, or any notion of proximity. The caller owns
the octave. If the caller does not know the octave, the octave must be
determined by the planner and stored in the spec before the renderer
is called. See L025.

### `degree_to_pitch_class(degree: int, key: str, raise_degree_7: bool) -> int`

Returns pitch class (0–11) for 1-based diatonic `degree` in `key`. If
`raise_degree_7` is `True` and the mode is minor, degree 7 is
raised one semitone. Asserts `1 <= degree <= 7`.

**No default for `raise_degree_7`.** The parameter has no default
value. The caller must be explicit. (Previous versions had a `False`
default; it is removed to prevent silent wrong behaviour in minor keys.)

Direct callers should prefer `degree_and_octave_to_midi`, which subsumes
this function and adds the full precondition suite. `degree_to_pitch_class`
remains public for callers that need pitch class only (e.g. interval
arithmetic) without an octave.

### `is_valid_duration(duration: Fraction) -> bool`

Returns `True` if `duration` is a member of `VALID_DURATIONS`.

### `key_scale_pitch_classes(key: str) -> list[int]`

Returns the 7 pitch classes (0–11) for each diatonic degree in `key`.
Index 0 = degree 1 (tonic).

### `parse_key(key: str) -> tuple[int, str]`

Returns `(root_pitch_class, mode)` for a key string such as `"C"`,
`"Am"`, `"F#m"`. Asserts the root is in `common.constants.KEY_PC`. Mode is
`"major"` or `"minor"`.

---

**`place_near` is removed.** It previously existed here and was used by
`entry_renderer.degrees_to_midi` to select the nearest octave given a
prior note and a register. It is removed as a consequence of L025: a
pitch is either explicitly correct or wrong; proximity is not a valid
octave-selection strategy. Any remaining reference to `place_near` in
spec or code is a bug to be fixed.

---

## Tests

### `test_parse_key_major`
Assert `parse_key("C") == (0, "major")`.

### `test_parse_key_minor`
Assert `parse_key("Am") == (9, "minor")`.

### `test_parse_key_sharp`
Assert `parse_key("F#m") == (6, "minor")`.

### `test_degree_to_pitch_class_major`
Assert `degree_to_pitch_class(degree=5, key="C", raise_degree_7=False) == 7` (G).

### `test_degree_to_pitch_class_leading_tone_sharpened`
Assert `degree_to_pitch_class(degree=7, key="Am", raise_degree_7=True) == 8` (G#).

### `test_degree_to_pitch_class_no_default`
Assert that calling `degree_to_pitch_class(degree=7, key="Am")` without
`raise_degree_7` raises `TypeError` (parameter has no default).

### `test_daom_c_major_all_degrees`
For key="C", octave=4, raise_degree_7=False:
assert results are [60, 62, 64, 65, 67, 69, 71] for degrees 1–7.

### `test_daom_g_major_degree_7`
Assert `degree_and_octave_to_midi(degree=7, octave=4, key="G", raise_degree_7=False) == 66` (F#4).

### `test_daom_a_minor_degree_7_natural`
Assert `degree_and_octave_to_midi(degree=7, octave=4, key="Am", raise_degree_7=False) == 67` (G4).

### `test_daom_a_minor_degree_7_sharpened`
Assert `degree_and_octave_to_midi(degree=7, octave=4, key="Am", raise_degree_7=True) == 68` (G#4).

### `test_daom_major_raise_degree_7_no_effect`
Assert `degree_and_octave_to_midi(degree=7, octave=4, key="C", raise_degree_7=True) == 71` (B4).
In major, raise_degree_7=True is a no-op; the result equals the non-sharpened value.

### `test_daom_octave_minus_one`
Assert `degree_and_octave_to_midi(degree=1, octave=-1, key="C", raise_degree_7=False) == 0` (C-1).

### `test_daom_octave_nine_c`
Assert `degree_and_octave_to_midi(degree=1, octave=9, key="C", raise_degree_7=False) == 120` (C9).

### `test_daom_rejects_degree_zero`
Assert `degree_and_octave_to_midi(degree=0, octave=4, key="C", raise_degree_7=False)`
raises `AssertionError` with a message containing "0-based".

### `test_daom_rejects_degree_eight`
Assert `degree_and_octave_to_midi(degree=8, octave=4, key="C", raise_degree_7=False)`
raises `AssertionError`.

### `test_daom_rejects_degree_negative`
Assert `degree_and_octave_to_midi(degree=-1, octave=4, key="C", raise_degree_7=False)`
raises `AssertionError`.

### `test_daom_rejects_degree_float`
Assert `degree_and_octave_to_midi(degree=1.0, octave=4, key="C", raise_degree_7=False)`
raises `AssertionError` (float, not int).

### `test_daom_rejects_octave_float`
Assert `degree_and_octave_to_midi(degree=1, octave=4.0, key="C", raise_degree_7=False)`
raises `AssertionError`.

### `test_daom_rejects_octave_too_low`
Assert `degree_and_octave_to_midi(degree=1, octave=-2, key="C", raise_degree_7=False)`
raises `AssertionError`.

### `test_daom_rejects_octave_too_high`
Assert `degree_and_octave_to_midi(degree=1, octave=10, key="C", raise_degree_7=False)`
raises `AssertionError`.

### `test_daom_rejects_raise_degree_7_int_zero`
Assert `degree_and_octave_to_midi(degree=7, octave=4, key="Am", raise_degree_7=0)`
raises `AssertionError` with a message containing "bool".

### `test_daom_rejects_raise_degree_7_int_one`
Assert `degree_and_octave_to_midi(degree=7, octave=4, key="Am", raise_degree_7=1)`
raises `AssertionError`.

### `test_daom_rejects_raise_degree_7_none`
Assert `degree_and_octave_to_midi(degree=7, octave=4, key="Am", raise_degree_7=None)`
raises `AssertionError`.

### `test_daom_rejects_empty_key`
Assert `degree_and_octave_to_midi(degree=1, octave=4, key="", raise_degree_7=False)`
raises `AssertionError`.

### `test_daom_rejects_invalid_key`
Assert `degree_and_octave_to_midi(degree=1, octave=4, key="X", raise_degree_7=False)`
raises `AssertionError` (from `parse_key` inside `degree_to_pitch_class`).

### `test_daom_postcondition_out_of_range`
Assert `degree_and_octave_to_midi(degree=7, octave=9, key="B", raise_degree_7=False)`
raises `AssertionError` with a message containing "out of range".
(B9 would be MIDI 131; postcondition fires.)

### `test_daom_deterministic`
Call `degree_and_octave_to_midi(degree=3, octave=4, key="Am", raise_degree_7=False)`
twice and assert both results are identical.

### `test_daom_all_keys_degree_1_octave_4`
For every key in the standard sérenda key set (C, G, D, A, E, B, F#, F, Bb,
Eb, Ab, Db, Am, Em, Bm, F#m, C#m, Dm, Gm, Cm, Fm, Bbm): assert
`degree_and_octave_to_midi(degree=1, octave=4, key=key, raise_degree_7=False)`
returns a value in [60, 71] (tonic of each key in octave 4).

### `test_bar_onset_bar_one`
Assert `bar_onset(1, Fraction(1)) == Fraction(0)`.

### `test_bar_onset_bar_three`
Assert `bar_onset(3, Fraction(1)) == Fraction(2)`.

### `test_beats_per_bar_four_four`
Assert `beats_per_bar(Fraction(1)) == Fraction(4)`.

### `test_beats_per_bar_three_four`
Assert `beats_per_bar(Fraction(3, 4)) == Fraction(3)`.

### `test_is_valid_duration_crotchet`
Assert `is_valid_duration(Fraction(1, 4)) is True`.

### `test_is_valid_duration_invalid`
Assert `is_valid_duration(Fraction(1, 6)) is False`.

### `test_assert_valid_duration_raises`
Assert `assert_valid_duration(Fraction(1, 6))` raises `AssertionError`.

### `test_valid_durations_all_positive`
Assert all members of `VALID_DURATIONS` are `> Fraction(0)`.
