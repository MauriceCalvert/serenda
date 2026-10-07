"""The peer on its figure's grid (`realizer.spun_peer_grid`) and the approach note's chord tone
(`planner.spun_line_gates.approach_chord_tones`) -- stage M1w, design C3 S17 (Bob's W3 and BR S7.2 at source).

Must-rejects: a peer onset finer than the figure kept; an off-beat onset tied over the next beat kept; the window's
first onset dropped; an onset inside a breath's approach dropped by the grid; a felt-beat approach note off the chord
admitted; an emptied approach filter answered by the unfiltered set.
"""
from fractions import Fraction
from types import SimpleNamespace

import pytest

from common.constants_breath import BREATH_TIER_COMMA, BREATH_TIER_PLAIN
from planner.spun_line_gates import approach_chord_tones
from realizer.spun_peer_grid import figure_grid
from tests.spun_window_fixture import a_spun_window, an_onset

_E = Fraction(1, 8)
_BAR = (Fraction(0), Fraction(3, 4))
# A 3/4 bar of quavers: the figure's value is an eighth.
_QUAVERS = tuple((i * _E, _E, 72, 1) for i in range(6))


def _window(*, bounds: tuple[Fraction, Fraction] = _BAR, breath: object = None) -> object:
    return a_spun_window(runner_notes=_QUAVERS, bounds=bounds, bar_span=_BAR, metre=(3, 4), breath=breath)


def check_an_onset_finer_than_the_figure_is_dropped() -> None:
    onsets = [Fraction(0), Fraction(1, 16), _E, Fraction(1, 4)]
    assert figure_grid(window=_window(), onsets=onsets) == [Fraction(0), _E, Fraction(1, 4)]


def check_an_off_beat_note_is_never_tied_over_the_beat() -> None:
    assert figure_grid(window=_window(), onsets=[Fraction(0), _E, Fraction(1, 2)]) == [Fraction(0), Fraction(1, 2)]
    assert figure_grid(window=_window(), onsets=[Fraction(0), _E, Fraction(1, 4)]) == [
        Fraction(0), _E, Fraction(1, 4)]


def check_the_window_start_always_stays() -> None:
    window = _window(bounds=(_E, Fraction(3, 4)))
    assert figure_grid(window=window, onsets=[_E, Fraction(1, 2)]) == [_E, Fraction(1, 2)]


def check_the_breath_approach_is_left_to_its_own_grid() -> None:
    touch = SimpleNamespace(breath=SimpleNamespace(approach=Fraction(1, 4), landing=Fraction(1, 2)))
    onsets = [Fraction(0), Fraction(5, 16), Fraction(1, 2)]
    assert figure_grid(window=_window(breath=touch), onsets=onsets) == onsets
    assert figure_grid(window=_window(), onsets=onsets) == [Fraction(0), Fraction(1, 2)]


def _approach_onset(*, chord: frozenset[int], felt: Fraction, tier: str = BREATH_TIER_COMMA) -> object:
    touch = SimpleNamespace(breath=SimpleNamespace(approach=Fraction(0), landing=Fraction(1), felt=felt, bar=1,
                                                   tier=tier))
    window = a_spun_window(chord_pcs=chord, breath=touch)
    return an_onset(window=window, fig_midi=72)


def check_a_felt_beat_approach_note_keeps_to_the_chord() -> None:
    onset = _approach_onset(chord=frozenset({0, 4, 7}), felt=Fraction(1, 4))
    cands = list(range(20, 32))
    kept = approach_chord_tones(onset, cands)
    assert kept and all(onset.window.seat.pos_midi(p) % 12 in {0, 4, 7} for p in kept)
    short = _approach_onset(chord=frozenset({0, 4, 7}), felt=Fraction(2))
    assert approach_chord_tones(short, cands) == cands, "a note shorter than a felt beat is not filtered"
    plain = _approach_onset(chord=frozenset({0, 4, 7}), felt=Fraction(1, 4), tier=BREATH_TIER_PLAIN)
    assert approach_chord_tones(plain, cands) == cands, "outside the comma the solve prices it (`sits`, `diss`)"


def check_an_emptied_approach_filter_refuses() -> None:
    with pytest.raises(AssertionError, match="L030"):
        approach_chord_tones(_approach_onset(chord=frozenset({1}), felt=Fraction(1, 4)), [21, 22])


def check_a_snap_is_dropped_but_a_figure_speed_run_kept() -> None:
    sixteenths = tuple((i * Fraction(1, 16), Fraction(1, 16), 72, 1) for i in range(12))
    window = a_spun_window(runner_notes=sixteenths, bounds=_BAR, bar_span=_BAR, metre=(6, 8))
    snap = [Fraction(0), Fraction(3, 16), Fraction(1, 4), Fraction(3, 8)]
    assert figure_grid(window=window, onsets=snap) == [Fraction(0), Fraction(1, 4), Fraction(3, 8)]
    run = [Fraction(0), Fraction(1, 16), Fraction(1, 8), Fraction(3, 8)]
    assert figure_grid(window=window, onsets=run) == run
