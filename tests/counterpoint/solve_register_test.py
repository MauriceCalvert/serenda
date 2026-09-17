# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The solver's REGISTER-NEUTRAL domain and the ordering seat (counterpoint_solver_legal_set.md sec 20).

Falsifiers: every voice shares one seating range, inside MIDI, derived from the stack; the top frozen line seats at
its highest placement; a frozen lower line at its highest placement never above the line over it -- the pair
prize_C_1003_05's S and CS1 came from, which the harpsichord seat crossed on 15 of its 16 sixteenths -- and a solve
gives each voice only the range its seat needs.
"""
from fractions import Fraction

import pytest

from counterpoint.gesture_legal import AMBITUS_CAP_ST
from counterpoint.law_freeze import Seat, placements, seat_top, seat_under
from counterpoint.solve_register import line_width_semitones, neutral_voice_ranges, shared_domain, stack_ranges
from counterpoint.span_draw import span_ceiling
from tests.counterpoint.support import make_frame

_S: dict = {"degrees": [5, 1, 3, 5, 5, 1], "pitch_levels": [0, -4, -2, 0, 0, 3],
            "durations": [Fraction(1, 8)] * 4 + [Fraction(1, 4)] * 2}
_CS1: dict = {"degrees": [3, 7, 6, 3, 7, 2, 3, 4], "pitch_levels": [0, -3, -4, -7, -3, -1, 0, 1],
              "durations": [Fraction(1, 16)] * 3 + [Fraction(1, 8), Fraction(1, 4), Fraction(1, 4),
                                                    Fraction(1, 8), Fraction(1, 16)]}
_OCTAVE: int = 12


def check_every_voice_shares_one_range_inside_midi() -> None:
    for n_voices in (2, 3):
        for n_bars in (1, 2):
            ranges = neutral_voice_ranges(n_voices=n_voices, n_bars=n_bars)
            assert set(ranges) == set(range(n_voices))
            assert len(set(ranges.values())) == 1, f"voices differ in register: {ranges}"
            lo, hi = ranges[0]
            assert 0 <= lo < hi <= 127


def check_the_range_holds_the_top_line_a_frozen_line_under_it_and_two_placements_of_the_free_line() -> None:
    """The derivation, re-stated: an octave of seating slack and the subject's ambitus, an octave and a
    countersubject's width per frozen line under it, two octaves and a width for the free bottom line."""
    for n_voices, n_bars in ((2, 1), (2, 2), (3, 1), (3, 2)):
        lo, hi = neutral_voice_ranges(n_voices=n_voices, n_bars=n_bars)[0]
        width: int = line_width_semitones(span_ceiling(n_bars))
        needed: int = _OCTAVE + AMBITUS_CAP_ST + (n_voices - 2) * (_OCTAVE + width) + 2 * _OCTAVE + width
        assert hi - lo == needed, (n_voices, n_bars, hi - lo, needed)


def _sounding_widths(steps: int) -> list[int]:
    """Every semitone width a line from one diatonic position to the one *steps* above can sound, over the major
    scale and the minor with its raised sixth and seventh on either end."""
    major: list[int] = [0, 2, 4, 5, 7, 9, 11]
    minor: list[int] = [0, 2, 3, 5, 7, 8, 10]

    def midi(pos: int, scale: list[int], raised: bool) -> int:
        return 12 * (pos // 7) + scale[pos % 7] + raised

    widths: list[int] = []
    for p in range(7):
        widths.append(midi(p + steps, major, False) - midi(p, major, False))
        for low_raised in ((False, True) if p % 7 in (5, 6) else (False,)):
            for top_raised in ((False, True) if (p + steps) % 7 in (5, 6) else (False,)):
                widths.append(midi(p + steps, minor, top_raised) - midi(p, minor, low_raised))
    return widths


def check_a_line_width_is_the_widest_a_diatonic_line_sounds() -> None:
    """FALSIFIABLE both ways: no line of k steps sounds wider than the bound, and some line sounds exactly it -- a
    bound one semitone narrower would refuse a line the spelling can make."""
    for k in range(0, 22):
        assert max(_sounding_widths(k)) == line_width_semitones(k), (k, max(_sounding_widths(k)))


_UNIT: Fraction = Fraction(1, 16)


def _seats(domain: tuple[int, int]) -> tuple[Seat, Seat]:
    s: Seat = seat_top(**_S, alteration=None, key="C", domain=domain, unit=_UNIT)
    return s, seat_under(**_CS1, alteration=None, key="C", domain=domain, unit=_UNIT, above=s)


def check_the_top_line_seats_highest_and_a_frozen_line_under_it_never_crosses() -> None:
    domain: tuple[int, int] = neutral_voice_ranges(n_voices=3, n_bars=1)[0]
    s, cs1 = _seats(domain)
    assert max(s.midis) <= domain[1] < max(s.midis) + _OCTAVE, f"S is not at its highest placement: {s.midis}"
    assert all(b <= t for b, t in zip(cs1.cell_midis, s.cell_midis)), "CS1 crossed S"
    assert any(b + _OCTAVE > t for b, t in zip(cs1.cell_midis, s.cell_midis)), (
        "CS1 is not at its highest uncrossed placement: an octave higher would still sit under S")
    assert len(s.cell_midis) == len(cs1.cell_midis) == 16


def check_a_frozen_line_that_cannot_sit_under_the_line_above_is_refused() -> None:
    """FALSIFIABLE: in a domain of 19 semitones (MIDI 60-79) S has one placement (G4 C4 E4 G4 G4 C5) and CS1 one
    (E5 B4 A4 E4 B4 D5 E5 F5), above S at the downbeat -- the seat the harpsichord hands gave this pair. The seat is
    refused rather than kept crossed."""
    with pytest.raises(AssertionError, match="cannot sit under the line above"):
        _seats((60, 79))


def check_a_solve_gives_each_voice_only_the_range_its_seat_needs() -> None:
    """The frozen lines their own compass; the free line two octave placements under the lowest frozen line at the
    width of its drawn bound. FALSIFIABLE: a shared domain that cannot hold those placements is refused."""
    domain: tuple[int, int] = neutral_voice_ranges(n_voices=3, n_bars=1)[0]
    s, cs1 = _seats(domain)
    ranges = stack_ranges(frozen=[s, cs1], bound=4, domain=domain)
    assert ranges[0] == s.compass and ranges[1] == cs1.compass
    assert ranges[2] == (min(cs1.midis) - 2 * _OCTAVE - line_width_semitones(4), max(cs1.midis))
    assert ranges[2][1] - ranges[2][0] < domain[1] - domain[0]
    with pytest.raises(AssertionError, match="below the shared domain"):
        stack_ranges(frozen=[s, cs1], bound=4, domain=(min(cs1.midis) - 1, domain[1]))


def check_a_frame_whose_voices_differ_in_register_is_refused() -> None:
    domain: tuple[int, int] = neutral_voice_ranges(n_voices=2, n_bars=1)[0]
    assert shared_domain(make_frame(key="C", n_bars=1, ranges={0: domain, 1: domain})) == domain
    with pytest.raises(AssertionError, match="ONE shared register-neutral range"):
        shared_domain(make_frame(key="C", n_bars=1, ranges={0: (53, 89), 1: (29, 65)}))


def check_placements_are_whole_octaves_inside_the_domain() -> None:
    midis: list[int] = [55, 60, 64, 67]
    found: list[int] = placements(midis=midis, lo=40, hi=90)
    assert found and all(40 <= 55 + 12 * k and 67 + 12 * k <= 90 for k in found)
    assert not placements(midis=midis, lo=60, hi=66), "a line wider than the domain has no placement"
