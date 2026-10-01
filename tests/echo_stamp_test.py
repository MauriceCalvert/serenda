"""planner.echo_stamp: `echo` marked on a hand-off by CELL IDENTITY (docs/Tier3_Design/figure_memory.md S5; A.0 R27).

A turn that hands over is marked iff its first FULL statement is the outgoing turn's last full statement's drawn
cell and rhythm, whatever the runner: two parts stating one cell hand it on as an echo. Unmarked: a hand-off between
different rhythms (the same intervals, other durations), a hand-off into a span with no planned statement (a pedal),
a turn that hands nothing over, and any turn of a preset whose palette names no echo. Must-reject: a spun span the
runner plan never stamped (no line-plan door) is refused, never read as "no statement". A PHRASE BREATH (stage BR)
cuts the figure at its approach P: must reject a statement counted FULL across P, and a breath window recording a
statement that starts at or after P.
"""
from dataclasses import fields, replace
from fractions import Fraction

import pytest

from common.constants_breath import BREATH_CARRIER_RUNNER, BREATH_KIND_PHRASE, BREATH_MODE_APPROACH, BREATH_TIER_PLAIN
from common.constants_texture import HANDOFF_MARK_ECHO, OWNER_CAUSE_PHASE, SEAT_CLASS_RUNNER, SEAT_ROLE_RUNNER
from common.domain import FigurationSpec, GestureCell
from common.domain_breath import BreathSite, BreathTouch, PhraseBreath
from common.domain_line_plan import PlannedWindow, RunnerPlan
from common.domain_owner_schedule import OwnerSchedule, of_bars
from common.testing.dto_builders import a_figuration_spec, a_scoring, a_textured, a_variant
from planner.echo_stamp import stamp_echo

_BAR = Fraction(1)
_RUN = GestureCell(intervals=(1, 1, 1), durations=(Fraction(1, 4),) * 4)
_DOTTED = GestureCell(intervals=(1, 1, 1), durations=(Fraction(3, 8), Fraction(1, 8), Fraction(1, 4), Fraction(1, 4)))
_OWNERS: OwnerSchedule = of_bars(first_bar=1, owners=[0, 0, 1, 1], causes=[OWNER_CAUSE_PHASE] * 4)


def _span(*, start: int, part: int, cell: GestureCell | None, family: str = "spun_gesture",
          bars: int = 2) -> FigurationSpec:
    spec = replace(a_figuration_spec(start_bar=start, bars=bars, lead_part=part, gait_variant=a_variant()),
                   spun_cell=cell, figure_family=family)
    return a_textured(spec=spec, scoring=a_scoring())


def _window(bar: int) -> PlannedWindow:
    return PlannedWindow(klass=SEAT_CLASS_RUNNER, role=SEAT_ROLE_RUNNER, win_start=(bar - 1) * _BAR, win_end=bar * _BAR,
                         notes=(((bar - 1) * _BAR, Fraction(1, 4), 60, 1),), line=None,
                         runner=RunnerPlan(seat_midi=60, shift=0, opening=2, statements=(35,)))


def _doored(spans: list[FigurationSpec]) -> list[FigurationSpec]:
    """The spans with a runner door: one statement per spun bar of each span's runner."""
    door = {}
    for fg in (fg for fg in spans if fg.spun_cell is not None):
        door.setdefault(fg.texture.runner, {}).update({(b, 0): _window(b) for b in range(fg.start_bar,
                                                                                    fg.start_bar + fg.bars)})
    return [replace(fg, gait_variant=replace(fg.gait_variant, line_plan=door)) for fg in spans]


def _marks(spans: list[FigurationSpec], palette: tuple[str, ...] = (HANDOFF_MARK_ECHO,)) -> list[frozenset[str]]:
    return [t.mark for t in stamp_echo(owners=_OWNERS, figurations=spans, palette=palette, bar_length=_BAR).turns]


def check_a_hand_off_restating_the_drawn_cell_is_marked_echo() -> None:
    marks = _marks(_doored([_span(start=1, part=0, cell=_RUN), _span(start=3, part=1, cell=_RUN)]))
    assert marks == [frozenset(), frozenset({HANDOFF_MARK_ECHO})], "the first turn hands nothing over"


def check_another_rhythm_or_no_planned_statement_is_unmarked() -> None:
    other = _doored([_span(start=1, part=0, cell=_RUN), _span(start=3, part=1, cell=_DOTTED)])
    pedal = _doored([_span(start=1, part=0, cell=_RUN), _span(start=3, part=1, cell=None, family="pedal")])
    assert _marks(other) == _marks(pedal) == [frozenset(), frozenset()]


def check_a_palette_without_echo_marks_nothing() -> None:
    spans = _doored([_span(start=1, part=0, cell=_RUN), _span(start=3, part=1, cell=_RUN)])
    assert stamp_echo(owners=_OWNERS, figurations=spans, palette=(), bar_length=_BAR) is _OWNERS


_HANDED: OwnerSchedule = of_bars(first_bar=1, owners=[0, 1, 1, 1], causes=[OWNER_CAUSE_PHASE] * 4)


def _bar_1_breath(*, approach: Fraction, span: Fraction, release: Fraction) -> BreathTouch:
    """A plain breath in bar 1 ([0, 1)) landing *span* before the barline, its approach P at *approach*."""
    site = BreathSite(bar=1, kinds=frozenset({BREATH_KIND_PHRASE}), tier=BREATH_TIER_PLAIN, window_start=Fraction(0),
                      barline=_BAR, release=_BAR - release, landing=_BAR - span, arrival=None, approach=approach,
                      span=span, felt=Fraction(1, 4), seconds=Fraction(30), root_pc=0, upper_landing_pc=4,
                      dominant_root_pc=None)
    breath = PhraseBreath(**{f.name: getattr(site, f.name) for f in fields(BreathSite)}, motion=Fraction(30),
                          preferred_over=None)
    return BreathTouch(breath=breath, runner_mode=BREATH_MODE_APPROACH, carrier=BREATH_CARRIER_RUNNER,
                       runner_member=2, approach_rhythm=(Fraction(1, 8),), continuation_rhythm=None, slowed=False,
                       opening=2)


# P at the half bar, the landing at beat 3 on a one-felt-beat span: today's figure to P, the approach, the landing.
_CUT = (_bar_1_breath(approach=Fraction(1, 2), span=Fraction(1, 4), release=Fraction(1, 16)), (
    (Fraction(0), Fraction(1, 2), 60, 1), (Fraction(1, 2), Fraction(1, 4), 62, 2),
    (Fraction(3, 4), Fraction(3, 16), 64, 3)))
# P at the downbeat, the landing at the half bar: the breath alone, no statement of the figure left in the bar.
_WHOLE = (_bar_1_breath(approach=Fraction(0), span=Fraction(1, 2), release=Fraction(1, 8)), (
    (Fraction(0), Fraction(1, 2), 62, 2), (Fraction(1, 2), Fraction(3, 8), 64, 3)))


def _handed(*, breath: tuple[BreathTouch, tuple] | None, plan: RunnerPlan | None = None) -> list[FigurationSpec]:
    """Part 0's one-bar turn hands to part 1's three: one whole-bar statement a bar, bar 1 under *breath* (its touch
    and its window's notes) where given, its window recording *plan* (the statement at 0 where None)."""
    spans = _doored([_span(start=1, part=0, cell=_RUN, bars=1), _span(start=2, part=1, cell=_RUN, bars=3)])
    if breath is None:
        return spans
    door = {part: dict(held) for part, held in spans[0].gait_variant.line_plan.items()}
    door[0][(1, 0)] = replace(_window(1), breath=breath[0], notes=breath[1],
                              runner=_window(1).runner if plan is None else plan)
    return [replace(fg, gait_variant=replace(fg.gait_variant, line_plan=door)) for fg in spans]


def _handed_marks(spans: list[FigurationSpec]) -> list[frozenset[str]]:
    return [t.mark for t in stamp_echo(owners=_HANDED, figurations=spans, palette=(HANDOFF_MARK_ECHO,),
                                       bar_length=_BAR).turns]


def check_a_statement_cut_by_a_breath_is_not_full() -> None:
    """Must-reject a statement counted FULL across P: bar 1's statement starts before the breath's P but would end
    after it, so the outgoing turn holds no full statement and the hand-off is unmarked; unbreathed, it echoes."""
    assert _handed_marks(_handed(breath=None)) == [frozenset(), frozenset({HANDOFF_MARK_ECHO})]
    assert _handed_marks(_handed(breath=_CUT)) == [frozenset(), frozenset()]


def check_a_breath_window_recording_a_statement_from_p_is_refused() -> None:
    """Must-reject: P at the downbeat precedes the bar's one statement, so the window records none (the breath alone
    passes); one recorded there is a stale statement of the figure the breath replaced, and the tiling check refuses
    it."""
    assert _handed_marks(_handed(breath=_WHOLE, plan=RunnerPlan(seat_midi=60, shift=0, opening=None,
                                                                statements=()))) == [frozenset(), frozenset()]
    with pytest.raises(AssertionError, match="disagree with the cell's tiling before"):
        _handed_marks(_handed(breath=_WHOLE))


def check_a_spun_span_without_the_runner_door_is_refused() -> None:
    """Must-reject: fill 1 runs first; a door-less spun span is a planner-order defect, never 'no statement'."""
    with pytest.raises(AssertionError, match=r"reached the echo stamp with no line-plan door"):
        _marks([_span(start=1, part=0, cell=_RUN), _span(start=3, part=1, cell=_RUN)])
