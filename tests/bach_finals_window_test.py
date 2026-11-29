"""Tests for the closing-window builder (tools/research/bach_finals_window).

#0425: the window is cut ON THE BARLINE, off the movement's own bar grid. It used to be cut back
from the last sounding note's END, which is a barline only where the music happens to stop on one
-- 596 of the 1102 candidate final movements do not, so their whole stored gesture sat at that
phase and Bach's downbeat sounded off ours.

#0525: one bar length must govern the whole window, and the metre the entry carries is the
WINDOW's, not the movement's head signature. A movement that changes metre inside its last bars is
refused, never averaged.

#0347: `vNoteStrict.Duration` is an inter-onset interval and is NULL wherever `durationDoubt` is
set. The miner filtered those notes out, which did not shorten them -- it DELETED them, and in
BWV 528 / 1000 / 543 that deleted the entire final chord. A doubtful note now takes its gate, and a
voice sounding at the window's last attack is held to the window end.

Every property ships with the case it must REJECT: a hold that holds everything would sustain a
voice that genuinely dropped out, which the >=3-voice draw depends on not happening; a cut that
takes any position would not be a barline at all.
"""

import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "research"))

from analysis.io.canonical_grid import MovementGrid
from bach_finals_window import ClosingWindow, actuated_window, closing_window, rebarred_windows, sounding_rows
from corpus.tools.canonical.quantise_rebar import build_metre_map

_PPQ: int = 480
_WHOLE: int = _PPQ * 4


def _row(actuator, offset, duration, midi, gate_whole=None):
    """A vNoteStrict row; `duration=None` is durationDoubt, so the gate carries the length."""
    onset_tick = int(offset * _WHOLE)
    release = onset_tick + int((gate_whole if gate_whole is not None else 0) * _WHOLE)
    return (actuator, offset, duration, midi, onset_tick, release, _PPQ)


def _window(start: float = 0.0, bar: float = 1.0, num: int = 4, den: int = 4) -> ClosingWindow:
    """A two-bar window starting on a barline, as `closing_window` builds one."""
    return ClosingWindow(start=start, bar=bar, bars=2, num=num, den=den)


def _grid(*changes: tuple[Fraction, int, int]) -> MovementGrid:
    """A movement grid with its origin at tick 0 and the given metre stream."""
    return MovementGrid(origin_tick=0, ppq=_PPQ, metre=build_metre_map(changes=changes))


def _tick(offset: float) -> int:
    return int(offset * _WHOLE)


# --- where the window is cut (#0425) ---------------------------------------------------------

def check_the_window_opens_on_a_barline_not_where_the_music_stops() -> None:
    """#0425's root, on BWV 990's shape: the last onset is a bass restrike at bar 12 beat 4.5. The
    window opens on bar 11's barline (10.0), NOT one bar back from that restrike (10.875)."""
    window = closing_window(grid=_grid((Fraction(0), 4, 4)), last_onset_tick=_tick(11.875))
    assert window is not None
    assert (window.start, window.end, window.span) == (10.0, 12.0, 2.0), window
    assert window.start != 10.875, "the refused anchor: one window back from the last attack"


def check_a_window_whose_metre_changes_inside_it_is_refused() -> None:
    """#0525's must-reject, on BWV 212.4's shape: a 3/4 head signature turning to 4/4 near the
    close. The last onset falls in the FIRST 4/4 bar, so the window's other bar is a 3/4 bar and no
    single bar length governs it -- refused, never averaged."""
    grid = _grid((Fraction(0), 3, 4), (Fraction(3), 4, 4))
    assert closing_window(grid=grid, last_onset_tick=_tick(3.5)) is None


def check_the_stored_metre_is_the_window_s_not_the_head_signature() -> None:
    """The other half of #0525: once the window clears the change, it is admitted and carries the
    metre in force over it. Storing the 3/4 head is what made BWV 212.4 the vocabulary's only
    3-voice major close in 3/4 when its close is in 4/4."""
    grid = _grid((Fraction(0), 3, 4), (Fraction(3), 4, 4))
    window = closing_window(grid=grid, last_onset_tick=_tick(4.5))
    assert window is not None
    assert (window.num, window.den, window.start, window.bar) == (4, 4, 3.0, 1.0), window


def check_a_movement_shorter_than_the_window_is_refused() -> None:
    """A movement with fewer than WINDOW_BARS bars before its last onset has no window to give;
    the cut must refuse rather than run off the front of the movement."""
    assert closing_window(grid=_grid((Fraction(0), 4, 4)), last_onset_tick=_tick(0.5)) is None


def check_a_short_final_bar_still_cuts_on_its_own_barline() -> None:
    """An anacrusis movement whose last bar completes the pickup stops mid-bar. The window is still
    the last two NOTATED bars: the cut is the barline, so the close keeps Bach's downbeat on ours
    and the resolving chord is held to the barline rather than the music's last sound."""
    window = closing_window(grid=_grid((Fraction(0), 3, 4)), last_onset_tick=_tick(6.0))
    assert window is not None
    assert (window.start, window.end) == (5.25, 6.75), window


# --- the sounding surface (#0347) -------------------------------------------------------------

def check_a_doubtful_final_chord_note_is_restored() -> None:
    """#0347's root: a doubtful note still sounding at the movement's last onset is KEPT, with a
    NOTATIONAL length -- to the window's END, which since #0425 is the movement's last barline."""
    rows = [_row(1, 0.0, 1.0, 72), _row(2, 1.0, None, 60, gate_whole=0.13)]
    assert sounding_rows(rows, _window()) == [(1, 0.0, 1.0, 72), (2, 1.0, 1.0, 60)]


def check_a_doubtful_note_away_from_the_close_stays_excluded() -> None:
    """The must-reject for the rescue: a doubtful note that has stopped sounding well before the
    final onset is NOT re-admitted -- its IOI is truncated, not undefined, and that is a different
    question from this finding's."""
    rows = [_row(1, 0.0, None, 50, gate_whole=0.1), _row(1, 3.0, 1.0, 72)]
    assert sounding_rows(rows, _window(start=2.0)) == [(1, 3.0, 1.0, 72)]


def check_no_gate_derived_duration_is_ever_stored() -> None:
    """A gate is a release time, not notation. Storing one puts an off-grid duration into the
    window that is_dyadic then rejects (measured: it cost 305 of 537 gestures)."""
    rows = [_row(1, 0.0, 1.0, 72), _row(2, 1.0, None, 60, gate_whole=0.1328125)]
    assert all(d in (1.0,) for _a, _o, d, _m in sounding_rows(rows, _window()))


def check_a_note_with_neither_duration_nor_release_throws() -> None:
    """The must-reject: an unknowable length is a corpus-build error, never a swallowed default."""
    rows = [(1, 0.0, None, 60, None, None, _PPQ)]
    try:
        sounding_rows(rows, _window())
    except AssertionError as exc:
        assert "cannot be placed at all" in str(exc), exc
        return
    assert False, "a note with no Duration and no release_tick must throw"


# --- the window surface -----------------------------------------------------------------------

def check_the_final_chord_is_held_to_the_window_end() -> None:
    """Three voices attacking the last chord with short MIDI gates all reach the window end."""
    rows = [(v, 0.0, 1.0, p) for v, p in ((1, 72), (2, 60), (3, 48))]
    rows += [(v, 1.0, 0.0625, p) for v, p in ((1, 72), (2, 64), (3, 48))]
    out = actuated_window(rows, _window())
    last_attack = max(o for _a, o, _d, _m in out)
    last = {a: (o, d, m) for a, o, d, m in out if o == last_attack}
    assert set(last) == {1, 2, 3}, last
    assert all(o + d == 2.0 for o, d, _m in last.values()), last


def check_a_voice_that_dropped_out_is_NOT_held() -> None:
    """The must-reject for the hold: voice 3 stops halfway and must stay silent through the close --
    the >=3-voice draw relies on a rested voice reading as rested."""
    rows = [(1, 0.0, 1.0, 72), (1, 1.0, 1.0, 72),
            (2, 0.0, 1.0, 60), (2, 1.0, 1.0, 60),
            (3, 0.0, 0.5, 48)]                     # drops out before the last attack
    out = actuated_window(rows, _window())
    voice3 = [(o, d, m) for a, o, d, m in out if a == 3]
    assert voice3 == [(0.0, 0.5, 48)], voice3      # untouched, NOT extended to 2.0


def check_the_window_is_exactly_its_own_two_bars() -> None:
    """Notes sustaining in from before the window are clipped to its start, and the window holds
    only music inside it -- an onset past the closing barline belongs to no part of the gesture."""
    rows = [(1, 0.0, 4.0, 72), (1, 3.0, 1.0, 74), (2, 0.0, 4.0, 48)]
    out = actuated_window(rows, _window(start=2.0))
    assert all(o >= 0.0 for _a, o, _d, _m in out)
    assert max(o + d for _a, o, d, _m in out) == 2.0, out
    assert sorted(o for _a, o, _d, _m in out) == [0.0, 0.0, 1.0], out


def check_a_note_sustaining_past_the_closing_barline_is_cut_at_it() -> None:
    """The must-reject for the fixed end: the end used to be `max(onset + duration)`, so nothing
    could exceed it. It is the last BARLINE now, and a gate-derived length running past it must be
    clipped rather than pushing the gesture out of its own bars."""
    out = actuated_window([(1, 0.0, 5.0, 72), (1, 1.0, 0.25, 74)], _window())
    assert max(o + d for _a, o, d, _m in out) == 2.0, out


# --- the compound closes re-barred into their sibling metres (his ruling (a1), 2026-10-02) ----

def check_a_12_8_close_is_cut_as_two_bars_of_each_sibling() -> None:
    """A 12/8 movement's close serves 6/8 as its last 12/8 bar (two 6/8 bars) and 3/8 as its last half
    bar (two 3/8 bars): the SAME musical length as a native close of the target metre, ending on the
    native window's closing barline -- not the native window relabelled (which would double it)."""
    grid = _grid((Fraction(0), 12, 8))
    native = closing_window(grid=grid, last_onset_tick=_tick(5.0))
    assert native is not None and (native.start, native.end) == (3.0, 6.0), native
    cuts = rebarred_windows(grid=grid, native=native)
    assert [(w.num, w.den, w.start, w.end, w.bars) for w in cuts] == [(3, 8, 5.25, 6.0, 2), (6, 8, 4.5, 6.0, 2)], cuts


def check_a_metre_outside_the_compound_family_is_not_rebarred() -> None:
    """REJECT: 4/4 and 9/8 are not in the family (9/8 is three beats: no bar of the others is a whole
    number of its beats), so they yield no re-barred cut."""
    for num, den in ((4, 4), (9, 8)):
        grid = _grid((Fraction(0), num, den))
        native = closing_window(grid=grid, last_onset_tick=_tick(5.0))
        assert native is not None
        assert rebarred_windows(grid=grid, native=native) == [], (num, den)


def check_a_rebarred_cut_reaching_past_a_metre_change_is_refused() -> None:
    """REJECT: a 6/8 close a few bars after a 3/4 opening. Its two-bar 3/8 cut fits inside the 6/8
    segment; its two-bar 12/8 cut (three whole notes) reaches back into the 3/4 music, where no single
    bar length governs it, and is refused -- never averaged (#0525's rule, on the re-barred cut)."""
    grid = _grid((Fraction(0), 3, 4), (Fraction(3), 6, 8))
    native = closing_window(grid=grid, last_onset_tick=_tick(4.6))
    assert native is not None and (native.num, native.den, native.end) == (6, 8, 5.25), native
    cuts = rebarred_windows(grid=grid, native=native)
    assert [(w.num, w.den, w.start) for w in cuts] == [(3, 8, 4.5)], cuts


def check_an_empty_window_yields_no_gesture() -> None:
    """A re-barred cut can fall where nothing is attacked or sounding (inside a held close whose notes
    began before it and were dropped as doubtful): the window is empty, not a crash."""
    assert actuated_window([], _window()) == []
    assert actuated_window([(1, 0.0, 0.5, 72)], _window(start=2.0)) == []
