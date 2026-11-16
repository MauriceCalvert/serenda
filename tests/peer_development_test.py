"""The arch's second voice DEVELOPS (prelude_voices.md S14): the peer's grid reads the figure's levels
(`spun_peer_grid.grid_levels`), and a rising shape sounds at no less than its Bach source's level
(`PeerRhythmTable.rising_curves`, `stamp_peer_grammar(floor_level=True)`).

Must-reject first (E007): a 2/2 grid read by its barring drops every 8th under a 16th figure; an 8th figure in 2/2
keeps its alla breve levels; a 6/8 keeps its dotted beat; a draw above its floor is never lowered.
"""
import statistics
from fractions import Fraction

from common.domain import FigurationSpec, GestureCell
from planner.peer_rhythm_source import peer_rhythm_table, rate_metre, stamp_peer_grammar
from realizer.spun_peer_grid import grid_levels
from theory.metre import beat_length
from theory.metre_beats import subdivision_length

_S16: Fraction = Fraction(1, 16)
_E8: Fraction = Fraction(1, 8)


def _levels(metre: tuple[int, int], unit: Fraction | None) -> tuple[Fraction, Fraction]:
    return grid_levels(beat=beat_length(metre=metre), sub=subdivision_length(metre=metre), unit=unit)


def check_a_2_2_at_16ths_takes_the_crotchet_beat_and_8th_subdivision() -> None:
    assert (beat_length(metre=(2, 2)), subdivision_length(metre=(2, 2))) == (Fraction(1, 2), Fraction(1, 4))   # REJECT
    assert _levels((2, 2), _S16) == (Fraction(1, 4), _E8)


def check_the_notated_levels_stand_where_the_figure_reads_them_already() -> None:
    for metre in ((4, 4), (3, 4), (2, 4), (3, 8)):
        assert _levels(metre, _S16) == (beat_length(metre=metre), subdivision_length(metre=metre)), metre
    assert _levels((6, 8), _S16) == (Fraction(3, 8), _E8)             # a crotchet does not divide the dotted beat
    assert _levels((2, 2), _E8) == (Fraction(1, 2), Fraction(1, 4))   # an 8th figure in 2/2 stays alla breve
    assert _levels((2, 2), None) == (Fraction(1, 2), Fraction(1, 4))  # no figure note: the notated levels


def check_the_rising_curves_are_the_shapes_with_their_source_levels() -> None:
    table = peer_rhythm_table()
    curves = table.rising_curves()
    assert [shape for shape, _level in curves] == list(table.rising_shapes())   # the shape draw is unchanged
    assert all(0 < level <= 1 for _shape, level in curves)
    assert statistics.median(level for _s, level in curves) > min(table.density_values())


_CELL = GestureCell(intervals=(1, 1, -1, 2, -2, 1, -1), durations=(_S16,) * 8)


def _attacks(seed: int, floor_level: bool) -> list[int]:
    span = FigurationSpec(start_bar=1, bars=16, from_key="C", progression=(1,) * 16, figure_family="spun_dialogue",
                          lead_part=0, spun_cell=_CELL, elaborate=True)
    stamped = stamp_peer_grammar(spans=[span], seed=seed, metre=(4, 4), total_bars=16, floor_level=floor_level)
    return [len(p) for p in stamped[0].peer_grammar.patterns]


def check_the_floor_lifts_a_draw_below_its_source_level() -> None:
    """Seed 1001 draws density 0.167 under a shape whose Bach source runs at 0.5: floored, every bar attacks at
    least as often, and the piece more often in all."""
    low, floored = _attacks(1001, False), _attacks(1001, True)
    assert all(f >= n for f, n in zip(floored, low)) and sum(floored) > sum(low)


def check_the_floor_never_lowers_a_draw_above_it() -> None:
    """REJECT half: seed 1002 draws 0.889 over a source at 0.5 -- the floor leaves it exactly as drawn."""
    assert _attacks(1002, True) == _attacks(1002, False)


def check_a_2_2_at_16ths_reads_4_4_rates_and_nothing_else_moves() -> None:
    """The rates are read at the levels the grid holds the peer to: a 2/2 at 16ths reads 4/4's (the same sixteen
    slots). REJECT half: an 8th figure in 2/2, and every metre whose levels the figure leaves, read their own."""
    table = peer_rhythm_table()
    eighths = GestureCell(intervals=(2, -1, 2), durations=(_E8,) * 4)
    assert rate_metre(metre=(2, 2), cell=_CELL, table=table) == "4/4"
    assert rate_metre(metre=(2, 2), cell=eighths, table=table) == "2/2"
    for metre in ((4, 4), (3, 4), (6, 8), (3, 8)):
        assert rate_metre(metre=metre, cell=_CELL, table=table) == f"{metre[0]}/{metre[1]}", metre
