"""The break plan's SEAM lifts the moving peer to the figure's onset cap over the named bars
(prelude break plan A4): every slot in those bars, the drawn pattern everywhere else, and the
draw's stream byte-identical off the lift.
"""
from fractions import Fraction

from common.domain import FigurationSpec, GestureCell
from planner.peer_rhythm_source import stamp_peer_grammar

_CELL = GestureCell(intervals=(2, -1, 2, -1), durations=(Fraction(1, 8),) * 5)


def _dialogue(bars: int) -> FigurationSpec:
    return FigurationSpec(
        start_bar=1, bars=bars, from_key="C", lead_voice=0, progression=(1,) * bars,
        figure_family="spun_dialogue", lead_role="soprano", spun_cell=_CELL, elaborate=True)


def check_the_seam_lifts_only_the_named_bars_and_leaves_the_draw_alone() -> None:
    plain = stamp_peer_grammar(spans=[_dialogue(8)], seed=3, metre=(4, 4), total_bars=8)[0].peer_grammar
    lifted = stamp_peer_grammar(spans=[_dialogue(8)], seed=3, metre=(4, 4), total_bars=8,
                                lift_bars=frozenset({7, 8}))[0].peer_grammar
    full = tuple(range(len(plain.rates)))
    assert lifted.patterns[6] == full and lifted.patterns[7] == full
    assert lifted.patterns[:6] == plain.patterns[:6], "the draw's stream is untouched off the lift"
    assert any(p != full for p in plain.patterns), "the drawn peer is sparser than the cap"
