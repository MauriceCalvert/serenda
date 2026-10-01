"""Fill 2's chain and L over it (planner/spun_line_solve.py; docs/Tier3_Design/figure_memory.md S4.1, S4.3).

- The chain breaks at a pedal span, at a T span (no principal line), and at a gap between spans; adjacent spun
  spans with sounding principals join one segment, across a carrier swap too.
- Before a shadow span of the SAME part, L holds G's last note (the shadow's octave joins it); after a carrier swap
  nothing is held.
- L over a segment writes back as notes, departures and residuals: the planted metric-parallel member of the kernel's
  own fixture (G = 65 67 under 72 74) is cured at the later onset, and the window records the departure (G's 67, L's
  69) with the member it cures; with no other candidate the member stands, as its window's residual.
"""
from dataclasses import replace
from fractions import Fraction

from common.constants_figuration import FIGURE_FAMILY_GESTURE, FIGURE_FAMILY_PARALLEL, FIGURE_FAMILY_PEDAL
from common.domain import FigurationSpec
from common.domain_line_plan import Departure, MemberRef, Residual
from common.domain_span_texture import seated_texture
from common.testing.dto_builders import a_figuration_spec, a_grid
from planner.line_kernel import Layer, fixed_layer, greedy_line
from planner.line_kernel_types import Place
from planner.spun_line_solve import _chain, plan_segment, segments
from planner.spun_line_span import SpanLine
from tests.line_kernel_test import Q, Synth, window

_ZERO: Fraction = Fraction(0)


def _spec(start: int, bars: int = 1, *, runner: int = 0, family: str = FIGURE_FAMILY_GESTURE) -> FigurationSpec:
    texture = seated_texture(runner=runner, principal=1 - runner, family=family, cause="spin", principal_tacet=False,
                             runner_target=72, principal_target=48, runner_above=runner == 0)
    return replace(a_figuration_spec(start_bar=start, bars=bars), figure_family=family, texture=texture)


def _line(*, part: int = 1, family: str = FIGURE_FAMILY_GESTURE, layers: tuple[Layer, ...] = (),
          notes: dict | None = None) -> SpanLine:
    return SpanLine(part=part, family=family, role="C", texture=_spec(1, runner=1 - part, family=family).texture,
                    fixed=family == FIGURE_FAMILY_PARALLEL, notes=notes or {}, bounds={}, layers=layers)


def check_the_chain_breaks_at_a_pedal_a_tacet_span_and_a_gap() -> None:
    # Bars 1-3 join (a swap at 3); 4 is a pedal; 6 a D.solo (no line); 9 follows a gap at 8.
    pedal = replace(a_figuration_spec(start_bar=4, bars=1), figure_family=FIGURE_FAMILY_PEDAL)
    figurations = [_spec(1, 2), _spec(3, runner=1), pedal, _spec(5), _spec(6), _spec(7), _spec(9)]
    lines = {bar: _line() for bar in (1, 3, 5, 7, 9)}
    runs = segments(figurations=figurations, lines=lines)
    assert [[spec.start_bar for spec, _line in run] for run in runs] == [[1, 3], [5], [7], [9]]


def _shadow(part: int) -> SpanLine:
    place = Place(part=part, bar=2, onset=Fraction(1), end=Fraction(5, 4), window=(2, 0), quality=frozenset(),
                  seventh=None)
    return _line(part=part, family=FIGURE_FAMILY_PARALLEL, layers=(fixed_layer(place=place, pick=64, midi=64),))


def check_g_s_last_note_before_a_same_part_shadow_is_held() -> None:
    planned = greedy_line(adapter=Synth(), windows=[window(bar=1, part=1, start=_ZERO, cands=((65,), (67, 69)))])
    held = _chain([(_spec(1), _line(layers=planned)), (_spec(2), _shadow(part=1))])
    assert [lay.held for lay in held] == [False, True, True]
    swapped = _chain([(_spec(1), _line(layers=planned)), (_spec(2, runner=1), _shadow(part=0))])
    assert [lay.held for lay in swapped] == [False, False, True]


def check_l_over_a_segment_writes_its_departures_back() -> None:
    planned = greedy_line(adapter=Synth(), windows=[window(bar=1, part=1, start=_ZERO, cands=((65, 64), (67, 69, 64)))])
    g = {(1, 0): ((_ZERO, Q, 65, 3), (Q, Q, 67, 5))}
    runner = {0: {(1, 0): ((_ZERO, Q, 72, 1), (Q, Q, 74, 2))}}
    (notes, departs, residuals), = plan_segment(run=[(_spec(1), _line(layers=planned, notes=g))], sounded=runner,
                                                metre=(4, 4), grid=a_grid())
    assert notes == {(1, 0): ((_ZERO, Q, 65, 3), (Q, Q, 69, 69 % 7 + 1))}
    fifths = MemberRef(onset=Q, voices=(0, 1), pitches=(72, 65, 74, 67))
    assert departs == {(1, 0): (Departure(onset=Q, reference_midi=67, planned_midi=69, cures=(fifths,)),)}
    assert residuals == {}


def check_a_member_l_keeps_is_written_back_as_its_windows_residual() -> None:
    """The same member with no other candidate: it stands, charged to the window of its latest planned note, blocked by
    the hard filters (`compass`)."""
    planned = greedy_line(adapter=Synth(), windows=[
        window(bar=1, part=1, start=_ZERO, cands=((65,),)), window(bar=1, part=1, w=1, start=Q, cands=((67,),))])
    g = {(1, 0): ((_ZERO, Q, 65, 3),), (1, 1): ((Q, Q, 67, 5),)}
    runner = {0: {(1, 0): ((_ZERO, Q, 72, 1),), (1, 1): ((Q, Q, 74, 2),)}}
    (_notes, departs, residuals), = plan_segment(run=[(_spec(1), _line(layers=planned, notes=g))], sounded=runner,
                                                 metre=(4, 4), grid=a_grid())
    fifths = MemberRef(onset=Q, voices=(0, 1), pitches=(72, 65, 74, 67))
    assert departs == {} and residuals == {(1, 1): (Residual(member=fifths, blocked_by="compass"),)}
