"""register.span_frame.span_roles, keyed on RANK (prelude_voices.md S10 S1.0 C2, RQ10; nvoice_parts.md K3), and the
seat targets that left it at K4 (`register.span_frame.seat_target`, nvoice_parts.md S3.3).

A span's lead PART names the rank the figure rides by the seat it occupies (a part index IS its voice); the walk
takes the other outer rank; the layout seats both. Pinned here: the three role values for both outer leads at
N=2 and N=3, and for a span with no lead part (a Form that plans no owner schedule: the top seat), written out by
hand, not derived through the code under test; the principal rule (the walk is the register bass unless the
figure is there); and the refusals -- a lead part that is no part index at FigurationSpec construction, and a part
on no outer seat (an inner part, or one the layout does not seat) by span_roles itself.

THE SEAT TARGETS (K4): what the rank map once gave each rank -- the figure's target by its rank, the walk's by the
other, the walk lifted when it is the upper line over a bass runner -- is now the Form's target per PART, read by
`seat_target`: the runner's target plain, a principal's plain below the runner and lifted above it. The values are
the shipped file's (`data/seat_targets/ear_approved_2v.yaml`, L017: never restated here), resolved on the keyboard
formations. Must-reject: an inner part (no selector names it) and a part or runner outside the formation.
"""
import re

import pytest

from common.domain_seat_targets import SeatTargets
from common.seat_targets_load import load_seat_target_table
from common.testing.dto_builders import a_figuration_spec
from common.testing.scoring_builders import a_keyboard_scoring
from common.voice_layout import dense, from_scoring
from register.span_frame import SpanRoles, seat_target, span_roles

_TABLE = load_seat_target_table(name="ear_approved_2v")
_FIRST: int = dict(_TABLE.targets)["first_in_order"]
_FOUNDATION: int = dict(_TABLE.targets)["foundation"]
_LIFT: int = _TABLE.principal_lift
_TOP_LED_2 = SpanRoles(fig_voice=0, walk_voice=1, fig_is_upper=True)
_TOP_LED_3 = SpanRoles(fig_voice=0, walk_voice=2, fig_is_upper=True)


def _seats(voices: int) -> SeatTargets:
    """The shipped file resolved on the *voices*-part keyboard's formation, as a piece of that keyboard reads it."""
    return _TABLE.on(a_keyboard_scoring(voice_count=voices).formation)


@pytest.mark.parametrize("voices, lead_part, expected", [
    (2, 0, _TOP_LED_2),
    (2, 1, SpanRoles(fig_voice=1, walk_voice=0, fig_is_upper=False)),
    (2, None, _TOP_LED_2),
    (3, 0, _TOP_LED_3),
    (3, 2, SpanRoles(fig_voice=2, walk_voice=0, fig_is_upper=False)),
    (3, None, _TOP_LED_3),
])
def check_the_roles_resolve_by_rank(voices: int, lead_part: int | None, expected: SpanRoles) -> None:
    assert span_roles(spec=a_figuration_spec(lead_part=lead_part), layout=dense(voice_count=voices)) == expected


@pytest.mark.parametrize("voices", [2, 3, 4])
def check_the_walk_is_the_register_bass_unless_the_figure_is_there(voices: int) -> None:
    layout = dense(voice_count=voices)
    top_led = span_roles(spec=a_figuration_spec(lead_part=layout.top), layout=layout)
    bass_led = span_roles(spec=a_figuration_spec(lead_part=layout.bass), layout=layout)
    assert top_led.walk_voice == layout.bass
    assert bass_led.fig_voice == layout.bass and bass_led.walk_voice == layout.top
    inner = set(layout.present) - {layout.top, layout.bass}
    assert not inner & {top_led.fig_voice, top_led.walk_voice, bass_led.fig_voice, bass_led.walk_voice}


@pytest.mark.parametrize("lead_part", [-1, "alto", True, 1.0])
def check_a_lead_part_that_is_no_part_index_is_refused_at_construction(lead_part: object) -> None:
    with pytest.raises(AssertionError, match="lead_part must be a part index"):
        a_figuration_spec(lead_part=lead_part)  # type: ignore[arg-type]


@pytest.mark.parametrize("voices, lead_part", [(3, 1), (4, 1), (4, 2), (2, 2)])
def check_a_part_on_no_outer_seat_is_refused_by_span_roles(voices: int, lead_part: int) -> None:
    """An inner part (N=3's middle, N=4's two), and a part the layout does not seat, name no rank."""
    with pytest.raises(AssertionError, match="sits on neither outer seat"):
        span_roles(spec=a_figuration_spec(lead_part=lead_part), layout=dense(voice_count=voices))


# ---- the seat targets by part (K4) ------------------------------------------------------------------------------

@pytest.mark.parametrize("voices", [2, 3, 4])
def check_the_rank_roles_seat_what_the_rank_map_did(voices: int) -> None:
    """The law the deleted rank map carried, over both outer leads: the figure at its own rank's target (the top's
    first_in_order, the bass's foundation), the walk at the other rank's, lifted by the principal lift exactly when
    the walk is the upper line over a bass runner."""
    seats, layout = _seats(voices), from_scoring(scoring=a_keyboard_scoring(voice_count=voices))
    got: dict[int, tuple[int, int]] = {}
    for lead in (layout.top, layout.bass):
        roles = span_roles(spec=a_figuration_spec(lead_part=lead), layout=layout)
        got[lead] = (seat_target(seats=seats, part=roles.fig_voice, runner=roles.fig_voice),
                     seat_target(seats=seats, part=roles.walk_voice, runner=roles.fig_voice))
    assert got == {layout.top: (_FIRST, _FOUNDATION), layout.bass: (_FOUNDATION, _FIRST + _LIFT)}


@pytest.mark.parametrize("voices", [2, 3, 4])
def check_a_runner_takes_its_own_target_unlifted(voices: int) -> None:
    seats = _seats(voices)
    assert seat_target(seats=seats, part=0, runner=0) == _FIRST
    assert seat_target(seats=seats, part=voices - 1, runner=voices - 1) == _FOUNDATION


@pytest.mark.parametrize("voices", [2, 3, 4])
def check_a_principal_below_its_runner_takes_its_target_unlifted(voices: int) -> None:
    assert seat_target(seats=_seats(voices), part=voices - 1, runner=0) == _FOUNDATION


@pytest.mark.parametrize("voices", [2, 3, 4])
def check_a_principal_above_its_runner_takes_the_lift(voices: int) -> None:
    """The lift is by part ORDER (L004: the lower index sits above; design S10.6 item 46)."""
    assert seat_target(seats=_seats(voices), part=0, runner=voices - 1) == _FIRST + _LIFT


def check_the_lift_is_the_files_own_not_a_fixed_octave() -> None:
    """Falsifiable against a lift written into the reader: a file with another lift moves the principal with it."""
    seats = SeatTargets(name="probe", by_part=(70, 45), principal_lift=5)
    assert (seat_target(seats=seats, part=0, runner=1), seat_target(seats=seats, part=1, runner=0)) == (75, 45)


@pytest.mark.parametrize("voices, part", [(3, 1), (4, 1), (4, 2)])
def check_an_inner_part_is_refused(voices: int, part: int) -> None:
    """No selector names an inner part: its target derives from its drawn home, which lands at K7/T1 (item 49)."""
    with pytest.raises(AssertionError, match=re.escape(
            f"seat targets 'ear_approved_2v' name no target for part {part} (no owner selector names it -- an inner "
            f"part)")):
        seat_target(seats=_seats(voices), part=part, runner=0)


@pytest.mark.parametrize("part, runner", [(2, 0), (0, 2), (-1, 0), (0, -1)])
def check_a_part_or_runner_outside_the_formation_is_refused(part: int, runner: int) -> None:
    with pytest.raises(AssertionError, match=re.escape(
            f"seat targets 'ear_approved_2v' cover parts 0..1, not part {part} / runner {runner}")):
        seat_target(seats=_seats(2), part=part, runner=runner)
