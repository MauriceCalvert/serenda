"""Admit spun runner seats against the support's hard rows before fill 1."""

from collections.abc import Mapping
from dataclasses import replace
from fractions import Fraction

from common.constants_figuration import SPUN_FIGURE_FAMILIES
from common.domain import FigurationSpec, HarmonicGrid, Scoring
from common.domain_register import RegisterFrame
from planner.figure_register_trajectory import BarSeat
from planner.register_spun_support_seats import WALK_REACH, spun_support_bar
from register.chord_window import bar_windows
from planner.spun_runner_geometry import runner_frame, runner_window
from register.span_frame import texture_of
from theory.metre import bar_length as metre_length


def _set_target(spec: FigurationSpec, bar: int, midi: int) -> FigurationSpec:
    variant = spec.gait_variant
    assert variant is not None, f"bar {bar} has no planned register trajectory"
    targets = variant.register_targets
    assert 1 <= bar <= len(targets), f"bar {bar} escapes its register trajectory"
    return replace(spec, gait_variant=replace(variant, register_targets=targets[:bar - 1] + (midi,) + targets[bar:]))


def _roots(*, spec: FigurationSpec, bar: int, scoring: Scoring, grid: HarmonicGrid,
           metre: tuple[int, int], bar_length: Fraction) -> dict[tuple[int, int], int]:
    texture = texture_of(spec=spec)
    frame = runner_frame(spec=spec, scoring=scoring, metre=metre)
    windows = bar_windows(bar=bar, bar_length=bar_length, grid=grid)
    return {(bar, w): frame.pos_midi(runner_window(frame=frame, part=texture.runner, bar=bar,
                                                  w=w, windows=windows, bar_len=bar_length).base)
            for w in range(len(windows))}


def _supports(*, spec: FigurationSpec, bar: int, scoring: Scoring, grid: HarmonicGrid,
              bar_length: Fraction, frame: RegisterFrame, roots: Mapping[tuple[int, int], int]) -> dict[int, tuple[str, ...]]:
    node = spun_support_bar(spec=spec, frame=frame, scoring=scoring, grid=grid, bar_length=bar_length,
                            bar=bar, runners=roots, reach=WALK_REACH,
                            home=float(texture_of(spec=spec).principal_target))
    principal, = node.voices
    assert node.admissible is not None, f"bar {bar} gives the support no hard rows"
    return {midi: node.admissible({principal: midi}) for midi in node.candidates[principal]}


def _joint_seat(*, spec: FigurationSpec, bar: int, seat: BarSeat, scoring: Scoring, grid: HarmonicGrid,
                metre: tuple[int, int], bar_length: Fraction, frame: RegisterFrame) -> BarSeat:
    candidates = {
        root: _roots(spec=_set_target(spec, bar, root), bar=bar, scoring=scoring,
                     grid=grid, metre=metre, bar_length=bar_length)
        for root in seat.seats
    }
    rows = {root: _supports(spec=spec, bar=bar, scoring=scoring, grid=grid, bar_length=bar_length,
                            frame=frame, roots=roots) for root, roots in candidates.items()}
    admitted = tuple(root for root, support in rows.items() if any(not faults for faults in support.values()))
    assert admitted, (f"Bar {bar}: no runner/support octave pair. Apex {frame.apex.midi_by_voice}; "
                      f"runner windows {candidates}; support rows {rows}.")
    chosen = min(admitted, key=lambda root: (abs(root - seat.chosen), abs(root - seat.home), root))
    base = candidates[chosen]
    shifts = tuple(root for root in admitted if all(
        pitch - base[window] == root - chosen for window, pitch in candidates[root].items()
    ))
    return replace(seat, chosen=chosen, seats=shifts)


def admit_joint_runner_register(*, figurations: list[FigurationSpec], seats: Mapping[int, BarSeat], scoring: Scoring,
                                grid: HarmonicGrid, metre: tuple[int, int],
                                frame: RegisterFrame) -> tuple[list[FigurationSpec], dict[int, BarSeat]]:
    """Carry the joint decisions on the trajectory before the runner material is generated."""
    bar_length = metre_length(metre=metre)
    placed, updated = dict(seats), []
    for spec in figurations:
        if spec.figure_family not in SPUN_FIGURE_FAMILIES:
            updated.append(spec)
            continue
        texture = texture_of(spec=spec)
        if texture.runner_alone or texture.corun is not None:
            updated.append(spec)
            continue
        for bar in range(spec.start_bar, spec.start_bar + spec.bars):
            chosen = _joint_seat(spec=spec, bar=bar, seat=seats[bar], scoring=scoring, grid=grid,
                                 metre=metre, bar_length=bar_length, frame=frame)
            placed[bar] = chosen
            if chosen.chosen != seats[bar].chosen:
                spec = _set_target(spec, bar, chosen.chosen)
        updated.append(spec)
    return updated, placed
