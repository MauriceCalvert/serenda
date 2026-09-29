"""The readers BEFORE the texture plan read the span's LEAD PART (docs/Tier3_Design/nvoice_parts.md S10.6 item 57; the
parts core's K5, which retired the rank roles they read before).

Three steps run before `planner.texture_plan` stamps a span's runner, so each reads the part the texture will seat as
its runner -- the span's owner part, `FigurationSpec.lead_part` -- directly: the one carrier comparison
(`register.span_frame.carrier_changes`, which the hand-over bars and the register events read), the figure register
trajectory's per-span seat (`planner.figure_register_trajectory.span_seat`) and the draw-time seat gate
(`realizer.spun_seat.cell_seats_spans`). Pinned: each reads the lead part itself, every expected value written by
hand (the seat targets read off the shipped file, `data/seat_targets/ear_approved_2v.yaml`, never restated).
Must-reject (E007): a span naming no lead part -- a Form that plans no owner schedule -- is refused by each, by name,
never seated on a guessed voice.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import FigurationSpec, GestureCell, Scoring
from common.seat_targets_load import load_seat_target_table
from common.testing.dto_builders import a_figuration_spec, a_grid, a_instrument, a_scoring
from common.testing.scoring_builders import a_keyboard_scoring
from planner.figure_register_trajectory import span_seat
from realizer.spun_seat import cell_seats_spans
from register.span_frame import carrier_changes, handover_bars

_TABLE = load_seat_target_table(name="ear_approved_2v")
_FIRST: int = dict(_TABLE.targets)["first_in_order"]
_FOUNDATION: int = dict(_TABLE.targets)["foundation"]
_CELL = GestureCell(intervals=(1, 1), durations=(Fraction(1, 4),) * 3)
# A cell reaching twelve diatonic steps above its root: the right hand (53-89) seats it, a hand of 48-55 never can.
_WIDE = GestureCell(intervals=(4, 4, 4), durations=(Fraction(1, 8),) * 4)


def _spun(*, start: int, bars: int, lead_part: int | None, cell: GestureCell = _CELL) -> FigurationSpec:
    return replace(a_figuration_spec(start_bar=start, bars=bars, lead_part=lead_part), spun_cell=cell)


# ---- the carrier comparison ---------------------------------------------------------------------------------

@pytest.mark.parametrize("prev, nxt, changes", [(0, 1, True), (1, 0, True), (0, 0, False), (1, 1, False),
                                               (2, 0, True)])
def check_the_carrier_changes_exactly_where_the_lead_parts_differ(prev: int, nxt: int, changes: bool) -> None:
    assert carrier_changes(prev=_spun(start=1, bars=2, lead_part=prev),
                           nxt=_spun(start=3, bars=2, lead_part=nxt)) is changes


@pytest.mark.parametrize("prev, nxt", [(None, 0), (0, None), (None, None)])
def check_a_carrier_change_with_a_span_naming_no_lead_part_is_refused(prev: int | None, nxt: int | None) -> None:
    with pytest.raises(AssertionError, match=(
            rf"the spans at bars 1 and 3 lead parts {prev} and {nxt}: a carrier change compares two spans' owner "
            rf"parts, so both must name one")):
        carrier_changes(prev=_spun(start=1, bars=2, lead_part=prev), nxt=_spun(start=3, bars=2, lead_part=nxt))


def check_the_handover_bars_are_the_last_bars_before_a_spun_carrier_swap() -> None:
    """Bars 1-2 soprano, 3-4 bass, 5-6 bass, 7-8 soprano: the swaps enter at bars 3 and 7, so bars 2 and 6 hand over.
    A spun span after a non-spun gap is no seam (the gap breaks the approach)."""
    spans = [_spun(start=1, bars=2, lead_part=0), _spun(start=3, bars=2, lead_part=1),
             _spun(start=5, bars=2, lead_part=1), _spun(start=7, bars=2, lead_part=0)]
    assert handover_bars(figurations=spans) == frozenset({2, 6})
    gapped = [spans[0], replace(spans[1], spun_cell=None), _spun(start=5, bars=2, lead_part=0)]
    assert handover_bars(figurations=gapped) == frozenset()


def check_the_handover_bars_refuse_adjacent_spun_spans_naming_no_lead_part() -> None:
    with pytest.raises(AssertionError, match="the spans at bars 1 and 3 lead parts None and None"):
        handover_bars(figurations=[_spun(start=1, bars=2, lead_part=None), _spun(start=3, bars=2, lead_part=None)])


# ---- the figure register trajectory's seat ----------------------------------------------------------------

@pytest.mark.parametrize("lead_part, target", [(0, _FIRST), (1, _FOUNDATION)])
def check_the_trajectory_seats_the_figure_on_the_lead_part_at_its_own_target(lead_part: int, target: int) -> None:
    """The runner is the lead part, its seat target its own part's, unlifted (the lift is a principal's), and a plain
    span's home is that target."""
    scoring = a_keyboard_scoring()
    runner, got, home, *_window = span_seat(spec=_spun(start=1, bars=1, lead_part=lead_part), scoring=scoring,
                                            seat_targets=_TABLE.on(scoring.formation))
    assert (runner, got, home) == (lead_part, target, target)


def check_the_trajectory_refuses_a_span_naming_no_lead_part() -> None:
    scoring = a_keyboard_scoring()
    with pytest.raises(AssertionError, match="span at bar 1 names no lead part, so no runner carries its figure"):
        span_seat(spec=_spun(start=1, bars=1, lead_part=None), scoring=scoring,
                  seat_targets=_TABLE.on(scoring.formation))


# ---- the draw-time seat gate --------------------------------------------------------------------------------

def _narrow_lower_hand() -> Scoring:
    return a_scoring(assignments={0: a_instrument(name="rh", sounding_low=53, sounding_high=89),
                                  1: a_instrument(name="lh", sounding_low=48, sounding_high=55)})


@pytest.mark.parametrize("lead_part, seats", [(0, True), (1, False)])
def check_the_seat_gate_reads_the_lead_parts_compass(lead_part: int, seats: bool) -> None:
    """The wide cell seats on the right hand and not on a lower hand of 48-55: the gate answers for the part the span
    names. Falsifiable against a gate that read a fixed voice: both rows answer alike."""
    scoring = _narrow_lower_hand()
    assert cell_seats_spans(cell=_WIDE, figurations=[_spun(start=1, bars=1, lead_part=lead_part, cell=_WIDE)],
                            harmonic_grid=a_grid(), scoring=scoring, bar_length=Fraction(1)) is seats


def check_the_seat_gate_refuses_a_spun_span_naming_no_lead_part() -> None:
    scoring = _narrow_lower_hand()
    with pytest.raises(AssertionError, match="spun span at bar 1 names no lead part, so no part carries its figure"):
        cell_seats_spans(cell=_WIDE, figurations=[_spun(start=1, bars=1, lead_part=None, cell=_WIDE)],
                         harmonic_grid=a_grid(), scoring=scoring, bar_length=Fraction(1))


def check_the_seat_gate_skips_a_span_with_no_spun_cell_whatever_it_names() -> None:
    """The accept half of the refusal: a non-spun span (the head-descent intro) takes no seat, lead part or none."""
    scoring = _narrow_lower_hand()
    bare = replace(_spun(start=1, bars=1, lead_part=None), spun_cell=None)
    assert cell_seats_spans(cell=_WIDE, figurations=[bare], harmonic_grid=a_grid(), scoring=scoring,
                            bar_length=Fraction(1)) is True
