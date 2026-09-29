"""A runner's principal and SIDE at the keyboards (`Formation.principal_of`, `Formation.partner_side`; nvoice_parts.md
S4.5, the parts core's K5), and the seat targets that read the side (`register.span_frame.seat_target`, S3.3, K4).

Restated from the retired rank roles (`span_frame.span_roles`, deleted at K5, S10.6 item 57): the law they carried --
the figure's walk is the register bass unless the figure is there, and the figure rides above its walk exactly when
it runs on the top part -- is now the formation's. At every keyboard formation (two to four parts) a span run by the
first part takes the foundation as its principal and sits ABOVE it, and one run by the foundation takes the other end
of the keyboard (the first part) and sits BELOW it; the principal is never an inner part. Each expected index is
written by hand from the formation files. A lead part that is no part index is refused where a span is built
(`FigurationSpec`). The rank roles' refusal of an inner lead is not restated: an inner runner is the N-voice core's
to seat (T1), and its seat target is refused below until the home windows land (K7).

THE SEAT TARGETS (K4, the side K5): a part's target is the Form's, plus the principal lift exactly when the part sits
ABOVE its runner (`above_runner`, the side `partner_side` gives -- no longer the part order). The values are the
shipped file's (`data/seat_targets/ear_approved_2v.yaml`, L017: never restated here), resolved on the keyboard
formations. Must-reject: an inner part (no selector names it) and a part outside the formation.
"""
import re

import pytest

from common.constants_formation import SIDE_ABOVE, SIDE_BELOW
from common.domain_seat_targets import SeatTargets
from common.seat_targets_load import load_seat_target_table
from common.testing.dto_builders import a_figuration_spec
from common.testing.scoring_builders import a_keyboard_scoring
from register.span_frame import seat_target

_TABLE = load_seat_target_table(name="ear_approved_2v")
_FIRST: int = dict(_TABLE.targets)["first_in_order"]
_FOUNDATION: int = dict(_TABLE.targets)["foundation"]
_LIFT: int = _TABLE.principal_lift


def _seats(voices: int) -> SeatTargets:
    """The shipped file resolved on the *voices*-part keyboard's formation, as a piece of that keyboard reads it."""
    return _TABLE.on(a_keyboard_scoring(voice_count=voices).formation)


# (parts, runner) -> (principal, the principal's side of the runner), by hand from keyboard_2 / _3_rh / _4_rh.
@pytest.mark.parametrize("voices, runner, principal, side", [
    (2, 0, 1, SIDE_BELOW),
    (2, 1, 0, SIDE_ABOVE),
    (3, 0, 2, SIDE_BELOW),
    (3, 2, 0, SIDE_ABOVE),
    (4, 0, 3, SIDE_BELOW),
    (4, 3, 0, SIDE_ABOVE),
])
def check_the_outer_runners_take_the_other_outer_part_on_the_other_side(voices: int, runner: int, principal: int,
                                                                         side: str) -> None:
    formation = a_keyboard_scoring(voice_count=voices).formation
    assert (formation.principal_of(runner), formation.partner_side(runner, principal)) == (principal, side)


@pytest.mark.parametrize("voices", [2, 3, 4])
def check_the_principal_is_the_foundation_unless_the_figure_is_there(voices: int) -> None:
    """The walk is the register bass unless the figure runs there -- then it is the top -- and never an inner part."""
    formation = a_keyboard_scoring(voice_count=voices).formation
    top, foundation = formation.first_in_order(), formation.foundation()
    assert (top, foundation) == (0, voices - 1)
    assert formation.principal_of(top) == foundation and formation.principal_of(foundation) == top
    inner = set(range(voices)) - {top, foundation}
    assert not inner & {formation.principal_of(top), formation.principal_of(foundation)}


@pytest.mark.parametrize("lead_part", [-1, "alto", True, 1.0])
def check_a_lead_part_that_is_no_part_index_is_refused_at_construction(lead_part: object) -> None:
    with pytest.raises(AssertionError, match="lead_part must be a part index"):
        a_figuration_spec(lead_part=lead_part)  # type: ignore[arg-type]


# ---- the seat targets by part and side (K4, K5) -----------------------------------------------------------------

@pytest.mark.parametrize("voices", [2, 3, 4])
def check_the_outer_runners_seat_what_the_rank_map_did(voices: int) -> None:
    """The law the deleted rank map carried, over both outer runners: the runner at its own part's target (the top's
    first_in_order, the foundation's foundation), its principal at the other's, lifted by the principal lift exactly
    when the principal sits above the runner (the side the formation gives)."""
    seats, formation = _seats(voices), a_keyboard_scoring(voice_count=voices).formation
    got: dict[int, tuple[int, int]] = {}
    for runner in (formation.first_in_order(), formation.foundation()):
        principal = formation.principal_of(runner)
        got[runner] = (seat_target(seats=seats, part=runner, above_runner=False),
                       seat_target(seats=seats, part=principal,
                                   above_runner=formation.partner_side(runner, principal) == SIDE_ABOVE))
    assert got == {0: (_FIRST, _FOUNDATION), voices - 1: (_FOUNDATION, _FIRST + _LIFT)}


@pytest.mark.parametrize("voices", [2, 3, 4])
def check_a_runner_takes_its_own_target_unlifted(voices: int) -> None:
    seats = _seats(voices)
    assert seat_target(seats=seats, part=0, above_runner=False) == _FIRST
    assert seat_target(seats=seats, part=voices - 1, above_runner=False) == _FOUNDATION


@pytest.mark.parametrize("voices", [2, 3, 4])
def check_a_principal_below_its_runner_takes_its_target_unlifted(voices: int) -> None:
    assert seat_target(seats=_seats(voices), part=voices - 1, above_runner=False) == _FOUNDATION


@pytest.mark.parametrize("voices", [2, 3, 4])
def check_a_principal_above_its_runner_takes_the_lift(voices: int) -> None:
    assert seat_target(seats=_seats(voices), part=0, above_runner=True) == _FIRST + _LIFT


def check_the_lift_reads_the_side_not_the_part_order() -> None:
    """Falsifiable against the retired part-order rule (lift iff the part's index is below the runner's): the
    foundation stamped ABOVE its runner -- the side K7's geometry may give a distinct pair -- takes the lift, and the
    first part stamped below takes none."""
    seats = _seats(2)
    assert seat_target(seats=seats, part=1, above_runner=True) == _FOUNDATION + _LIFT
    assert seat_target(seats=seats, part=0, above_runner=False) == _FIRST


def check_the_lift_is_the_files_own_not_a_fixed_octave() -> None:
    """Falsifiable against a lift written into the reader: a file with another lift moves the principal with it."""
    seats = SeatTargets(name="probe", by_part=(70, 45), principal_lift=5)
    assert (seat_target(seats=seats, part=0, above_runner=True),
            seat_target(seats=seats, part=1, above_runner=False)) == (75, 45)


@pytest.mark.parametrize("voices, part", [(3, 1), (4, 1), (4, 2)])
def check_an_inner_part_is_refused(voices: int, part: int) -> None:
    """No selector names an inner part: its target derives from its drawn home, which lands at K7/T1 (item 49)."""
    with pytest.raises(AssertionError, match=re.escape(
            f"seat targets 'ear_approved_2v' name no target for part {part} (no owner selector names it -- an inner "
            f"part)")):
        seat_target(seats=_seats(voices), part=part, above_runner=False)


@pytest.mark.parametrize("part", [2, -1])
def check_a_part_outside_the_formation_is_refused(part: int) -> None:
    with pytest.raises(AssertionError, match=re.escape(
            f"seat targets 'ear_approved_2v' cover parts 0..1, not part {part}")):
        seat_target(seats=_seats(2), part=part, above_runner=False)
