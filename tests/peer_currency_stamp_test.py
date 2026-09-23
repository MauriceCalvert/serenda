"""The moving peer and the figure's currency after the split ruling (peer_rhythm_grammar.md S6,
2026-09-23), over the shipped artefact and the shipped ruled refusals.

The peer's rates are the METRE's whatever its figure runs in; what a figure's currency decides is only
whether a dialogue piece may run in it at all (`serves_figure`). A span the gate should have stopped
throws at the stamp, never draws. Checked as properties, never against a stored output (E008).
"""
from fractions import Fraction

import pytest

from common.domain import FigurationSpec, GestureCell
from planner.peer_rhythm_source import peer_rhythm_table, serves_figure, stamp_peer_grammar

_S = Fraction(1, 16)
_E = Fraction(1, 8)
_SIXTEENTHS = GestureCell(intervals=(1, 1, -1, 2, -2, 1, -1), durations=(_S,) * 8)
_EIGHTHS = GestureCell(intervals=(2, -1, 2), durations=(_E,) * 4)


def _span(*, start: int, bars: int, cell: GestureCell,
          family: str = "spun_dialogue") -> FigurationSpec:
    return FigurationSpec(start_bar=start, bars=bars, from_key="C", lead_voice=0,
                          progression=(1,) * bars, figure_family=family, lead_role="soprano",
                          spun_cell=cell, elaborate=True)


def check_the_peer_reads_the_metre_whatever_the_figure_runs_in() -> None:
    """The split: an 8th figure's peer draws exactly what a 16th figure's does, rates and bars."""
    eighth = stamp_peer_grammar(spans=[_span(start=1, bars=8, cell=_EIGHTHS)], seed=5,
                                metre=(4, 4), total_bars=8)
    sixteenth = stamp_peer_grammar(spans=[_span(start=1, bars=8, cell=_SIXTEENTHS)], seed=5,
                                   metre=(4, 4), total_bars=8)
    assert eighth[0].peer_grammar == sixteenth[0].peer_grammar
    assert eighth[0].peer_grammar.rates == peer_rhythm_table().profiles["4/4"].rates


def check_eighths_in_three_eight_are_refused_for_a_dialogue_only() -> None:
    dialogue = [_span(start=1, bars=4, cell=_EIGHTHS)]
    assert not serves_figure(spans=dialogue, metre=(3, 8), currency="8th")
    assert serves_figure(spans=dialogue, metre=(3, 8), currency="16th")
    assert serves_figure(spans=dialogue, metre=(3, 4), currency="8th")
    held = [_span(start=1, bars=4, cell=_EIGHTHS, family="spun_support")]
    assert serves_figure(spans=held, metre=(3, 8), currency="8th"), "no peer, nothing to refuse"


def check_a_refused_dialogue_cannot_be_stamped() -> None:
    """A caller that skipped the gate is stopped at the draw, naming the ruling -- never a peer drawn
    against a refused figure."""
    with pytest.raises(AssertionError, match="an operator ruling REFUSES"):
        stamp_peer_grammar(spans=[_span(start=1, bars=4, cell=_EIGHTHS)], seed=5, metre=(3, 8),
                           total_bars=4)


def check_a_served_three_eight_dialogue_stamps() -> None:
    running = GestureCell(intervals=(1, 1, -1, 2, -2), durations=(_S,) * 6)
    got = stamp_peer_grammar(spans=[_span(start=1, bars=4, cell=running)], seed=5, metre=(3, 8),
                             total_bars=4)
    assert got[0].peer_grammar.rates == peer_rhythm_table().profiles["3/8"].rates


def check_a_dialogue_span_without_a_figure_throws() -> None:
    bare = FigurationSpec(start_bar=1, bars=2, from_key="C", lead_voice=0, progression=(1, 1),
                          figure_family="spun_dialogue", spun_cell=None, elaborate=True)
    with pytest.raises(AssertionError, match="carries no spun_cell"):
        stamp_peer_grammar(spans=[bare], seed=5, metre=(4, 4), total_bars=2)
