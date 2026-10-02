"""planner.phrase_breath_runner and the runner plan's breath windows (the BR design's S4, S4.3, S4.4, S6), on the
hand-built two-bar span of tests/breath_runner_fixture.py.

- dispatch per tier and side: a runner below HOLDS at a comma (the principal carries), above it walks the approach;
  the plain breath lands on the third above, the root below; `BreathTouch` carries the approach rhythm, and the
  continuation's at a thinning comma alone;
- fill 1 writes every window the breath touches -- it overlaps [P, barline) -- and only those: today's figure built
  with its limit at P, then the breath's notes; its `RunnerPlan` records only the statements starting before P (a
  window starting at or after P records none); the landing window holds the joint landing;
- the RESIDUAL: a runner whose one approach note IS its landing lands at P and holds, the principal carrying -- in one
  window, under a principal that can carry; MUST REJECT (synthetic, L030 naming the fix) the residual across a window
  boundary, and under a held family or the parallel shadow.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.constants_breath import (
    BREATH_CARRIER_PRINCIPAL,
    BREATH_CARRIER_RUNNER,
    BREATH_MEMBER_ROOT,
    BREATH_MEMBER_THIRD,
    BREATH_MODE_APPROACH,
    BREATH_MODE_HOLD,
    BREATH_MODE_LANDS_AT_P,
)
from common.constants_figuration import FIGURE_FAMILY_GESTURE, FIGURE_FAMILY_PARALLEL, FIGURE_FAMILY_SUSPENSION
from common.domain_line_plan import PlannedWindow
from common.testing.dto_builders import a_brief
from planner.phrase_breath_approach import approach_rhythm
from planner.phrase_breath_runner import RunnerBreath, runner_breath, touches
from planner.phrase_breath_seat import anchor
from planner.spun_runner_geometry import rotation, today_notes
from planner.spun_runner_plan import plan_spun_runners
from tests import breath_runner_fixture as fx

_ROTATION: str = "runner_companions_2v"
_QUARTER: Fraction = Fraction(1, 4)


@pytest.mark.parametrize("kind, lead, mode, member", [
    (fx.COMMA, fx.SOPRANO, BREATH_MODE_APPROACH, BREATH_MEMBER_ROOT),
    (fx.COMMA, fx.BASS, BREATH_MODE_HOLD, BREATH_MEMBER_ROOT),
    (fx.THINNING, fx.SOPRANO, BREATH_MODE_APPROACH, BREATH_MEMBER_THIRD),
    (fx.THINNING, fx.BASS, BREATH_MODE_HOLD, BREATH_MEMBER_ROOT),
    (fx.PLAIN, fx.SOPRANO, BREATH_MODE_APPROACH, BREATH_MEMBER_THIRD),
    (fx.PLAIN, fx.BASS, BREATH_MODE_APPROACH, BREATH_MEMBER_ROOT),
])
def check_each_tier_and_side_resolves_its_mode_carrier_and_member(kind: str, lead: int, mode: str,
                                                                  member: int) -> None:
    got = runner_breath(breath=fx.breath(kind=kind), parts=fx.windows(kind=kind, lead=lead), entries={})
    touch = got.touch
    assert (got.part, touch.runner_mode, touch.runner_member) == (lead, mode, member)
    assert touch.carrier == (BREATH_CARRIER_RUNNER if mode == BREATH_MODE_APPROACH else BREATH_CARRIER_PRINCIPAL)
    assert touch.approach_rhythm == approach_rhythm(cell=fx.SEMIQUAVERS, felt=fx.FELT)
    assert (touch.continuation_rhythm is not None) == (kind == fx.THINNING)
    assert [n[0] for n in got.notes] == sorted(n[0] for n in got.notes) and got.notes[0][0] == touch.breath.approach


def _door(*, kind: str, lead: int, breath_span: Fraction = Fraction(1, 2)) -> dict[tuple[int, int], PlannedWindow]:
    spans = [fx.span(lead=lead)]
    out = plan_spun_runners(figurations=spans, harmonic_grid=fx.GRIDS[kind], scoring=fx.SCORING,
                            brief=replace(a_brief(metre=fx.METRE), texture=_ROTATION), seats=fx.ONE_SEAT,
                            breaths=(fx.breath(kind=kind, span_wholes=breath_span),))
    return dict(out[0].gait_variant.line_plan[lead])


@pytest.mark.parametrize("kind", [fx.COMMA, fx.THINNING, fx.PLAIN])
def check_fill_1_writes_the_touched_windows_alone_each_carrying_the_breath(kind: str) -> None:
    """Bar 1's window is today's, untouched; every window of bar 2 overlaps [P, barline) and carries the breath; the
    landing window holds the joint landing (`PlannedWindow`'s own invariant); a window starting at P records no
    statement of the figure the breath replaced."""
    door = _door(kind=kind, lead=fx.SOPRANO)
    breath = fx.breath(kind=kind)
    assert door[(1, 0)].breath is None
    bar2 = [w for (bar, _w), w in door.items() if bar == 2]
    assert bar2 and all(w.breath is not None and w.breath.breath == breath for w in bar2)
    assert all(w.runner.opening is None and w.runner.statements == () for w in bar2 if w.win_start >= breath.approach)


def check_a_window_holding_p_keeps_todays_figure_before_p_and_its_statements_before_p_only() -> None:
    """The plain landing at 7/4 (a one-felt-beat span): P = 3/2 inside the tonic bar's window, whose statements start
    at 1, 5/4, 3/2 and 7/4 -- the plan records the first two; the notes before P are today's builder's with its limit
    at P, the rest the breath's."""
    door = _door(kind=fx.PLAIN, lead=fx.SOPRANO, breath_span=_QUARTER)
    window = door[(2, 0)]
    breath = fx.breath(kind=fx.PLAIN, span_wholes=_QUARTER)
    rw = fx.windows(kind=fx.PLAIN, lead=fx.SOPRANO)[fx.SOPRANO][1]
    rot = rotation(rw, 0, window.runner.opening)
    assert window.runner.statements == (rot[0], rot[1 % len(rot)])
    before = [n for n in window.notes if n[0] < breath.approach]
    assert before == sorted(today_notes(rw, 0, window.runner.opening, breath.approach), key=lambda n: n[0])
    got = runner_breath(breath=breath, parts=fx.windows(kind=fx.PLAIN, lead=fx.SOPRANO), entries={})
    assert window.notes[len(before):] == got.notes and all(o + d <= breath.approach for o, d, _m, _g in before)


def check_touches_is_the_overlap_of_p_to_the_barline() -> None:
    breath = fx.breath(kind=fx.COMMA)
    rws = fx.windows(kind=fx.COMMA, lead=fx.SOPRANO)[fx.SOPRANO]
    assert [touches(breath, rw) for rw in rws] == [False, True, True]


def check_a_breath_without_its_runners_windows_is_refused() -> None:
    """Must-reject (L030): no runner window holds the landing; the window holding P is not the runner's (another
    part's turn, which the placement's suitability refuses first)."""
    breath = fx.breath(kind=fx.COMMA)
    with pytest.raises(AssertionError, match="0 runner windows hold the breath's landing"):
        runner_breath(breath=breath, parts={}, entries={})
    landing_only = {part: [rw for rw in rws if rw.bounds[0] <= breath.landing < rw.bounds[1]]
                    for part, rws in fx.windows(kind=fx.COMMA, lead=fx.SOPRANO).items()}
    with pytest.raises(AssertionError, match="lies in no window of the runner"):
        runner_breath(breath=breath, parts=landing_only, entries={})


def _residual(*, kind: str, family: str | None = None, lead: int = fx.SOPRANO) -> RunnerBreath:
    return runner_breath(breath=fx.breath(kind=kind, span_wholes=_QUARTER),
                         parts=fx.windows(kind=kind, lead=lead, cell=fx.CROTCHETS, family=family), entries={})


def check_a_one_note_approach_on_its_landing_lands_at_p_and_holds() -> None:
    """The crotchet cell over a one-felt-beat approach: its one note opens on the third, which IS its landing: it
    lands at P and holds to the release; the principal carries."""
    got = _residual(kind=fx.PLAIN)
    b = got.touch.breath
    rw = fx.windows(kind=fx.PLAIN, lead=fx.SOPRANO, cell=fx.CROTCHETS)[fx.SOPRANO][1]
    third = rw.frame.pos_midi(anchor(rw, 0, BREATH_MEMBER_THIRD))
    assert (got.touch.runner_mode, got.touch.carrier) == (BREATH_MODE_LANDS_AT_P, BREATH_CARRIER_PRINCIPAL)
    assert [n[:3] for n in got.notes] == [(b.approach, b.release - b.approach, third)]


def check_the_residual_across_a_window_boundary_is_refused() -> None:
    """Must-reject: P lies in the window before W's start, so its held note would cross W's start and leave W
    empty; the refusal names the fix."""
    with pytest.raises(AssertionError, match="the approach window is shorter than a felt beat -- the phrase end's "
                                             "approach needs its own window, or the phrase end is unsuitable"):
        _residual(kind=fx.SPLIT)


@pytest.mark.parametrize("family, lead", [(FIGURE_FAMILY_GESTURE, fx.SOPRANO), (FIGURE_FAMILY_SUSPENSION, fx.SOPRANO),
                                          (FIGURE_FAMILY_PARALLEL, fx.BASS)])
def check_the_residual_under_a_principal_that_cannot_carry_is_refused(family: str, lead: int) -> None:
    """Must-reject: the held support and the suspension hold, the shadow has no figure to shadow over a held note
    (a bass runner: it opens on its root, which is its landing; an upper parallel figure opens on the root and lands
    on the third, so it never meets the residual)."""
    assert _residual(kind=fx.PLAIN, lead=lead).touch.runner_mode == BREATH_MODE_LANDS_AT_P
    with pytest.raises(AssertionError, match="cannot carry the approach over P"):
        _residual(kind=fx.PLAIN, family=family, lead=lead)
