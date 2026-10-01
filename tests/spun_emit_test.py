"""The render that EMITS the line plan (docs/Tier3_Design/figure_memory.md S6).

Pinned here, each with what it must reject:
- `realizer.spun_gesture.render_spun_span` sounds exactly its span's planned windows -- every sounding seat's, for
  the span's bars and no other -- spelled jointly and range-guarded, traces the span's `L2s` line, and returns the
  S7.5 lines of those windows (`realizer.spun_plan_trace`); a runner-alone span sounds its runner;
- it REFUSES a span whose carrier holds no door, and a span bar at which a sounding seat holds no window (L031: no
  plan-less spun path);
- the delegate (`realize_spun_delegate.spun_span_notes`) emits a spun span under its family's label (a runner-alone
  span under its own), keys every note with the span's key, and passes the lines through; it reads no seam carry and
  no seed (its signature takes none);
- a pedal span's emit (`realize_span.realize_span`) carries no line.
"""
import inspect
from dataclasses import replace
from fractions import Fraction

import pytest

from common.constants_texture import SEAT_CLASS_PRINCIPAL, SEAT_CLASS_RUNNER, SEAT_ROLE_COMPANION, SEAT_ROLE_RUNNER
from common.domain import FigurationSpec, GestureCell, Scoring
from common.domain_line_plan import Departure, LinePlan, LinePlanDoor, MemberRef, PlannedWindow, RawNote, RunnerPlan
from common.testing.dto_builders import a_figuration_spec, a_grid, a_slot, a_textured, a_variant
from common.testing.scoring_builders import a_keyboard_scoring
from realizer.realize_authored import authored_plan
from realizer.realize_span import realize_span
from realizer.realize_spun_delegate import spun_span_notes
from realizer.seam_carry import empty_carry
from realizer.spun_gesture import render_spun_span
from realizer.spun_plan_trace import plan_lines
from tracer import NullTracer

_SCORING: Scoring = a_keyboard_scoring()          # part 0 the soprano on v0, part 1 the bass on v1
_METRE: tuple[int, int] = (4, 4)
_CELL: GestureCell = GestureCell(intervals=(1, 1, -1), durations=(Fraction(1, 8),) * 4)
_GRID = a_grid(slots=tuple(a_slot(start=Fraction(b), end=Fraction(b + 1)) for b in range(3)))
_Q, _H = Fraction(1, 4), Fraction(1, 2)
# The planned notes per part and bar: the soprano runs (bar 2 a tail: no statement starts), the bass is the
# principal; bar 3 lies past the two-bar span, so the render must not sound it.
_RUNNER_NOTES: dict[int, tuple[RawNote, ...]] = {
    1: ((Fraction(0), _Q, 72, 1), (_Q, _Q, 74, 2), (_H, _H, 76, 3)),
    2: ((Fraction(1), Fraction(1), 72, 1),),
    3: ((Fraction(2), Fraction(1), 79, 5),)}
_PRINCIPAL_NOTES: dict[int, tuple[RawNote, ...]] = {
    1: ((Fraction(0), _H, 48, 1), (_H, _H, 52, 3)),
    2: ((Fraction(1), _H, 55, 5), (Fraction(3, 2), _H, 48, 1))}
_DEPARTED = LinePlan(family="spun_dialogue", solver="planned", residuals=(), departures=(Departure(
    onset=_H, reference_midi=50, planned_midi=52,
    cures=(MemberRef(onset=_H, voices=(0, 1), pitches=(74, 50, 76, 52)),)),))
_STANDS = LinePlan(family="spun_dialogue", solver="planned", departures=(), residuals=())


def _runner(bar: int) -> PlannedWindow:
    statements = () if bar == 2 else (9,)
    return PlannedWindow(
        klass=SEAT_CLASS_RUNNER, role=SEAT_ROLE_RUNNER, win_start=Fraction(bar - 1), win_end=Fraction(bar),
        notes=_RUNNER_NOTES[bar], line=None, runner=RunnerPlan(
            seat_midi=72, shift=0, opening=None if bar == 2 else 2, statements=statements))


def _principal(bar: int) -> PlannedWindow:
    return PlannedWindow(klass=SEAT_CLASS_PRINCIPAL, role=SEAT_ROLE_COMPANION, win_start=Fraction(bar - 1),
                         win_end=Fraction(bar), notes=_PRINCIPAL_NOTES[bar], runner=None,
                         line=_DEPARTED if bar == 1 else _STANDS)


def _door(*, alone: bool = False) -> dict[int, dict[tuple[int, int], PlannedWindow]]:
    door = {0: {(bar, 0): _runner(bar) for bar in (1, 2, 3)}}
    return door if alone else {**door, 1: {(bar, 0): _principal(bar) for bar in (1, 2)}}


def _span(*, door: "LinePlanDoor | None", alone: bool = False) -> FigurationSpec:
    """A two-bar soprano-led dialogue span, its texture stamped (the bass seated T on a solo) and *door* on its
    carrier, as the two fills stamp it."""
    variant = replace(a_variant(register_targets=(72, 72, 72)), line_plan=door)
    spec = replace(a_figuration_spec(bars=2, lead_part=0, gait_variant=variant), figure_family="spun_dialogue",
                   spun_cell=_CELL)
    return a_textured(spec=spec, scoring=_SCORING, tacet=alone)


class _Lines(NullTracer):
    def __init__(self) -> None:
        self.lines: list[str] = []

    def trace_decision(self, line: str) -> None:
        self.lines.append(line)


def _emit(spec: FigurationSpec, tracer: NullTracer | None = None):
    return render_spun_span(spec=spec, scoring=_SCORING, metre=_METRE, harmonic_grid=_GRID, label="SpunDialogue",
                            tracer=tracer or NullTracer())


def check_the_render_sounds_its_spans_planned_windows_and_states_their_lines() -> None:
    tracer = _Lines()
    door = _door()
    emit = _emit(_span(door=door), tracer)
    planned = sorted(((o, v, m) for v, held in ((0, _RUNNER_NOTES), (1, _PRINCIPAL_NOTES)) for bar in (1, 2)
                      for o, _d, m, _g in held[bar]), key=lambda n: (n[0], n[1]))
    assert [(n.onset, n.voice, n.pitch) for n in emit.notes] == planned, "the span's windows, bar 3's excluded"
    in_span = {part: {key: w for key, w in held.items() if key[0] < 3} for part, held in door.items()}
    assert emit.lines == plan_lines(windows=in_span, metre=_METRE) and len(emit.lines) == 3, emit.lines
    assert len(tracer.lines) == 1 and tracer.lines[0].startswith("L2s SpunDialogue bars 1-2 in C: cell (1, 1, -1)")
    assert tracer.lines[0].endswith("figure v0 over v1)"), tracer.lines[0]


def check_a_runner_alone_span_sounds_its_runner() -> None:
    tracer = _Lines()
    emit = _emit(_span(door=_door(alone=True), alone=True), tracer)
    assert {n.voice for n in emit.notes} == {0} and len(emit.notes) == 4
    assert tracer.lines[0].endswith("figure v0 alone (v1 tacet))"), tracer.lines[0]


def check_a_span_with_no_door_is_refused() -> None:
    """Must-reject (L031): no plan-less spun path."""
    with pytest.raises(AssertionError, match="SpunDialogue span at bar 1 carries no line plan"):
        _emit(_span(door=None))


def check_a_sounding_seat_with_no_window_at_a_span_bar_is_refused() -> None:
    """Must-reject: the bass sounds (no solo) but its plan holds no window at bar 2."""
    door = _door()
    del door[1][(2, 0)]
    with pytest.raises(AssertionError, match=r"a sounding seat has no planned window at bars \{'v1': \[2\]\}"):
        _emit(_span(door=door))


def check_the_delegate_emits_under_the_familys_label_and_keys_every_note() -> None:
    """The delegate's emit is the render's under the family's label, every note keyed with the span's key; a
    runner-alone span is emitted under the runner-alone label."""
    spec = _span(door=_door())
    tracer = _Lines()
    emit = spun_span_notes(spec=spec, scoring=_SCORING, metre=_METRE, harmonic_grid=_GRID, tracer=tracer)
    plain = _emit(spec)
    assert emit.lines == plain.lines and tracer.lines[0].startswith("L2s SpunDialogue bars 1-2")
    assert [replace(n, local_key=None) for n in emit.notes] == list(plain.notes)
    assert {n.local_key for n in emit.notes} == {"C"}
    alone = _Lines()
    spun_span_notes(spec=_span(door=_door(alone=True), alone=True), scoring=_SCORING, metre=_METRE,
                    harmonic_grid=_GRID, tracer=alone)
    assert alone.lines[0].startswith("L2s SpunRunnerAlone bars 1-2"), alone.lines[0]


def check_neither_the_delegate_nor_the_render_reads_a_carry_or_a_seed() -> None:
    """The emitted render reads the plan and nothing else (S6): no seam carry and no companion seed reach it.
    Must-reject: the read names a taker that still accepts one."""
    def takers(fn) -> set[str]:
        return set(inspect.signature(fn).parameters) & {"carry", "seed", "seed_pos", "second_voice"}

    assert takers(spun_span_notes) == set() and takers(render_spun_span) == set()

    def old(*, spec: FigurationSpec, carry: object, seed: object) -> None:
        return None

    assert takers(old) == {"carry", "seed"}


def check_a_pedal_spans_emit_carries_no_line() -> None:
    spec, resolved = authored_plan(spec=a_figuration_spec(start_bar=1, bars=4), scoring=_SCORING)
    emit = realize_span(
        spec=spec, resolved=resolved, scoring=_SCORING, bar_length=Fraction(1), metre=_METRE,
        harmonic_grid=a_grid(slots=(a_slot(end=Fraction(4)),)), carry=empty_carry(voice_count=2))
    assert emit.notes and emit.lines == ()
