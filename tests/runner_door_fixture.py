"""Fill 1's line-plan door, stated by hand for the register tests (docs/Tier3_Design/figure_memory.md S3.4, S3.5).

The register plan seats every spun walk against the runner's PLANNED root, read from the door
(`register.support_seat.planned_runner_root`: `runner_roots`, A1's hook, the later-window lane, the support seat), so
a hand-built spun span reaching the register plan must carry the door fill 1 stamps in compose. `with_runner_door`
plans each spun span's runner window at its trajectory seat (`register.support_seat.figure_seat`, the seat fill 1
shifts) with no octave shift -- the root the register fixtures were written against -- one door on every span's
carrier, as the fills stamp it. `planned_at` states the door outright, window by window, for a fixture that plans a
shifted root.
"""
from collections.abc import Mapping
from dataclasses import replace
from fractions import Fraction

from common.constants_texture import SEAT_CLASS_RUNNER, SEAT_ROLE_RUNNER
from common.domain import FigurationSpec, HarmonicGrid, Scoring
from common.domain_line_plan import PlannedWindow, RunnerPlan
from register.chord_window import bar_windows
from register.seat_window import cell_reach
from register.skeleton import key_pos_midi
from register.span_frame import texture_of
from register.support_seat import figure_seat

# One statement's anchor: the register plan reads the seat alone, never the statement.
_ANCHORS: tuple[int, ...] = (0,)
_THIRD: int = 2


def runner_window(*, start: Fraction, end: Fraction, root: int, shift: int = 0) -> PlannedWindow:
    """One runner window planned at *root* (MIDI) on its bar's *shift*, sounding its root for the whole window."""
    return PlannedWindow(klass=SEAT_CLASS_RUNNER, role=SEAT_ROLE_RUNNER, win_start=start, win_end=end, line=None,
                         notes=((start, end - start, root, 1),), runner=RunnerPlan(
                             seat_midi=root, shift=shift, opening=_THIRD, statements=_ANCHORS))


def _stamped(figurations: list[FigurationSpec],
             door: Mapping[int, Mapping[tuple[int, int], PlannedWindow]]) -> list[FigurationSpec]:
    return [fg if fg.gait_variant is None else replace(fg, gait_variant=replace(fg.gait_variant, line_plan=door))
            for fg in figurations]


def with_runner_door(*, figurations: list[FigurationSpec], grid: HarmonicGrid, bar_length: Fraction,
                     scoring: Scoring) -> list[FigurationSpec]:
    """*figurations* with every spun span's runner windows planned at their trajectory seat, shift 0."""
    door: dict[int, dict[tuple[int, int], PlannedWindow]] = {}
    for spec in (fg for fg in figurations if fg.spun_cell is not None):
        runner = texture_of(spec=spec).runner
        up, down = cell_reach(spec.spun_cell.intervals)
        midi = key_pos_midi(spec.from_key)
        for bar in range(spec.start_bar, spec.start_bar + spec.bars):
            for w, window in enumerate(bar_windows(bar=bar, bar_length=bar_length, grid=grid)):
                root = midi(figure_seat(slot=window.slot, spec=spec, bar=bar, frame_key=spec.from_key,
                                        fig_inst=scoring.assignments[runner], up=up, down=down))
                door.setdefault(runner, {})[(bar, w)] = runner_window(start=window.win_start, end=window.win_end,
                                                                      root=root)
    return _stamped(figurations, door)


def planned_at(spec: FigurationSpec, *, windows: Mapping[tuple[int, int], tuple[Fraction, Fraction, int, int]]
               ) -> FigurationSpec:
    """*spec* carrying a door whose runner windows are stated outright: (bar, w) -> (start, end, root, shift)."""
    runner = texture_of(spec=spec).runner
    door = {runner: {key: runner_window(start=start, end=end, root=root, shift=shift)
                     for key, (start, end, root, shift) in windows.items()}}
    (stamped,) = _stamped([spec], door)
    return stamped
