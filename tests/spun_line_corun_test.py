"""planner.spun_line_corun: the co-runner as fill 2's third SOLVED family (A3b.2, design revision 4.1).

MUST REJECT: a band reaching past the register's reach; a to-be-raised tone admitted off the root; the seat's root
dropped because the chord raises it (the pin would vanish); a seat root across the figure answered by an unpinned
opening instead of an L030; the turn's last onset keeping a close the exit probe refuses; every close refused answered
by notes instead of an L030; the walk's order not opening on the solved note; (A3b.3) an OUTLINE admitting a tone off
the window's chord, or dropping the seat root; a drawn contour on a co-run; the outline's turn rule and chordal
exemption on a line.
"""
from fractions import Fraction

import pytest

from planner.spun_line_corun import CoRunLiteral, band_candidates, corun_order, corun_pinned, corun_profile
from planner.spun_line_peer import LineState
from tests.spun_window_fixture import a_spun_window, an_onset

_KEY = (20, 0)


def _literal(*, reach: tuple[int, int] = (2, 3), last: Fraction = Fraction(99), exit_ok=lambda onset, pos: True,
             outline: bool = False):
    return CoRunLiteral(onsets={_KEY: (Fraction(0),)}, outline=outline, reach=reach, last=last, exit_ok=exit_ok)


def _onset(**window_kw):
    window = a_spun_window(key=_KEY, base_pos=24, runner_above=True, clear_midi=84, **window_kw)
    return an_onset(window=window, fig_midi=84)


def check_the_band_is_the_registers_reach_around_the_seat() -> None:
    onset = _onset()
    assert band_candidates(onset, literal=_literal(reach=(2, 3))) == [21, 22, 23, 24, 25, 26]


def check_a_raised_tone_is_excluded_but_the_seat_root_always_admitted() -> None:
    seat_pc = _onset().window.seat.pos_midi(24) % 12
    other_pc = _onset().window.seat.pos_midi(25) % 12
    raised_root = band_candidates(_onset(raised_pcs=frozenset({seat_pc})), literal=_literal())
    assert 24 in raised_root, "the pin states the bar's root even where the chord raises it"
    raised_other = band_candidates(_onset(raised_pcs=frozenset({other_pc})), literal=_literal())
    assert 25 not in raised_other and 24 in raised_other


def check_a_seat_root_across_the_figure_is_an_l030() -> None:
    window = a_spun_window(key=_KEY, base_pos=24, runner_above=True, clear_midi=40)
    with pytest.raises(AssertionError, match="cannot sound"):
        band_candidates(an_onset(window=window, fig_midi=40), literal=_literal())


def check_the_exit_probe_is_a_d013_cost_at_the_last_onset_only() -> None:
    """A close the exit probe refuses pays `d013` through the profile (`LineProfile.exits`) and stays a candidate; the
    same position before the last onset pays nothing. Must reject the old filter (a refused close dropped, a turn whose
    every close parallels refused)."""
    onset = _onset()
    literal = _literal(last=onset.onset, exit_ok=lambda o, pos: pos != 23)
    assert 23 in band_candidates(onset, literal=literal)
    exits = corun_profile(literal=literal).exits
    assert exits(onset, 23) and not exits(onset, 22)
    early = corun_profile(literal=_literal(last=onset.onset + 1, exit_ok=lambda o, pos: False)).exits
    assert not early(onset, 23)
    assert band_candidates(onset, literal=_literal(last=onset.onset, exit_ok=lambda o, pos: False))


def check_the_order_opens_on_the_solved_note_and_the_pin_is_the_seat_root() -> None:
    onset = _onset()
    order = corun_order(onset, LineState(prev_pos=None), picks={onset.onset: 22}, literal=_literal())
    assert order[0] == 22 and sorted(order) == band_candidates(onset, literal=_literal())
    assert corun_pinned(onset) == 24


def check_the_corun_profile_prices_its_own_rows() -> None:
    profile = corun_profile(literal=_literal())
    assert profile.attack and profile.tritone_every and profile.tritone_seam and not profile.tritone_change
    assert not profile.lane and not profile.floor and profile.max_step == 5
    assert profile.turn == "leap" and not profile.chordal_free and profile.drawn(_onset()) is None
    outline = corun_profile(literal=_literal(outline=True))
    assert outline.turn == "free" and outline.chordal_free


def check_an_outline_keeps_the_chord_tones_and_the_seat_root() -> None:
    onset = _onset()
    root, third = (onset.window.seat.pos_midi(p) % 12 for p in (24, 26))
    chordal = _onset(chord_pcs=frozenset({third}))
    kept = band_candidates(chordal, literal=_literal(outline=True))
    assert 24 in kept, "the pin states the root even where it is off the chord given"
    assert all(p == 24 or chordal.window.seat.pos_midi(p) % 12 == third for p in kept) and 26 in kept
    assert band_candidates(chordal, literal=_literal()) == [21, 22, 23, 24, 25, 26], "a line keeps the whole band"
    assert root != third
