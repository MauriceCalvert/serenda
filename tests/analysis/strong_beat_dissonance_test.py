"""Falsifiable checks for the strong-beat dissonance census (#0511).

The census exists to answer one question -- does Bach's own two-voice writing treat the
strong-beat dissonances that `subject_dcp_stretto._check_verdict` refuses outright -- so it
has to agree with `checker.piece_checker_dissonance._justified_index` about what a treatment
IS, and the cases it must call UNJUSTIFIED are the point. A sustained dissonance that rises,
leaps or holds is not a suspension; an attacked one that neither falls by step nor passes
between two steps is not justified at all; and nothing with a non-contiguous successor is
justified, however it moves. Getting any of those wrong would manufacture the evidence the
finding rests on.

An OPEN beat (either voice silent) stays out of both the consonant and the dissonant count,
or a resting piece reads as consonant; and a share with a zero denominator is None, never
0.0, so a work with no dissonance is left out of a pooled envelope by name rather than
dragging it to zero.
"""
from __future__ import annotations

from fractions import Fraction

from analysis.harmony.strong_beat_dissonance import (
    APPOGGIATURA, DISSONANT_CLASSES, PASSING, SUSPENSION, TREATMENTS, UNJUSTIFIED,
    census, note_at, shares, treatment)

_T: Fraction = Fraction(1, 2)          # the strong beat under test (4/4 beat 3)
_STRONG: tuple[Fraction, ...] = (_T,)
_HALF: Fraction = Fraction(1, 2)
_QUARTER: Fraction = Fraction(1, 4)
_PEDAL: list[tuple[Fraction, Fraction, int]] = [(Fraction(0), Fraction(1), 60)]


def _sustained(midi: int, nxt: int) -> list[tuple[Fraction, Fraction, int]]:
    """A voice attacking *midi* a quarter BEFORE the beat, holding across it, then *nxt*."""
    return [(_QUARTER, _HALF, midi), (_QUARTER + _HALF, _QUARTER, nxt)]


def _attacked(prev: int, midi: int, nxt: int) -> list[tuple[Fraction, Fraction, int]]:
    """A voice attacking *midi* ON the beat, between contiguous *prev* and *nxt*."""
    return [(_QUARTER, _QUARTER, prev), (_T, _QUARTER, midi), (_T + _QUARTER, _QUARTER, nxt)]


def check_the_dissonant_classes_are_the_seconds_fourth_tritone_and_sevenths() -> None:
    assert DISSONANT_CLASSES == frozenset({1, 2, 5, 6, 10, 11})
    for consonance in (0, 3, 4, 7, 8, 9):
        assert consonance not in DISSONANT_CLASSES
    assert TREATMENTS[-1] == UNJUSTIFIED, "unjustified must rank last, it is the fallback"


def check_note_at_takes_the_top_of_a_double_stop() -> None:
    rows = [(Fraction(0), Fraction(1), 60), (Fraction(0), Fraction(1), 64)]
    assert note_at(rows=rows, t=_T) == (Fraction(0), Fraction(1), 64)
    assert note_at(rows=rows, t=Fraction(2)) is None


def check_a_sustain_falling_a_step_is_a_suspension() -> None:
    rows = _sustained(65, 64)
    assert treatment(rows=rows, note=rows[0], t=_T) == SUSPENSION


def check_a_sustain_that_does_not_fall_by_step_is_unjustified() -> None:
    for resolution in (67, 60, 65):          # rises, leaps down, holds
        rows = _sustained(65, resolution)
        assert treatment(rows=rows, note=rows[0], t=_T) == UNJUSTIFIED


def check_a_note_attacked_on_the_beat_and_falling_a_step_is_an_appoggiatura() -> None:
    """Attacked, not sustained -- so it is NOT the figure the stretto gate would have to
    admit, however well it resolves. The distinction is the whole finding."""
    rows = _attacked(72, 65, 64)             # leapt into, resolved down by step
    assert treatment(rows=rows, note=rows[1], t=_T) == APPOGGIATURA


def check_a_note_stepped_into_and_out_of_is_an_accented_passing_tone() -> None:
    rows = _attacked(64, 65, 67)             # step up in, step up out
    assert treatment(rows=rows, note=rows[1], t=_T) == PASSING


def check_a_note_leapt_into_and_not_resolved_down_is_unjustified() -> None:
    rows = _attacked(72, 65, 67)             # leapt in, rises out
    assert treatment(rows=rows, note=rows[1], t=_T) == UNJUSTIFIED


def check_a_non_contiguous_successor_justifies_nothing() -> None:
    gapped = [(_QUARTER, _HALF, 65), (Fraction(2), _QUARTER, 64)]
    assert treatment(rows=gapped, note=gapped[0], t=_T) == UNJUSTIFIED
    assert treatment(rows=[(_T, _QUARTER, 65)], note=(_T, _QUARTER, 65), t=_T) == UNJUSTIFIED


def check_a_beat_is_classed_by_the_better_justified_of_its_two_voices() -> None:
    """The checker clears a vertical when EITHER voice justifies it."""
    row = census(upper=_sustained(65, 64), lower=_PEDAL, strong=_STRONG)
    assert row.treatments[SUSPENSION] == 1 and row.dissonant == 1
    assert row.consonant == 0 and row.open_beats == 0


def check_a_consonance_is_neither_dissonant_nor_treated() -> None:
    row = census(upper=[(Fraction(0), Fraction(1), 64)], lower=_PEDAL, strong=_STRONG)
    assert (row.consonant, row.dissonant) == (1, 0)
    assert row.treatments == {name: 0 for name in TREATMENTS}


def check_a_beat_either_voice_rests_through_is_open_and_out_of_both_counts() -> None:
    row = census(upper=[(Fraction(0), _QUARTER, 65)], lower=_PEDAL, strong=_STRONG)
    assert (row.open_beats, row.consonant, row.dissonant) == (1, 0, 0)
    assert shares(row)["dissonant_share"] is None


def check_a_share_with_no_denominator_is_none_never_zero() -> None:
    empty = census(upper=[], lower=[], strong=())
    assert shares(empty) == {"dissonant_share": None, "justified_share": None,
                             "suspension_share": None}
    consonant_only = census(upper=[(Fraction(0), Fraction(1), 64)], lower=_PEDAL,
                            strong=_STRONG)
    assert shares(consonant_only)["dissonant_share"] == 0.0
    assert shares(consonant_only)["justified_share"] is None


def check_justified_share_counts_every_shape_but_the_refusal() -> None:
    row = census(upper=_attacked(72, 65, 67), lower=_PEDAL, strong=_STRONG)
    assert row.treatments[UNJUSTIFIED] == 1
    assert shares(row) == {"dissonant_share": 1.0, "justified_share": 0.0,
                           "suspension_share": 0.0}
