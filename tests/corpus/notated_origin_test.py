"""A movement is anchored on its NOTATED start, not its first sounding note (#0225).

`canonical_quantise._origin` was `MIN(onset_tick)`, which is the notated downbeat only where
a movement opens on the beat with no rest. On an upbeat, a leading rest, or a window boundary
inside a combined file it rotated every bar and beat in the movement -- silently -- so a note
notated on beat 2 was stored as beat 1. Measured over the 3/4 sarabandes and menuets, 6 of 59
movements start off the bar line, by a whole number of beats or a clean fraction of one: an
upbeat, not noise.

Every check here compares the notated anchor against what the FIRST-ONSET anchor would have
given, and asserts they differ where the finding says they must. That comparison IS the reject
fixture: against the old code `notated_origin` did not exist and the anchor was the first
onset, so each of these fails.

Pure -- `notated_origin` takes rows and returns a tick, no DB.
"""
from __future__ import annotations

import pytest

from corpus.tools.canonical.midi_load.load_rows import TimeSigRow
from corpus.tools.canonical.plan_metre import notated_origin

_PPQ = 480
_BAR_3_4 = 3 * _PPQ          # 1440 ticks
_BAR_4_4 = 4 * _PPQ          # 1920 ticks


def _sig(at_tick: int, num: int, den: int) -> TimeSigRow:
    return TimeSigRow(number=0, seq=0, at_tick=at_tick, num=num, den=den)


def check_a_movement_opening_on_the_downbeat_is_unaffected() -> None:
    """The case the old anchor got right must stay right, or the fix is a regression
    everywhere it was not a bug."""
    sigs = (_sig(0, 3, 4),)
    assert notated_origin(time_sigs=sigs, tick_lo=0, ppq=_PPQ) == 0
    assert notated_origin(time_sigs=sigs, tick_lo=_BAR_3_4, ppq=_PPQ) == _BAR_3_4


def check_an_upbeat_reports_the_notated_bar_line_not_the_first_note() -> None:
    """REJECT FIXTURE. The movement's window opens mid-bar (the pickup). The old anchor
    returned the first onset and called it bar 1 beat 1; the notated anchor returns the bar
    line BEFORE it, so the upbeat keeps its real beat."""
    first_onset = _BAR_3_4 + 2 * _PPQ            # one bar in, then two beats: beat 3
    origin = notated_origin(time_sigs=(_sig(0, 3, 4),), tick_lo=first_onset, ppq=_PPQ)
    assert origin == _BAR_3_4, origin
    assert origin != first_onset, (
        "the notated origin equals the first onset, so this fixture cannot distinguish the "
        "two anchors and proves nothing")
    # The rotation the old anchor introduced, in beats: exactly the upbeat's own offset.
    assert (first_onset - origin) / _PPQ == 2.0


def check_a_leading_rest_numbers_bar_one_from_the_rest() -> None:
    """REJECT FIXTURE, the finding's second. A movement whose first sound is a bar and a half
    in still begins at its own bar line -- silence is notated too."""
    first_onset = _BAR_4_4 + _BAR_4_4 // 2
    origin = notated_origin(time_sigs=(_sig(0, 4, 4),), tick_lo=first_onset, ppq=_PPQ)
    assert origin == _BAR_4_4, origin
    assert origin != first_onset


def check_a_numerator_one_anacrusis_counts_as_its_own_short_bar() -> None:
    """The reason this reads the UNFILTERED signature stream. #0220 keeps a numerator-1
    signature out of `tMovement` because an anacrusis is not a metre -- but it IS a bar, and
    counting it is exactly what puts the next bar line on the real downbeat."""
    sigs = (_sig(0, 1, 4), _sig(_PPQ, 3, 4))     # one crotchet pickup, then 3/4
    assert notated_origin(time_sigs=sigs, tick_lo=_PPQ + 600, ppq=_PPQ) == _PPQ


def check_a_metre_change_moves_the_bar_lines_with_it() -> None:
    """Bar lines follow the metre in force, so a change mid-file shifts every later one. A
    single-bar_len walk would drift from here on."""
    sigs = (_sig(0, 4, 4), _sig(_BAR_4_4, 3, 4))
    # one 4/4 bar, then 3/4 bars: the next lines are 1920, 3360, 4800
    assert notated_origin(time_sigs=sigs, tick_lo=_BAR_4_4, ppq=_PPQ) == _BAR_4_4
    assert notated_origin(time_sigs=sigs, tick_lo=3400, ppq=_PPQ) == 3360


def check_a_window_with_no_signature_in_force_anchors_on_itself() -> None:
    """No metre means no bar lines to align to -- and bar/beat are withheld for such a
    movement anyway, so inventing an origin would be the (4,4) sin in another costume."""
    assert notated_origin(time_sigs=(), tick_lo=999, ppq=_PPQ) == 999
    late = (_sig(2000, 4, 4),)
    assert notated_origin(time_sigs=late, tick_lo=999, ppq=_PPQ) == 999


def check_a_metre_the_tick_grid_cannot_express_is_refused() -> None:
    """A bar that is not a whole number of ticks is a fault to report, not a rounding to
    absorb: absorbing it would put every later bar line fractionally wrong."""
    with pytest.raises(AssertionError, match="not a whole number of ticks"):
        notated_origin(time_sigs=(_sig(0, 1, 128),), tick_lo=10_000, ppq=100)
