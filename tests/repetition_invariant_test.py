"""The repetition invariant (operator ruling 2026-08-14): a shape may repeat once
transposed, but the 3rd consecutive bar must change BOTH melody and rhythm.

Falsifiable: the checker MUST flag a run of >2 bars identical on either axis (rhythm
profile, or transposition-invariant contour), and MUST NOT flag a legal two-bar
transposed repeat or a bar that changes by the third.
"""

from fractions import Fraction

from checker.piece_checker import check_piece as _check_piece
from checker.repetition_invariant import (
    BarShape,
    RepetitionFault,
    contour_of,
    repetition_faults,
)
from common.domain import Note


def _bar_notes(
    *, bar: int, pitches: tuple[int, ...], dur: Fraction, voice: int = 0,
) -> list[Note]:
    """A run filling the start of `bar` (1-based) with equal-`dur` notes in `voice`."""
    base: Fraction = Fraction(bar - 1)          # bar_length = 1 whole note in 4/4
    return [
        Note(pitch=p, onset=base + i * dur, duration=dur, voice=voice, degree=1)
        for i, p in enumerate(pitches)
    ]

_16: Fraction = Fraction(1, 16)
_8: Fraction = Fraction(1, 8)
_4: Fraction = Fraction(1, 4)
_R4_16: tuple[Fraction, ...] = (_16, _16, _16, _16)


def check_contour_is_transposition_invariant() -> None:
    """A transposed line has the identical contour -- that is the whole point."""
    assert contour_of((60, 64, 67, 72)) == contour_of((67, 71, 74, 79)) == (4, 3, 5)


def check_flags_uniform_rhythm_run() -> None:
    """Three bars of the same rhythm profile, even with different melodies -> the
    measured prelude fault (82% sixteenths). Rhythm axis only."""
    shapes = {0: [
        BarShape(1, contour_of((60, 64, 67, 72)), _R4_16),
        BarShape(2, contour_of((60, 62, 64, 65)), _R4_16),
        BarShape(3, contour_of((67, 64, 60, 55)), _R4_16),
    ]}
    faults = repetition_faults(shapes)
    assert faults == [RepetitionFault(voice=0, axis="rhythm", start_bar=1, run=3)], faults


def check_flags_transposed_contour_run() -> None:
    """Three bars of the same contour (transposed repeats), even with different
    rhythms -> melody axis only."""
    c = contour_of((60, 62, 64))
    shapes = {0: [
        BarShape(1, c, (_8, _8, _8)),
        BarShape(2, c, (_16, _16, _16)),
        BarShape(3, c, (_4, _4, _4)),
    ]}
    faults = repetition_faults(shapes)
    assert faults == [RepetitionFault(voice=0, axis="melody", start_bar=1, run=3)], faults


def check_allows_two_bar_transposed_repeat() -> None:
    """B1 and one transposed repeat B1+1 are legal; B1+2 changes both axes."""
    c = contour_of((60, 64, 67))
    r = (_8, _8, _8)
    shapes = {0: [
        BarShape(1, c, r),
        BarShape(2, c, r),                                   # transposed/literal repeat: allowed
        BarShape(3, contour_of((60, 62, 60)), (_4, _4, _4)),  # both melody and rhythm change
    ]}
    assert repetition_faults(shapes) == []


def check_a_change_on_only_one_axis_still_breaks_that_axis_run() -> None:
    """If the 3rd bar keeps the rhythm but changes melody, the rhythm run still
    flags -- 'change melody AND rhythm' means neither axis may be constant over 3."""
    shapes = {0: [
        BarShape(1, contour_of((60, 62, 64, 65)), _R4_16),
        BarShape(2, contour_of((60, 62, 64, 65)), _R4_16),
        BarShape(3, contour_of((72, 70, 68, 67)), _R4_16),   # melody changed, rhythm did NOT
    ]}
    faults = repetition_faults(shapes)
    assert faults == [RepetitionFault(voice=0, axis="rhythm", start_bar=1, run=3)], faults


def check_different_note_count_breaks_the_run() -> None:
    """A bar with a different number of notes has different-length tuples, so it can
    never match -- a genuine change breaks the run."""
    shapes = {0: [
        BarShape(1, contour_of((60, 62, 64, 65)), _R4_16),
        BarShape(2, contour_of((60, 62, 64, 65)), _R4_16),
        BarShape(3, contour_of((60, 62, 64)), (_16, _16, _16)),   # 3 notes, not 4
    ]}
    assert repetition_faults(shapes) == []


def check_voices_are_independent() -> None:
    """A run in one voice does not implicate the other."""
    shapes = {
        0: [BarShape(1, (3,), (_8, _8)), BarShape(2, (3,), (_8, _8))],   # 2 bars: legal
        1: [BarShape(1, (2,), _R4_16), BarShape(2, (5,), _R4_16),
            BarShape(3, (-3,), _R4_16)],                                 # rhythm run of 3
    }
    faults = repetition_faults(shapes)
    assert faults == [RepetitionFault(voice=1, axis="rhythm", start_bar=1, run=3)], faults


def check_reports_the_whole_run_length() -> None:
    """A ten-bar unbroken sixteenth stream is one fault naming the full run."""
    shapes = {0: [BarShape(b, contour_of((60, 62, 64, 65)), _R4_16) for b in range(1, 11)]}
    faults = repetition_faults(shapes)
    # melody is also constant here, so both axes flag; each names run=10 from bar 1.
    assert {(f.axis, f.run, f.start_bar) for f in faults} == {
        ("rhythm", 10, 1), ("melody", 10, 1),
    }, faults


# --- integration: the check is wired into check_piece as a non-gating WARNING ---


def check_piece_spares_idiomatic_uniform_rhythm() -> None:
    """Three bars of one rhythm but DIFFERENT contours -> no warning. Uniform rhythm
    under a moving contour is Bach's defining prelude technique (calibration 2026-08-14);
    the rhythm axis is corpus-refuted and excluded from the live check."""
    notes = (
        _bar_notes(bar=1, pitches=(60, 64, 67, 72), dur=_16)
        + _bar_notes(bar=2, pitches=(60, 62, 64, 65), dur=_16)
        + _bar_notes(bar=3, pitches=(67, 64, 60, 55), dur=_16)
    )
    faults = _check_piece(notes=notes, metre=(4, 4))
    assert [f for f in faults if f.kind == "bar_shape_repeat"] == [], faults


def check_piece_flags_repeated_lead_contour_as_a_warning() -> None:
    """Three bars of the same contour (transposed) in the lead -> exactly one warning."""
    notes = (
        _bar_notes(bar=1, pitches=(60, 64, 67, 72), dur=_16)
        + _bar_notes(bar=2, pitches=(62, 66, 69, 74), dur=_16)   # transposed: same contour
        + _bar_notes(bar=3, pitches=(64, 68, 71, 76), dur=_16)   # transposed again: run of 3
    )
    faults = _check_piece(notes=notes, metre=(4, 4))
    repeats = [f for f in faults if f.kind == "bar_shape_repeat"]
    assert len(repeats) == 1, faults
    assert repeats[0].severity == "warning", repeats[0]


def check_piece_ignores_accompaniment_contour_repetition() -> None:
    """Only the LEAD (highest mean pitch) is checked: a repeating lower arpeggio while
    the upper voice varies its contour draws no warning (BWV 846's lower voices are a
    fixed shape for 32 bars -- idiomatic)."""
    upper = (                                                    # lead: contour varies each bar
        _bar_notes(bar=1, pitches=(72, 76, 79, 84), dur=_16, voice=0)
        + _bar_notes(bar=2, pitches=(72, 74, 76, 77), dur=_16, voice=0)
        + _bar_notes(bar=3, pitches=(79, 76, 72, 67), dur=_16, voice=0)
    )
    lower = (                                                    # accompaniment: same contour x3
        _bar_notes(bar=1, pitches=(48, 52, 55), dur=_16, voice=1)
        + _bar_notes(bar=2, pitches=(50, 54, 57), dur=_16, voice=1)
        + _bar_notes(bar=3, pitches=(52, 56, 59), dur=_16, voice=1)
    )
    faults = _check_piece(notes=upper + lower, metre=(4, 4))
    assert [f for f in faults if f.kind == "bar_shape_repeat"] == [], faults


def check_piece_spares_a_varied_lead() -> None:
    """A two-bar transposed repeat then a contour change in the lead -> no warning."""
    notes = (
        _bar_notes(bar=1, pitches=(60, 64, 67, 72), dur=_16)
        + _bar_notes(bar=2, pitches=(62, 66, 69, 74), dur=_16)   # transposed repeat: legal
        + _bar_notes(bar=3, pitches=(60, 62, 60), dur=_8)        # contour changes
    )
    faults = _check_piece(notes=notes, metre=(4, 4))
    assert [f for f in faults if f.kind == "bar_shape_repeat"] == []
