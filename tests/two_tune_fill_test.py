"""The two-tune fill (docs/Tier3_Design/scarlatti_two_tunes.md S5.2; `surface.two_tune_fill`, `two_tune_pairs`,
`common.domain_two_tune`) in C major: each rule writes the notes its plan determines -- the audition topics the operator
heard as "instantly scarlatti" (2026-10-11) and K2's own bars -- and refuses a plan that is no two-tune figure."""
from __future__ import annotations

import pytest

from common.domain_two_tune import TwoTuneBar
from register.skeleton import key_pos_midi
from surface.two_tune_fill import two_tune_bar

_PM = key_pos_midi("C")
_C, _F, _G = 28, 31, 32                             # chord roots as scale positions (C4 = 28)
_LOW, _HIGH = 55, 86
_NAMES = "C D E F G A B".split()


def _pos(name: str) -> int:
    return 7 * (int(name[-1]) - 4) + 28 + _NAMES.index(name[0])


def _line(names: str) -> list[int]:
    return [_pos(n) for n in names.split()]


def _bar(plan: TwoTuneBar, anchor: str, base: int, *, notes: int = 6, pairs_left: int = 3, at=None, before=None):
    return two_tune_bar(plan=plan, notes=notes, anchor=_pos(anchor), at=at, base=base, pos_midi=_PM, low=_LOW,
                        high=_HIGH, pairs_left=pairs_left, before=before)


# --- must reject --------------------------------------------------------------------------------------------------

def check_a_plan_that_is_no_two_tune_figure_is_refused() -> None:
    with pytest.raises(AssertionError):                  # the partner a 2nd away: a disguised trill
        TwoTuneBar(rule="pair_sequence", start=True, upper_first=True, cell=-1, move=-1)
    with pytest.raises(AssertionError):                  # the move does not turn the line back: no zigzag
        TwoTuneBar(rule="pair_sequence", start=True, upper_first=True, cell=-2, move=-3)
    with pytest.raises(AssertionError):                  # the upper tune where the lower moves next: a repeat
        TwoTuneBar(rule="arpeggio", start=True, upper_first=False, cell=1, move=1)
    with pytest.raises(AssertionError):                  # the moving tune on the fixed tune's own side
        TwoTuneBar(rule="pedal", start=True, upper_first=True, cell=-2, move=1, fixed_upper=False, degree=3)


# --- each rule ------------------------------------------------------------------------------------------------------

def check_a_pair_sequence_falls_by_step_across_the_bar_line() -> None:
    plan = TwoTuneBar(rule="pair_sequence", start=True, upper_first=True, cell=-2, move=-1)
    first, at = _bar(plan, "G5", _C, pairs_left=6)
    assert first == _line("G5 E5 F5 D5 E5 C5")
    more = TwoTuneBar(rule="pair_sequence", start=False, upper_first=True, cell=-2, move=-1)
    second, _ = _bar(more, "D5", _G, at=at, before=first[-1])
    assert second == _line("D5 B4 C5 A4 B4 G4")


def check_an_arpeggio_climbs_the_chord_in_two_tunes() -> None:
    # K2 b3's shape in C: the lower tune C E G, the upper G C E
    plan = TwoTuneBar(rule="arpeggio", start=True, upper_first=False, cell=2, move=1)
    assert _bar(plan, "C4", _C)[0] == _line("C4 G4 E4 C5 G4 E5")


def check_a_pedal_holds_the_third_under_a_climbing_tune() -> None:
    # K23 b9's shape: the lower tune holds E4, the upper climbs by step
    plan = TwoTuneBar(rule="pedal", start=True, upper_first=True, cell=2, move=1, fixed_upper=False, degree=3)
    assert _bar(plan, "E4", _C)[0] == _line("G4 E4 A4 E4 B4 E4")


def check_chord_tones_under_a_stepping_tune() -> None:
    plan = TwoTuneBar(rule="chord_stepping", start=True, upper_first=True, cell=4, move=-1, fixed_upper=False)
    assert _bar(plan, "F5", _F)[0] == _line("C6 F5 B5 C5 A5 A4")


def check_a_triple_leaps_and_falls_a_step_below() -> None:
    plan = TwoTuneBar(rule="triple", start=True, upper_first=False, cell=5, move=0)
    assert _bar(plan, "D5", _G, notes=3)[0] == _line("D5 B5 C5")


def check_the_tunes_turn_round_at_the_compass_edge() -> None:
    plan = TwoTuneBar(rule="pair_sequence", start=True, upper_first=True, cell=-2, move=-1)
    line, _ = two_tune_bar(plan=plan, notes=10, anchor=_pos("E4"), at=None, base=_C, pos_midi=_PM, low=60,
                           high=_HIGH, pairs_left=5)
    assert min(_PM(p) for p in line) >= 60
