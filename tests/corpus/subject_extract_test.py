"""Falsifiable tests for the bass extractor (corpus.tools.subject_extract.bass_track).

The bass is a DISTINCT low part, not a cross-texture envelope -- so the rejects are the point:
a single-track source has no bass to keep (empty), and a soprano-only onset must never pull a
high note into the bass. The fixtures below pin the lowest-median-track selection (independent
of track name/order), the bass-chord collapse to its bottom, and the subject-bar window.
"""
from __future__ import annotations

from fractions import Fraction

from corpus.tools.bass_extract import bass_track
from corpus.tools.subject_extract import ParsedNote, top_line

Q = Fraction(1, 4)
E = Fraction(1, 8)


def _n(off: str | Fraction, midi: int, dur: Fraction, bar: int, track: str) -> ParsedNote:
    return (Fraction(off), midi, dur, bar, track)


def check_single_track_source_has_no_bass() -> None:
    notes = [_n(0, 60, E, 1, "A"), _n(E, 62, E, 1, "A"), _n(Q, 64, E, 1, "A")]
    assert bass_track(notes, frozenset({1})) == [], "one track = no distinct bass part"


def check_bass_is_the_lowest_median_track_not_a_named_one() -> None:
    # track "A" is the SOPRANO (high) and "Z" is the BASS (low): selection is by pitch, so a
    # name/order tie-break would pick "A" and fail.
    notes = [
        _n(0, 72, E, 1, "A"), _n(E, 74, E, 1, "A"), _n(Q, 76, E, 1, "A"),
        _n(0, 48, Q, 1, "Z"), _n(Q, 50, Q, 1, "Z"),
    ]
    bass = bass_track(notes, frozenset({1}))
    assert [m for _, m, _, _ in bass] == [48, 50], "bass reads the lowest-median track"


def check_a_bass_chord_collapses_to_its_bottom_note() -> None:
    notes = [
        _n(0, 72, E, 1, "A"),
        _n(0, 55, Q, 1, "B"), _n(0, 48, Q, 1, "B"),   # a bass-track chord at onset 0
        _n(Q, 50, Q, 1, "B"),
    ]
    bass = bass_track(notes, frozenset({1}))
    assert [m for _, m, _, _ in bass] == [48, 50], "the bass keeps the bottom of its chord"


def check_bass_is_windowed_to_the_subject_bars() -> None:
    notes = [
        _n(0, 72, E, 1, "A"),
        _n(0, 48, Q, 1, "B"), _n(1, 45, Q, 2, "B"),   # the bar-2 bass note is outside the subject
    ]
    bass = bass_track(notes, frozenset({1}))
    assert [b[3] for b in bass] == [1], "only the subject's bars are kept"


def check_top_line_ignores_the_bass_track() -> None:
    notes = [_n(0, 72, E, 1, "A"), _n(0, 48, Q, 1, "B")]
    top = top_line(notes)
    assert [m for _, m, _, _ in top] == [72], "the soprano is the highest at each attack"
