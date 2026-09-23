"""Literal notes for the checker's open-string pedal P1 (`checker.repetition_pedal`, D019) and the
repeat-run law's chord reading (`checker.piece_checker_repeat_runs`): `docs/Tier3_Design/violin_prelude.md`
S11.8, V1 build step 3.

THE BACH WINDOWS are public-domain notes, transcribed ONCE from `corpus/canonical.db` (read-only) by the
design's own reading: every sounding note of the preferred movement merged into ONE line, each onset's
duration the merged inter-onset interval, a co-onset group one chord (the study's `dline.one_line`). The
tests never read the DB -- the notes are literal here, and a window's bar 1 is its first bar. The
transcription is guarded: `passage` refuses a bar whose durations do not fill it. The windows are the ones
the design's fixture script measured (`designer_r1/fixtures_v3.py`, 21 of 21): its `window(b0, b1)` keeps
bars b0 THROUGH b1, one bar more than S11.8's labels first said ("1006/1 13-30" is bars 13-31, "1007/1
31-33" is 31-34; S11.8's table now carries the measured windows, decision (iii) of S11.13), and the names
here give the bars actually held.

THE TOKEN FORMAT: one token per onset; pitches (MIDI) joined by `+` are a chord; a sixteenth unless the
token ends `/a:b`, the duration Fraction(a, b); bars separated by `|`. Onsets are accumulated (L028).

NOT collected (no `_test` suffix).
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from common.domain import Note
from theory.metre import bar_length

_SIXTEENTH: Fraction = Fraction(1, 16)
THREE_FOUR: tuple[int, int] = (3, 4)
FOUR_FOUR: tuple[int, int] = (4, 4)

# BWV 1006/1 (violin), bars 13-31: the open-E5 pedal of bars 16-28, a walker stepping under it.
BWV1006_1_BARS_13_31 = (
    "80 76 76 76 75 76 76 76 78 76 75 76 | 76 76 80 76 78 76 80 76 81 76 78 76 | "
    "80 76 76 76 75 76 76 76 78 76 75 76 | 76 76 80 76 78 76 80 76 81 76 78 76 | "
    "80 76 80 76 80 76 80 76 80 76 80 76 | 80 76 80 75 80 76 80 75 80 76 80 75 | "
    "80 76 80 74 80 76 80 74 80 76 80 74 | 81 76 81 73 81 76 81 73 81 76 81 73 | "
    "81 76 81 71 81 76 81 71 81 76 81 71 | 80 76 80 71 80 76 80 71 80 76 80 71 | "
    "80 76 80 69 80 76 80 69 80 76 80 69 | 78 76 78 69 78 76 78 69 78 76 78 69 | "
    "78 76 78 68 78 76 78 68 78 76 78 68 | 76 76 76 68 76 76 76 68 76 76 76 68 | "
    "76 76 76 66 76 76 76 66 76 76 76 66 | 75 76 75 66 75 76 75 66 75 76 75 66 | "
    "64 66 64 66 68 71 64 66 68 71 64 66 | 68 69 68 69 71 76 68 69 71 76 68 69 | "
    "71 73 71 73 74 80 71 73 74 80 71 73")
# BWV 1006/1 (violin), bars 60-83: the same device on the open A4 (bars 66-78).
BWV1006_1_BARS_60_83 = (
    "69 81 80 78 76 69 78 69 76 69 74 69 | 73 76 71 76 73 76 74 76 73 76 71 76 | "
    "69 81 80 78 76 69 78 69 76 69 74 69 | 73 69 69 69 68 69 69 69 71 69 68 69 | "
    "69 69 73 69 71 69 73 69 74 69 71 69 | 73 69 69 69 68 69 69 69 71 69 68 69 | "
    "69 69 73 69 71 69 73 69 74 69 71 69 | 73 69 73 69 73 69 73 69 73 69 73 69 | "
    "73 69 73 68 73 69 73 68 73 69 73 68 | 73 69 73 67 73 69 73 67 73 69 73 67 | "
    "74 69 74 66 74 69 74 66 74 69 74 66 | 74 69 74 64 74 69 74 64 74 69 74 64 | "
    "73 69 73 64 73 69 73 64 73 69 73 64 | 73 69 73 62 73 69 73 62 73 69 73 62 | "
    "71 69 71 62 71 69 71 62 71 69 71 62 | 71 69 71 61 71 69 71 61 71 69 71 61 | "
    "69 69 69 61 69 69 69 61 69 69 69 61 | 69 69 69 59 69 69 69 59 69 69 69 59 | "
    "68 69 68 59 68 69 68 59 68 69 68 59 | 57 59 57 59 61 64 57 59 61 64 57 59 | "
    "61 62 61 62 64 69 61 62 64 69 61 62 | 64 66 64 66 67 73 64 66 67 73 64 66 | "
    "67 76 73 74 76 73 70 71 73 70 66 64 | 62 61 59 61 62 66 59 61 62 66 59 61")
# BWV 1006/1 (violin), bars 3-13: no literal run at all -- it must stay clean with and without P1.
BWV1006_1_BARS_3_13 = (
    "64 71 66 71 68 71 69 71 68 71 66 71 | 64 76 75 73 71 76 75 73 71 69 68 66 | "
    "64 71 66 71 68 71 69 71 68 71 66 71 | 64 76 75 73 71 76 75 73 71 69 68 66 | "
    "64 66 68 69 71 73 75 76 78 80 81 78 | 80 83 76 78 80 81 83 85 87 88 85 87 | "
    "88 83 81 83 80 83 81 83 80 83 78 83 | 76 88 87 85 83 76 85 76 83 76 81 76 | "
    "80 83 78 83 80 83 81 83 80 83 78 83 | 76 88 87 85 83 76 85 76 83 76 81 76 | "
    "80 76 76 76 75 76 76 76 78 76 75 76")
# BWV 1006/1 (violin), bars 92-93: bar 92's sixteenths 3-6 are R6's stopped cell.
BWV1006_1_BARS_92_93 = (
    "80 81 80 81 83 86 80 81 83 86 80 81 | 83 86 83 80 77 83 80 77 73 83 81 80")
# BWV 1005/4 (violin), bars 33-38: the open E5 is a figure MEMBER, not a pedal (R5, refused).
BWV1005_4_BARS_33_38 = (
    "62 73 71 73 74 73 71 73 79 73 71 73 | 62 73 79 73 76 79 73 79 69 79 73 79 | "
    "62 74 79 76 78 74 79 76 78 74 79 76 | 78 76 74 76 78 79 81 83 84 83 84 81 | "
    "74 84 82 81 74 82 81 79 74 86 84 82 | 81 78 76 74 84 78 76 74 81 79 78 76")
# BWV 1005/4 (violin), bars 97-106 -- restated verbatim at bars 157-166: both stay clean.
BWV1005_4_BARS_97_106 = (
    "61 69 68 69 71 69 68 69 76 69 68 69 | 61 69 76 69 77 69 79 69 77 69 76 69 | "
    "62 69 68 69 71 69 68 69 77 69 68 69 | 62 69 77 69 62 69 61 69 62 69 59 69 | "
    "61 69 68 69 71 69 68 69 76 69 68 69 | 61 69 76 69 77 69 79 69 77 69 76 69 | "
    "62 69 68 69 71 69 68 69 77 69 68 69 | 62 69 77 69 62 69 64 69 65 69 62 69 | "
    "67 69 70 72 74/1:8 82/1:8 65 64 65 62 | 64 67 69 71 72 74 76 77 79 81 82 79")
BWV1005_4_BARS_157_166 = BWV1005_4_BARS_97_106
# BWV 1007/1 (cello, 4/4), bars 31-34: the open-A3 bariolage over the dominant. Bar 31's first beat
# does not carry the A3, so the pedal's third WHOLE bar is bar 34: a window ending at bar 33 shows two.
BWV1007_1_BARS_31_34 = (
    "45 55 54 52 54 57 50 57 52 57 54 57 55 57 52 57 | 54 57 50 57 55 57 52 57 54 57 50 57 55 57 52 57 | "
    "54 57 50 57 52 57 54 57 55 57 57 57 59 57 50 57 | 57 57 59 57 60 57 50 57 59 57 60 57 62 57 59 57")
# BWV 1009/1 (cello), bars 45-48: the open-G2 pedal struck on every beat.
BWV1009_1_BARS_45_48 = (
    "43 59 65 59 43 59 65 59 43 59 65 59 | 43 60 64 60 43 60 64 60 43 60 64 60 | "
    "43 60 62 60 43 59 62 59 43 57 62 57 | 43 59 62 59 43 59 67 59 43 59 62 59")
# BWV 1008/1 (cello), bars 57-62: bars 59-62 are four chords over the STOPPED A2.
BWV1008_1_BARS_57_62 = (
    "41 45 50 53 57 50 53 57 62 58 60 57 | 43 50 55 57 58 55 54 55 63 55 62 55 | "
    "45+55+61/3:4 | 45+53+62/3:4 | "
    "45+52+62/3:4 | 45+52+61/3:4")
# OUR OWN cello, seed 1001 before eca790f6e, bars 55-64 (R4, refused): the A2-G2 wobble on the open G2.
CELLO_SEED_1001_BARS_55_64 = (
    "43 47 55 48 43 48 53 45 43 47 55 47 | 43 45 55 52 47 52 47 48 45 47 48 45 | "
    "43 47 50 47 50 47 48 50 52 48 47 50 | 43 50 47 48 43 48 45 48 53 47 55 50 | "
    "43 47 45 48 45 43 45 43 43 45 45 43 | 45 43 45 43 45 43 45 43 45 43 45 43 | "
    "45 43 50 45 48 52 43 45 45 43 57 55 | 53 55 57 52 53 55 53 57 64 60 59 55 | "
    "45 48 57 53 48 53 57 53 55 57 55 57 | 57 55 50 53 50 55 59 57 50 59 57 62")


def passage(*, text: str, metre: tuple[int, int]) -> list[Note]:
    """The notes of a token string (module docstring), bar 1 at onset 0, all in voice 0."""
    length: Fraction = bar_length(metre=metre)
    notes: list[Note] = []
    onset: Fraction = Fraction(0)
    for number, bar in enumerate(text.split("|"), start=1):
        start: Fraction = onset
        for token in bar.split():
            pitches, _slash, span = token.partition("/")
            numerator, _colon, denominator = span.partition(":")
            duration: Fraction = Fraction(int(numerator), int(denominator)) if span else _SIXTEENTH
            notes.extend(Note(pitch=int(pitch), onset=onset, duration=duration, voice=0, degree=1)
                         for pitch in pitches.split("+"))
            onset += duration
        assert onset - start == length, (
            f"bar {number} of a fixture spans {onset - start}, not the {length} of {metre} -- the "
            f"transcription dropped or added a note")
    return notes


def seated(*, bars: list[list[int]]) -> list[Note]:
    """Sixteenths in 3/4, one list of pitches per bar -- a synthetic V1 cycle."""
    text: str = " | ".join(" ".join(str(pitch) for pitch in bar) for bar in bars)
    return passage(text=text, metre=THREE_FOUR)


def shifted(*, notes: list[Note], semitones: int) -> list[Note]:
    """The same notes moved by `semitones` (R1 up a semitone, R2c down a fifth)."""
    return [replace(note, pitch=note.pitch + semitones) for note in notes]


def bar_held(*, notes: list[Note], metre: tuple[int, int], bar: int, extra: int) -> list[Note]:
    """`notes` with bar `bar` (1-based) sounded `extra` more times in place, the rest moved later (R3)."""
    length: Fraction = bar_length(metre=metre)
    copied: list[Note] = [note for note in notes if note.onset // length == bar - 1]
    before: list[Note] = [note for note in notes if note.onset // length < bar]
    after: list[Note] = [replace(note, onset=note.onset + extra * length)
                         for note in notes if note.onset // length >= bar]
    held: list[Note] = [replace(note, onset=note.onset + copy * length)
                        for copy in range(1, extra + 1) for note in copied]
    return sorted(before + held + after, key=lambda note: note.onset)


def cell_restated(*, cell: list[Note], copies: int) -> list[Note]:
    """`cell`'s pitches and durations stated `copies` times back to back from onset 0 (R6)."""
    notes: list[Note] = []
    onset: Fraction = Fraction(0)
    for _copy in range(copies):
        for note in cell:
            notes.append(replace(note, onset=onset))
            onset += note.duration
    return notes


# V1's own cycles (violin_prelude.md S11.4): W the walker, P the pin, O the other rank.
def pedal_bar(*, walker: int, pin: int, other: int) -> list[int]:
    """One bar of the PEDAL cycle (W P O P) x3."""
    return [walker, pin, other, pin] * 3


def held_bar(*, walker: int, pin: int, other: int) -> list[int]:
    """One bar of the stopped HELD cycle (W P O P)(O P W P)(W P O P)."""
    return [walker, pin, other, pin, other, pin, walker, pin, walker, pin, other, pin]


def fall_bar(*, bass: int, inner: int, upper: int, top: int) -> list[int]:
    """One bar of the `fall` cycle (bass top upper inner)(top upper inner upper)(top inner upper inner)."""
    return [bass, top, upper, inner, top, upper, inner, upper, top, inner, upper, inner]
