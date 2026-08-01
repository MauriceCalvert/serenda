"""A MIDI count-in bar is not music, and the movement must not be numbered behind it (#0242).

`notated_origin` anchors on the movement's WINDOW, and for a single-movement file that window
starts at the FILE's tick 0. A sequencer that wrote a count-in bar therefore had it absorbed
into the music: 541 of 1,242 metred preferred movements were numbered a bar late, 426 of them
landing on the second bar line exactly. `music_origin` skips any whole leading bar that sounds
nothing at all.

Every check that names a REJECT FIXTURE compares `music_origin` against `notated_origin` on the
same input and asserts they differ: that comparison is what makes the fixture falsifiable,
because `notated_origin` IS the un-fixed code.

The safety property is the last check, and it is the whole reason this is not #0225 in reverse:
skipping is by WHOLE BARS, so a note's position WITHIN its bar never moves. Only the bar's
number changes. That is what keeps BWV 772's semiquaver upbeat -- and every other upbeat --
exactly where it is notated.

Pure: rows in, a tick out, no DB.
"""
from __future__ import annotations

from corpus.tools.canonical.midi_load.load_rows import TimeSigRow
from corpus.tools.canonical.plan_metre import music_origin, notated_origin

_PPQ = 480
_BAR_3_4 = 3 * _PPQ          # 1440 ticks
_BAR_4_4 = 4 * _PPQ          # 1920 ticks
_SEMIQUAVER = _PPQ // 4      # 120 ticks


def _sig(at_tick: int, num: int, den: int) -> TimeSigRow:
    return TimeSigRow(number=0, seq=0, at_tick=at_tick, num=num, den=den)


def _origins(sigs: tuple, tick_lo: int, first_onset: int | None) -> tuple[int, int]:
    """(window anchor, music anchor) for the same input -- the un-fixed and fixed answers."""
    return (notated_origin(time_sigs=sigs, tick_lo=tick_lo, ppq=_PPQ),
            music_origin(time_sigs=sigs, tick_lo=tick_lo, first_onset=first_onset, ppq=_PPQ))


def check_a_count_in_bar_is_skipped() -> None:
    """REJECT FIXTURE, and the population this finding is about: 426 movements whose first
    note lands on the SECOND bar line exactly."""
    window, music = _origins((_sig(0, 4, 4),), 0, _BAR_4_4)
    assert window == 0, "the un-fixed anchor should sit on the count-in bar"
    assert music == _BAR_4_4, music
    assert music != window, "this fixture cannot tell the two anchors apart, so it proves nothing"


def check_the_upbeat_behind_a_count_in_bar_survives_exactly() -> None:
    """BWV 772: one bar of count-in plus one semiquaver, and the semiquaver is the rest Bach
    writes. The count-in goes; the upbeat must not."""
    first = _BAR_4_4 + _SEMIQUAVER
    window, music = _origins((_sig(0, 4, 4),), 0, first)
    assert music == _BAR_4_4 and music != window
    assert first - music == _SEMIQUAVER, (
        f"the upbeat measures {first - music} ticks after the skip, not the {_SEMIQUAVER} it "
        f"is notated as -- the skip took part of the music with it")


def check_a_genuine_upbeat_with_no_count_in_is_untouched() -> None:
    """A crotchet pickup written as a leading rest inside bar 1. There is no whole empty bar,
    so nothing is skipped and the note keeps beat 4."""
    first = 3 * _PPQ
    window, music = _origins((_sig(0, 4, 4),), 0, first)
    assert music == window == 0
    assert (first - music) / _PPQ == 3.0


def check_a_movement_opening_on_the_downbeat_is_unaffected() -> None:
    """The case both anchors get right must stay right, or the fix is a regression everywhere
    it was not a bug."""
    window, music = _origins((_sig(0, 3, 4),), 0, 0)
    assert music == window == 0


def check_several_empty_leading_bars_are_all_skipped() -> None:
    """Measured: 8 movements lead by 2 bars and one by 3 -- inter-movement silence in a suite
    file, the same artefact at a different length. A rule that skipped only ONE would leave
    them a bar late, which is the defect it exists to remove."""
    _window, music = _origins((_sig(0, 3, 4),), 0, 3 * _BAR_3_4)
    assert music == 3 * _BAR_3_4, music


def check_a_window_inside_a_combined_file_skips_from_its_own_start() -> None:
    """A movement marker in a suite file, then a bar of silence before the movement sounds.
    The skip is measured from the WINDOW, never from the file."""
    tick_lo = 4 * _BAR_3_4
    _window, music = _origins((_sig(0, 3, 4),), tick_lo, tick_lo + _BAR_3_4)
    assert music == tick_lo + _BAR_3_4
    # ...and a sub-bar lead inside that window is left alone, exactly as at the file start.
    _w2, m2 = _origins((_sig(0, 3, 4),), tick_lo, tick_lo + 2 * _PPQ)
    assert m2 == tick_lo


def check_a_metre_change_moves_the_skipped_bar_with_it() -> None:
    """The skipped bar is a bar of the metre in force, not of the opening metre. One 4/4 bar,
    then 3/4: the second bar line is at 1920 and the third at 3360."""
    sigs = (_sig(0, 4, 4), _sig(_BAR_4_4, 3, 4))
    _window, music = _origins(sigs, 0, _BAR_4_4 + _BAR_3_4)
    assert music == _BAR_4_4 + _BAR_3_4, music


def check_a_window_with_no_metre_anchors_on_itself_not_on_the_note() -> None:
    """No metre means no bar lines, so there is no whole bar to skip -- and anchoring on the
    first note instead would be #0225 rebuilt. Both directions: no signature at all, and one
    that starts after the window."""
    assert music_origin(time_sigs=(), tick_lo=999, first_onset=99_999, ppq=_PPQ) == 999
    late = (_sig(2000, 4, 4),)
    assert music_origin(time_sigs=late, tick_lo=999, first_onset=99_999, ppq=_PPQ) == 999


def check_a_silent_window_falls_back_to_its_notated_bar_line() -> None:
    """No note gives nothing to skip past; the window's own bar line stands."""
    sigs = (_sig(0, 3, 4),)
    assert music_origin(time_sigs=sigs, tick_lo=_BAR_3_4 + 10,
                        first_onset=None, ppq=_PPQ) == _BAR_3_4


def check_the_position_within_the_bar_never_moves() -> None:
    """THE SAFETY PROPERTY, and why this is not #0225 in reverse.

    #0225's defect was anchoring ON the first note, which rotates the grid by an arbitrary
    fraction of a bar so a note notated on beat 2 is stored as beat 1. Skipping WHOLE bars
    cannot do that: swept across a bar's worth of onsets at every leading-bar count, the
    distance from the origin changes by whole bars only, so the beat is invariant.
    """
    sigs = (_sig(0, 3, 4),)
    for bars in range(4):
        for within in (0, _SEMIQUAVER, _PPQ, 2 * _PPQ, _BAR_3_4 - _SEMIQUAVER):
            first = bars * _BAR_3_4 + within
            window, music = _origins(sigs, 0, first)
            assert (first - music) % _BAR_3_4 == (first - window) % _BAR_3_4
            assert first - music == within, (
                f"{bars} leading bars, note at +{within}: the note now sits "
                f"{first - music} ticks into its bar instead of {within}")
