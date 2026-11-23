"""Admit a spun support's first root from its own playable geometry."""

from collections.abc import Mapping
from fractions import Fraction

from common.domain import FigurationSpec, HarmonicGrid, Scoring
from common.domain_register import RegisterFrame
from planner.register_principal_clearance import compose_admissible, principal_runner_hook
from planner.register_script_costs import DPSpan, apex_hook, clamped_home, nominal_octaves, seat_windows
from register.skeleton import root_degree_in_frame
from register.span_frame import texture_of
from register.support_seat import support_seats
from theory.grid_harmony import slot_at


WALK_REACH: tuple[int, int] = (2, 2)  # moderate diatonic ambitus for an ordinary walk


def spun_support_bar(*, spec: FigurationSpec, frame: RegisterFrame, scoring: Scoring, grid: HarmonicGrid,
                     bar_length: Fraction, bar: int, runners: Mapping[tuple[int, int], int],
                     reach: tuple[int, int], home: float) -> DPSpan:
    """The complete physical candidate set for a support lane. The original full-excursion
    seats are preferred by the whole-chain solve. Both sets obey the same hard rules."""
    part = texture_of(spec=spec).principal
    instrument = scoring.assignments[part]
    slot = slot_at(grid=grid, onset=(bar - 1) * bar_length)
    root = root_degree_in_frame(slot=slot, frame_key=spec.from_key)
    roomy, _budget = nominal_octaves(instrument=instrument, reach=reach, frame_key=spec.from_key,
                                     root_degree=root)
    physical = tuple(midi for _octave, midi in support_seats(
        slot=slot, frame_key=spec.from_key, sup_inst=instrument, bar=bar))
    windows = seat_windows(candidates=physical, reach=reach, inst=instrument)
    available = tuple(midi for midi in physical if windows[midi][0] <= midi <= windows[midi][1])
    assert available, f"Bar {bar}: no support root fits the physical window of part {part}."
    admit = compose_admissible(
        apex_hook(frame=frame, voice=part, bar=bar, window=windows),
        principal_runner_hook(spec=spec, scoring=scoring, bar=bar, grid=grid, bar_length=bar_length, runners=runners))
    nominal = tuple(midi for _octave, midi in roomy if midi in available)
    preferred = nominal if any(not admit({part: midi}) for midi in nominal) else available
    return DPSpan(bars=(bar,), voices=(part,), candidates={part: available},
                  home_seat={part: clamped_home(home_centre=home, reach=reach, candidates=preferred)},
                  window={part: {midi: windows[midi] for midi in available}}, admissible=admit,
                  nominal_seats={part: nominal})
