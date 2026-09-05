"""Tests for the closing-window builder (tools/bach_finals_window).

#0347: `vNoteStrict.Duration` is an inter-onset interval and is NULL wherever `durationDoubt` is
set. The miner filtered those notes out, which did not shorten them -- it DELETED them, and in
BWV 528 / 1000 / 543 that deleted the entire final chord. A doubtful note now takes its gate, and a
voice sounding at the window's last attack is held to the window end.

Every property ships with the case it must REJECT: a hold that holds everything would sustain a
voice that genuinely dropped out, which the >=3-voice draw depends on not happening.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from bach_finals_window import actuated_window, sounding_rows

_PPQ: int = 480
_WHOLE: int = _PPQ * 4


def _row(actuator, offset, duration, midi, gate_whole=None):
    """A vNoteStrict row; `duration=None` is durationDoubt, so the gate carries the length."""
    onset_tick = int(offset * _WHOLE)
    release = onset_tick + int((gate_whole if gate_whole is not None else 0) * _WHOLE)
    return (actuator, offset, duration, midi, onset_tick, release, _PPQ)


def check_a_doubtful_final_chord_note_is_restored() -> None:
    """#0347's root: a doubtful note still sounding at the movement's last onset is KEPT, with a
    NOTATIONAL length (a bar), never its off-grid gate."""
    rows = [_row(1, 0.0, 1.0, 72), _row(2, 1.0, None, 60, gate_whole=0.13)]
    assert sounding_rows(rows, 1.0) == [(1, 0.0, 1.0, 72), (2, 1.0, 1.0, 60)]


def check_a_doubtful_note_away_from_the_close_stays_excluded() -> None:
    """The must-reject for the rescue: a doubtful note that has stopped sounding well before the
    final onset is NOT re-admitted -- its IOI is truncated, not undefined, and that is a different
    question from this finding's."""
    rows = [_row(1, 0.0, None, 50, gate_whole=0.1), _row(1, 3.0, 1.0, 72)]
    assert sounding_rows(rows, 1.0) == [(1, 3.0, 1.0, 72)]


def check_no_gate_derived_duration_is_ever_stored() -> None:
    """A gate is a release time, not notation. Storing one puts an off-grid duration into the
    window that is_dyadic then rejects (measured: it cost 305 of 537 gestures)."""
    rows = [_row(1, 0.0, 1.0, 72), _row(2, 1.0, None, 60, gate_whole=0.1328125)]
    assert all(d in (1.0,) for _a, _o, d, _m in sounding_rows(rows, 1.0))


def check_a_note_with_neither_duration_nor_release_throws() -> None:
    """The must-reject: an unknowable length is a corpus-build error, never a swallowed default."""
    rows = [(1, 0.0, None, 60, None, None, _PPQ)]
    try:
        sounding_rows(rows, 1.0)
    except AssertionError as exc:
        assert "cannot be placed at all" in str(exc), exc
        return
    assert False, "a note with no Duration and no release_tick must throw"


def check_the_final_chord_is_held_to_the_window_end() -> None:
    """Three voices attacking the last chord with short MIDI gates all reach the window end."""
    # 4/4, so bar_whole = 1.0 and the window is 2.0 whole notes; the last chord gates a 16th.
    rows = [(v, 0.0, 1.0, p) for v, p in ((1, 72), (2, 60), (3, 48))]
    rows += [(v, 1.0, 0.0625, p) for v, p in ((1, 72), (2, 64), (3, 48))]
    out = actuated_window(rows, 1.0)
    # onsets are normalised into the window, so read the last attack off the output
    last_attack = max(o for _a, o, _d, _m in out)
    span = 2.0                                                  # 2 bars of 4/4
    last = {a: (o, d, m) for a, o, d, m in out if o == last_attack}
    assert set(last) == {1, 2, 3}, last
    assert all(o + d == span for o, d, _m in last.values()), last


def check_a_voice_that_dropped_out_is_NOT_held() -> None:
    """The must-reject for the hold: voice 3 stops halfway and must stay silent through the close --
    the >=3-voice draw relies on a rested voice reading as rested."""
    rows = [(1, 0.0, 1.0, 72), (1, 1.0, 1.0, 72),
            (2, 0.0, 1.0, 60), (2, 1.0, 1.0, 60),
            (3, 0.0, 0.5, 48)]                     # drops out before the last attack
    out = actuated_window(rows, 1.0)
    voice3 = [(o, d, m) for a, o, d, m in out if a == 3]
    assert voice3 == [(0.0, 0.5, 48)], voice3      # untouched, NOT extended to 2.0


def check_the_window_is_exactly_two_bars() -> None:
    """Notes sustaining in from before the window are clipped to its start."""
    rows = [(1, 0.0, 4.0, 72), (1, 3.0, 1.0, 74), (2, 0.0, 4.0, 48)]
    out = actuated_window(rows, 1.0)
    assert all(o >= 0.0 for _a, o, _d, _m in out)
    assert max(o + d for _a, o, d, _m in out) == 2.0, out
