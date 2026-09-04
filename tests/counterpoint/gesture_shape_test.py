# Degree convention: 1-based (tonic=1, leading tone=7)

"""Shape spin verbs (gesture_shape): the construction guarantees that keep a shaped subject legal --
the arpeggio lands only chord tones, leap_fill opens with a frame leap and fills by step, both arc
AWAY from the compass boundary they start near (register-aware), and neither overruns its budget."""
import random
from fractions import Fraction

from counterpoint.gesture_shape import arpeggio, leap_fill
from counterpoint.gesture_spin import Currency

_UNIT = Fraction(1, 16)


def _draw() -> Currency:
    """An eighth-only currency (2 cells/note) so the tests read a deterministic note count."""
    return Currency({8: 1.0}, _UNIT, (3, 3), random.Random(0))


def check_arpeggio_lands_only_chord_tones() -> None:
    """Every arpeggio note is a tonic-triad chord tone (degrees 1/3/5) at opening_degree 1."""
    notes = arpeggio(0, 1, currency=_draw(), budget_cells=16)
    assert notes, "arpeggio produced nothing"
    for pl, _c in notes:
        assert pl % 7 in (0, 2, 4), f"arpeggio note pl={pl} is not a tonic chord tone"


def check_leap_fill_opens_with_a_leap_then_steps() -> None:
    """leap_fill opens on a frame leap (a 5th/6th/octave) and the run fills back by step."""
    notes = leap_fill(0, currency=_draw(), budget_cells=16, rng=random.Random(1))
    assert notes, "leap_fill produced nothing"
    assert abs(notes[0][0]) in (4, 5, 7), f"first move to {notes[0][0]} is not a frame leap"
    for (a, _), (b, _) in zip(notes, notes[1:]):
        assert abs(b - a) == 1, f"leap_fill run step {a}->{b} is not stepwise"


def check_shape_verbs_are_register_aware() -> None:
    """From high above the tonic both verbs arc DOWN, so the shape stays in compass."""
    hi = 6
    assert leap_fill(hi, currency=_draw(), budget_cells=8, rng=random.Random(2))[0][0] < hi, (
        "leap_fill above the tonic must leap DOWN")
    assert arpeggio(hi, 1, currency=_draw(), budget_cells=8)[0][0] < hi, (
        "arpeggio above the tonic must step DOWN")


def check_shape_verbs_fill_within_budget() -> None:
    """Neither verb overruns its cell budget."""
    assert sum(c for _, c in arpeggio(0, 1, currency=_draw(), budget_cells=10)) <= 10
    assert sum(c for _, c in leap_fill(0, currency=_draw(), budget_cells=10,
                                       rng=random.Random(3))) <= 10
