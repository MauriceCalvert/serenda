"""The line-plan door's stamp and completeness (planner/spun_line_door.py; docs/Tier3_Design/figure_memory.md S3.5).

A five-bar plan on a grid whose bar 2 splits at the half: a spun span (bars 1-2, runner v0), a carrier swap (bar 3,
runner v1), a D.solo span (bar 4, its principal T) and a pedal span (bar 5). The domain of each class is stated
literally; the full door passes both fills' asserts, and the stamp puts it, read-only, on every span. MUST-REJECT
(FM S6, E007), each one change to the full door: a missing (bar, w), an extra window, a principal window on a
runner-alone span, a class or role off the `SeatRole`, bounds off the final grid, two windows of one (part, bar)
with different shifts. A phrase breath on both parts' windows (stage BR.1) is no window of its own; a principal window
holding its landing that does not land jointly is refused.
"""
import re
from collections.abc import Callable
from dataclasses import replace
from fractions import Fraction

import pytest

from common.constants_figuration import FIGURE_FAMILY_DIALOGUE, FIGURE_FAMILY_PEDAL
from common.domain import FigurationSpec, HarmonicGrid, HarmonicSlot
from common.domain_line_plan import LinePlan, PlannedWindow, RunnerPlan
from common.domain_span_texture import seated_texture
from common.testing.dto_builders import a_variant
from planner.spun_line_door import assert_filled, spun_windows, stamp_door
from tests.breath_window_fixture import COMMA, a_touch

_BL = Fraction(1)
_HALF = _BL / 2


def _slot(start: Fraction, end: Fraction, root: int, pcs: set[int]) -> HarmonicSlot:
    return HarmonicSlot(start=start, end=end, local_key="C", function="T", numeral="I", root_pc=root,
                        chord_pcs=frozenset(pcs), raised_natural_pcs=frozenset(), is_dominant_prep=False)


_GRID = HarmonicGrid(slots=(
    _slot(Fraction(0), _BL, 0, {0, 4, 7}), _slot(_BL, _BL + _HALF, 5, {5, 9, 0}),
    _slot(_BL + _HALF, 2 * _BL, 7, {7, 11, 2}), _slot(2 * _BL, 3 * _BL, 7, {7, 11, 2}),
    _slot(3 * _BL, 4 * _BL, 0, {0, 4, 7}), _slot(4 * _BL, 5 * _BL, 0, {0, 4, 7})))


def _span(*, start: int, bars: int, runner: int, family: str = FIGURE_FAMILY_DIALOGUE,
          solo: bool = False) -> FigurationSpec:
    pedal: bool = family == FIGURE_FAMILY_PEDAL
    texture = seated_texture(runner=runner, principal=1 - runner, family=family, cause="solo" if solo else "spin",
                             principal_tacet=solo, runner_target=72 if runner == 0 else 48,
                             principal_target=48 if runner == 0 else 72, runner_above=runner == 0,
                             holder_by_bar=("drone",) * bars if pedal else (), phrase_index=3 if pedal else None,
                             drawn_at_bar=start if pedal else None)
    return FigurationSpec(start_bar=start, bars=bars, from_key="C", progression=(1,) * bars, figure_family=family,
                          texture=texture, lead_part=runner, gait_variant=a_variant(register_targets=(60,) * 5))


_SPANS: list[FigurationSpec] = [_span(start=1, bars=2, runner=0), _span(start=3, bars=1, runner=1),
                                _span(start=4, bars=1, runner=0, solo=True),
                                _span(start=5, bars=1, runner=0, family=FIGURE_FAMILY_PEDAL)]
_BOUNDS: dict[tuple[int, int], tuple[Fraction, Fraction]] = {
    (1, 0): (Fraction(0), _BL), (2, 0): (_BL, _BL + _HALF), (2, 1): (_BL + _HALF, 2 * _BL),
    (3, 0): (2 * _BL, 3 * _BL), (4, 0): (3 * _BL, 4 * _BL), (5, 0): (4 * _BL, 5 * _BL)}
_RUNNER_KEYS: dict[int, list[tuple[int, int]]] = {0: [(1, 0), (2, 0), (2, 1), (4, 0)], 1: [(3, 0)]}
_PRINCIPAL_KEYS: dict[int, list[tuple[int, int]]] = {1: [(1, 0), (2, 0), (2, 1)], 0: [(3, 0)]}


def _window(*, key: tuple[int, int], klass: str = "runner", role: str | None = None, shift: int = 0,
            bounds: tuple[Fraction, Fraction] | None = None) -> PlannedWindow:
    start, end = bounds or _BOUNDS[key]
    runner: bool = klass == "runner"
    return PlannedWindow(
        klass=klass, role=role or ("R" if runner else "C"), win_start=start, win_end=end,
        notes=((start, end - start, 64, 3),),
        runner=RunnerPlan(seat_midi=60 + 12 * shift, shift=shift, opening=2, statements=(16,)) if runner else None,
        line=None if runner else LinePlan(family=FIGURE_FAMILY_DIALOGUE, solver="planned", departures=(),
                                          residuals=()))


def _door() -> dict[int, dict[tuple[int, int], PlannedWindow]]:
    door: dict[int, dict[tuple[int, int], PlannedWindow]] = {0: {}, 1: {}}
    for part, keys in _RUNNER_KEYS.items():
        door[part].update({key: _window(key=key) for key in keys})
    for part, keys in _PRINCIPAL_KEYS.items():
        door[part].update({key: _window(key=key, klass="principal") for key in keys})
    return door


def _assert_both(door: dict[int, dict[tuple[int, int], PlannedWindow]]) -> None:
    for klass in ("runner", "principal"):
        assert_filled(door=door, figurations=_SPANS, klass=klass, harmonic_grid=_GRID, bar_length=_BL)


@pytest.mark.parametrize("klass, keys, role", [("runner", _RUNNER_KEYS, "R"), ("principal", _PRINCIPAL_KEYS, "C")])
def check_the_domain_is_every_sounding_seat_at_every_window(
        klass: str, keys: dict[int, list[tuple[int, int]]], role: str) -> None:
    """The split bar gives two windows; the D.solo's T principal and the pedal span give none."""
    domain = spun_windows(figurations=_SPANS, klass=klass, harmonic_grid=_GRID, bar_length=_BL)
    assert domain == {part: {key: (klass, role, *_BOUNDS[key]) for key in found} for part, found in keys.items()}


def check_the_full_door_is_filled_for_both_classes() -> None:
    _assert_both(_door())


def check_the_stamp_puts_one_read_only_door_on_every_span() -> None:
    stamped = stamp_door(figurations=_SPANS, door=_door())
    doors = [fg.gait_variant.line_plan for fg in stamped]
    assert len(stamped) == len(_SPANS) and all(door is doors[0] for door in doors)
    assert doors[0][1][(3, 0)].klass == "runner" and stamped[3].figure_family == FIGURE_FAMILY_PEDAL
    with pytest.raises(TypeError):
        doors[0][0][(9, 0)] = doors[0][0][(1, 0)]


def _drop(door: dict, part: int, key: tuple[int, int]) -> None:
    del door[part][key]


_REJECTS: list[tuple[str, Callable[[dict], None], str]] = [
    ("a missing (bar, w)", lambda d: _drop(d, 0, (2, 1)), "line plan v0: runner windows missing [(2, 1)], extra []"),
    ("an extra window", lambda d: d[1].update({(5, 0): _window(key=(5, 0))}),
     "line plan v1: runner windows missing [], extra [(5, 0)]"),
    ("a principal window on a runner-alone span", lambda d: d[1].update({(4, 0): _window(key=(4, 0),
                                                                                         klass="principal")}),
     "line plan v1: principal windows missing [], extra [(4, 0)]"),
    ("a class off the SeatRole", lambda d: d[1].update({(1, 0): _window(key=(1, 0))}),
     "line plan v1: runner windows missing [], extra [(1, 0)]"),
    ("a role off the SeatRole", lambda d: d[0].update({(1, 0): _window(key=(1, 0), role="C")}),
     "line plan v0: runner windows (held, the seat and grid's) disagree: {(1, 0): (('runner', 'C'"),
    ("bounds off the final grid", lambda d: d[0].update({(2, 0): _window(key=(2, 0), bounds=(_BL, 2 * _BL))}),
     "line plan v0: runner windows (held, the seat and grid's) disagree: {(2, 0): (('runner', 'R', Fraction(1, 1), "
     "Fraction(2, 1))"),
    ("two shifts in one (part, bar)", lambda d: d[0].update({(2, 1): _window(key=(2, 1), shift=1)}),
     "a bar's runner windows hold one octave shift, (part, bar) -> shifts {(0, 2): [0, 1]}"),
]


@pytest.mark.parametrize("mutate, message", [(m, msg) for _, m, msg in _REJECTS], ids=[i for i, _, _ in _REJECTS])
def check_the_door_rejects(mutate: Callable[[dict], None], message: str) -> None:
    door = _door()
    mutate(door)
    with pytest.raises(AssertionError, match=re.escape(message)):
        _assert_both(door)


_COMMA = a_touch(kind=COMMA)


def _breathed(window: PlannedWindow, *, landing: bool) -> PlannedWindow:
    """*window* carrying bar 2's comma (P = 1, the landing at 3/2 released at 15/8), its landing note written where
    it holds the landing."""
    notes = ((window.win_start, Fraction(3, 8), 64, 3),) if landing else window.notes
    return replace(window, notes=notes, breath=_COMMA)


def check_a_breath_on_both_parts_windows_is_no_window_of_its_own() -> None:
    """Stage BR.1: the runner's and the principal's windows of bar 2 carry the same breath (fill 2 copies it): the door
    stays complete, the stamp keeps the breath; must reject a principal window holding the landing that does not land
    jointly (broken past the release)."""
    door = _door()
    for part in (0, 1):
        door[part][(2, 0)] = _breathed(door[part][(2, 0)], landing=False)
        door[part][(2, 1)] = _breathed(door[part][(2, 1)], landing=True)
    _assert_both(door)
    stamped = stamp_door(figurations=_SPANS, door=door)[0].gait_variant.line_plan
    assert stamped[1][(2, 1)].breath is stamped[0][(2, 1)].breath is _COMMA
    assert stamped[1][(2, 1)].klass == "principal"
    with pytest.raises(AssertionError, match="does not sound there unbroken to the release"):
        replace(door[1][(2, 1)], notes=((Fraction(3, 2), Fraction(1, 2), 64, 3),))


def check_the_stamp_refuses_a_span_with_no_carrier() -> None:
    with pytest.raises(AssertionError, match="with no gait_variant"):
        stamp_door(figurations=[replace(_SPANS[0], gait_variant=None)], door=_door())
