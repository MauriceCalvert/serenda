"""Predict whether a drawn figure leaves room for its principal before choosing it."""

from fractions import Fraction

from common.constants import FIGURATION_SUPPORT_CLEARANCE
from common.constants_figuration import SPUN_FIGURE_FAMILIES
from common.constants_formation import SIDE_ABOVE
from common.constants_texture import OWNER_CAUSE_SOLO, OWNER_CAUSE_SWELL
from common.domain import FigurationSpec, GestureCell, HarmonicGrid, Scoring
from common.domain_owner_schedule import OwnerSchedule
from common.domain_register import RegisterFrame
from planner.register_script_costs import seat_windows
from planner.register_spun_support_seats import WALK_REACH
from register.chord_window import bar_windows
from register.seat_window import cell_reach, fig_seat_window
from register.skeleton import octave_seats, root_degree_in_frame
from register.support_seat import clearance_gap, support_seats


def leaves_principal_room(*, cell: GestureCell, spec: FigurationSpec, scoring: Scoring, frame: RegisterFrame,
                          owners: OwnerSchedule, grid: HarmonicGrid, bar_length: Fraction) -> bool:
    """Every ordinary paired window needs a compass-legal pair under the support's register rows."""
    if spec.figure_family not in SPUN_FIGURE_FAMILIES:
        return True
    turn = owners.turn_at(bar=spec.start_bar)
    if turn.cause in (OWNER_CAUSE_SOLO, OWNER_CAUSE_SWELL):
        return True
    formation = scoring.formation
    runner = spec.lead_part
    assert formation is not None and runner is not None, "A paired figure needs its formation and runner."
    principal = formation.principal_of(runner)
    runner_above = formation.partner_side(runner, principal) != SIDE_ABOVE
    up, down = cell_reach(cell.intervals)
    instrument = scoring.assignments[principal]
    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        for w, window in enumerate(bar_windows(bar=bar, bar_length=bar_length, grid=grid)):
            slot = window.slot
            budget = fig_seat_window(fig_inst=scoring.assignments[runner], up=up, down=down,
                                     root_frame=(slot, spec.from_key))
            root = root_degree_in_frame(slot=slot, frame_key=spec.from_key)
            runners = octave_seats(root, spec.from_key, *budget)
            supports = tuple(midi for _, midi in support_seats(
                slot=slot, frame_key=spec.from_key, sup_inst=instrument, bar=bar))
            bounds = seat_windows(candidates=supports, reach=WALK_REACH, inst=instrument) if w == 0 else {}
            if not any(clearance_gap(seat_midi=support, fig_root_midi=lead, fig_is_upper=runner_above)
                       >= FIGURATION_SUPPORT_CLEARANCE
                       and (w != 0 or not frame.breaks_apex(voice=principal, bar=bar, hi=bounds[support][1]))
                       for _, lead in runners for support in supports):
                return False
    return True
