"""The two-tune fill (docs/Tier3_Design/scarlatti_two_tunes.md S5.2; `surface.two_tune_fill`, `two_tune_pairs`,
`common.domain_two_tune`) in C major: each rule writes the notes its plan determines -- the audition topics the operator
heard as "instantly scarlatti" (2026-10-11) and K2's own bars -- and refuses a plan that is no two-tune figure."""
from __future__ import annotations

import pytest

from common.domain_two_tune import TwoTuneBar
from register.skeleton import key_pos_midi
from surface.two_tune_fill import seat, two_tune_bar

_PM = key_pos_midi("C")
_C, _F, _G = 28, 31, 32                             # chord roots as scale positions (C4 = 28)
_LOW, _HIGH = 55, 86
_NAMES = "C D E F G A B".split()


def _pos(name: str) -> int:
    return 7 * (int(name[-1]) - 4) + 28 + _NAMES.index(name[0])


def _line(names: str) -> list[int]:
    return [_pos(n) for n in names.split()]


def _bar(plan: TwoTuneBar, anchor: str, base: int, *, notes: int = 6, pairs_left: int = 3, at=None, before=None,
         figure=None):
    return two_tune_bar(plan=plan, notes=notes, anchor=_pos(anchor), at=at, base=base, pos_midi=_PM, low=_LOW,
                        high=_HIGH, pairs_left=pairs_left, before=before, figure=figure)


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

def check_a_pair_sequence_falls_by_step_its_partner_on_the_chord() -> None:
    # the beat note falls by step; its partner takes the chord tone within a step of a 3rd below, so the tunes'
    # distance moves with the harmony (3rd, 4th, 3rd) instead of running parallel
    plan = TwoTuneBar(rule="pair_sequence", start=True, upper_first=True, cell=-2, move=-1)
    first, at = _bar(plan, "G5", _C, pairs_left=6)
    assert first == _line("G5 E5 F5 C5 E5 C5")
    more = TwoTuneBar(rule="pair_sequence", start=False, upper_first=True, cell=-2, move=-1)
    second, _ = _bar(more, "D5", _G, at=at, before=first[-1])
    assert second == _line("D5 B4 C5 G4 B4 G4")


def check_a_downbeat_takes_a_chord_tone() -> None:
    # Dm/4's T3 compose: the beat note stepping on put a non-chord tone on a downbeat, and no legal bass existed under
    # it. Into a bar of F the stepping beat note would be D5, no tone of F: the bar opens on a chord tone instead.
    plan = TwoTuneBar(rule="pair_sequence", start=True, upper_first=True, cell=-2, move=-1)
    first, at = _bar(plan, "G5", _C, pairs_left=6)
    more = TwoTuneBar(rule="pair_sequence", start=False, upper_first=True, cell=-2, move=-1)
    second, _ = _bar(more, "D5", _F, at=at, before=first[-1])
    assert (second[0] - _F) % 7 in (0, 2, 4), second


def check_a_restated_figure_keeps_its_shape_on_a_chord_tone_downbeat() -> None:
    # the figure G5 E5 F5 C5 E5 C5 said again a step down over G: F5 is no tone of G, so the whole figure moves on
    # to the nearest chord-tone downbeat that keeps the zigzag across the bar line -- its shape heard again
    figure = _line("G5 E5 F5 C5 E5 C5")
    plan = TwoTuneBar(rule="pair_sequence", start=False, upper_first=True, cell=-2, move=-1, restate=-1)
    again, _ = _bar(plan, "D5", _G, figure=figure, before=figure[-1])
    assert [b - a for a, b in zip(again, again[1:])] == [b - a for a, b in zip(figure, figure[1:])]
    assert (again[0] - _G) % 7 in (0, 2, 4) and again != figure, again
    with pytest.raises(AssertionError):              # a topic's first bar restates nothing
        TwoTuneBar(rule="pair_sequence", start=True, upper_first=True, cell=-2, move=-1, restate=0)


def check_an_arpeggio_an_octave_apart_is_refused() -> None:
    with pytest.raises(AssertionError):                  # one tune doubled (the operator, 2026-10-11)
        TwoTuneBar(rule="arpeggio", start=True, upper_first=True, cell=3, move=1)


def check_an_arpeggio_climbs_the_chord_in_two_tunes() -> None:
    # K2 b3's shape in C: the lower tune C E G, the upper G C E
    plan = TwoTuneBar(rule="arpeggio", start=True, upper_first=False, cell=2, move=1)
    assert _bar(plan, "C4", _C)[0] == _line("C4 G4 E4 C5 G4 E5")


def check_a_pedal_holds_the_third_under_a_climbing_tune() -> None:
    # K23 b9's shape: the lower tune holds E4, the upper climbs by step
    plan = TwoTuneBar(rule="pedal", start=True, upper_first=True, cell=2, move=1, fixed_upper=False, degree=3)
    assert _bar(plan, "E4", _C)[0] == _line("G4 E4 A4 E4 B4 E4")



def check_a_pedal_holds_a_chord_tone_where_its_chord_lacks_the_planned_degree() -> None:
    # T3's fourth compose: a pedal held the planned 2nd degree (D) over a chord without it on a span's first downbeat,
    # and no consonant bass existed under it. Over C the pedal holds the chord tone nearest the anchor instead -- his
    # held note is a chord tone where his pedal starts (73 of 88).
    plan = TwoTuneBar(rule="pedal", start=True, upper_first=True, cell=2, move=1, fixed_upper=False, degree=2)
    assert _bar(plan, "E4", _C)[0] == _line("G4 E4 A4 E4 B4 E4")


def check_a_held_tune_sounding_first_moves_to_the_next_chord() -> None:
    # the held E4 sounds first on each downbeat; into a bar of G (no E) it takes a tone of G, never a non-chord downbeat
    plan = TwoTuneBar(rule="pedal", start=True, upper_first=False, cell=2, move=1, fixed_upper=False, degree=3)
    first, at = _bar(plan, "E4", _C, pairs_left=6)
    assert first == _line("E4 G4 E4 A4 E4 B4")
    more = TwoTuneBar(rule="pedal", start=False, upper_first=False, cell=2, move=1, fixed_upper=False, degree=3)
    second, _ = _bar(more, "E4", _G, at=at, before=first[-1])
    assert (second[0] - _G) % 7 in (0, 2, 4), second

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


def check_a_turn_never_repeats_the_note_before() -> None:
    # Dm/4's T3 compose: a rising cell turned round at the compass edge onto the chord tone its partner had just
    # taken. Every rising and falling pair sequence, turned round in a narrow compass over many chords, still
    # zigzags (two_tune_bar asserts it on every bar).
    for cell, move, up in ((3, 2, False), (2, 1, False), (-2, -1, True), (-3, -2, True)):
        plan = TwoTuneBar(rule="pair_sequence", start=True, upper_first=up, cell=cell, move=move)
        for base in (_C, _F, _G):
            line, _ = two_tune_bar(plan=plan, notes=16, anchor=_pos("A4"), at=None, base=base, pos_midi=_PM, low=62,
                                   high=79, pairs_left=8)
            assert all(62 <= _PM(p) <= 79 for p in line)


def check_a_turned_sequence_keeps_going_the_new_way() -> None:
    # Dm/4's T3 compose: after turning at the top, a rising sequence shuttled between two pairs (A5 D6 C6 F6 A5 D6
    # ...), the checker's literal_repeat -- a turn must hold its new direction, never undo itself a pair later.
    plan = TwoTuneBar(rule="pair_sequence", start=True, upper_first=False, cell=3, move=2)
    line, _ = two_tune_bar(plan=plan, notes=16, anchor=_pos("C5"), at=None, base=_C, pos_midi=_PM, low=62, high=89,
                           pairs_left=8)
    pairs = [tuple(line[k:k + 2]) for k in range(0, len(line), 2)]
    # a turn retraces (the pair before the peak comes back after it); a loop alternates two pairs over and over
    assert not any(pairs[k:k + 2] == pairs[k + 2:k + 4] for k in range(len(pairs) - 3)), pairs


def check_a_pedal_seats_where_its_moving_tune_has_room_for_a_chord_tone() -> None:
    # Gm/16 (2026-11-16, its band's top lowered a semitone): a pedal held 40 with its moving tune at 42-43 on the top,
    # and the next bar's chord had neither -- the tune could step neither out (the compass) nor in (a 3rd's spacing). The seat reserves THREE places
    # beyond the spacing, since three scale steps always hold a triad tone. In C under a C6 (84) ceiling a pedal on G5
    # leaves only B5-C6, so it holds G4; under D6 (86) G5 keeps B5-D6 and holds there.
    plan = TwoTuneBar(rule="pedal", start=True, upper_first=True, cell=2, move=1, fixed_upper=False, degree=5)
    pinned = seat(plan=plan, anchor=_pos("G5"), base=_C, pos_midi=_PM, low=_LOW, high=84, pairs=3)
    assert pinned.beat == _pos("G4"), pinned
    roomy = seat(plan=plan, anchor=_pos("G5"), base=_C, pos_midi=_PM, low=_LOW, high=86, pairs=3)
    assert roomy.beat == _pos("G5"), roomy
