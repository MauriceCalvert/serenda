"""`register.span_frame.texture_roles`: a span's role binding read off its PLANNED texture (docs/Tier3_Design/
nvoice_parts.md S03, S79, K3b; the harvested S2.14) -- the reader of every step after `planner.texture_plan`.

The figure rides the texture's runner and the walk its principal; the figure is the upper line when the runner sits
above the principal (the lower part index, L004), whatever the layout's outer seats are. Every expected binding is
written by hand. The seat targets the rank map once put on the binding are the texture's own seats' since K4
(nvoice_parts.md S3.3): the runner at its part's target, the principal at its part's, lifted above a runner below --
the shipped file's values (`data/seat_targets/ear_approved_2v.yaml`), read here off the file, never restated.

Must-reject (E007, L021): a span carrying no planned texture is refused by name.

THE S2.14 FIXTURE (`check_s2_14_...`, the K3 card): a span whose texture seats its runner where the rank roles would
not -- no lead part, so `span_roles` runs the figure on the top seat, but the texture runs it on the bass part --
binds the figure to the TEXTURE's runner, and a spun render places its figure there, note for note as the span led
by that part.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import FigurationSpec, GestureCell, Note
from common.domain_lane import WindowLane
from common.domain_span_texture import SeatRole, SpanTexture, seated_texture
from common.seat_targets_load import load_seat_target_table
from common.testing.dto_builders import (a_figuration_spec, a_grid, a_scoring, a_seat_targets, a_slot, a_textured,
                                         a_variant)
from common.testing.scoring_builders import a_keyboard_scoring
from planner.root_pin import stamp_root_pins
from realizer.seam_carry import empty_carry
from realizer.spun_gesture import _render_spun_gesture_span
from register.span_frame import SpanRoles, seat_target, texture_roles

_TABLE = load_seat_target_table(name="ear_approved_2v")
_TOP_TARGET: int = dict(_TABLE.targets)["first_in_order"]      # the first part's seat target
_BASS_TARGET: int = dict(_TABLE.targets)["foundation"]         # the foundation's
_LIFT: int = _TABLE.principal_lift                              # a principal's above a runner below it
_INNER_TARGET: int = 60    # a resting secondary's: no reader until the home windows (K7), any MIDI note
_PEER_STRIKE: str = "runner_strong_onsets_and_drawn_slots"
_CELL: GestureCell = GestureCell(intervals=(1, 1, -1), durations=(Fraction(1, 8),) * 4)


@pytest.mark.parametrize("lead_part, expected, targets", [
    (0, SpanRoles(fig_voice=0, walk_voice=1, fig_is_upper=True), (_TOP_TARGET, _BASS_TARGET)),
    (1, SpanRoles(fig_voice=1, walk_voice=0, fig_is_upper=False), (_BASS_TARGET, _TOP_TARGET + _LIFT)),
], ids=["runner_above_rides_top", "runner_below_rides_bass"])
def check_the_runner_rides_the_top_rank_iff_it_sits_above_its_principal(lead_part: int, expected: SpanRoles,
                                                                        targets: tuple[int, int]) -> None:
    """The binding, and the seat targets the texture's seats carry: the runner at its part's target, the principal
    at its part's, lifted when it sits above the runner (what the rank map gave the TOP and BASS ranks)."""
    spec = a_textured(spec=a_figuration_spec(lead_part=lead_part), scoring=a_scoring())
    assert texture_roles(spec=spec) == expected
    assert (spec.texture.runner_target, spec.texture.principal_target) == targets


def _three_part(*, runner: int, principal: int) -> FigurationSpec:
    """A three-part dialogue span led by *runner*: the runner and principal on the outer parts, the inner part (1) a
    resting secondary -- a structural rest (T) beside a sounding principal."""
    seats3 = a_seat_targets(voice_count=3)
    seats = sorted((SeatRole(part=runner, role="R", klass="runner", material="figure", cause="spin",
                             target=seat_target(seats=seats3, part=runner, runner=runner)),
                    SeatRole(part=1, role="T", klass="secondary", material="rest", cause="spin", target=_INNER_TARGET),
                    SeatRole(part=principal, role="C", klass="principal", material="peer", cause="spin",
                             target=seat_target(seats=seats3, part=principal, runner=runner))),
                   key=lambda seat: seat.part)
    return replace(a_figuration_spec(lead_part=runner), figure_family="spun_dialogue", spun_cell=_CELL,
                   texture=SpanTexture(seats=tuple(seats), principal_family="spun_dialogue", strike_rule=_PEER_STRIKE))


@pytest.mark.parametrize("runner, principal, expected, targets", [
    (0, 2, SpanRoles(fig_voice=0, walk_voice=2, fig_is_upper=True), (_TOP_TARGET, _BASS_TARGET)),
    (2, 0, SpanRoles(fig_voice=2, walk_voice=0, fig_is_upper=False), (_BASS_TARGET, _TOP_TARGET + _LIFT)),
], ids=["soprano_led", "bass_led"])
def check_at_three_parts_the_walk_is_the_principal_never_the_inner_part(runner: int, principal: int,
                                                                        expected: SpanRoles,
                                                                        targets: tuple[int, int]) -> None:
    spec = _three_part(runner=runner, principal=principal)
    assert texture_roles(spec=spec) == expected
    assert (spec.texture.runner_target, spec.texture.principal_target) == targets


def check_a_span_with_no_planned_texture_is_refused() -> None:
    with pytest.raises(AssertionError, match="the span at bar 1 carries no planned texture: .*planner.texture_plan"):
        texture_roles(spec=a_figuration_spec())


# ---- THE S2.14 FIXTURE: the texture's runner, not the rank roles', runs the figure --------------------------------

def _bass_run(*, lead_part: int | None) -> FigurationSpec:
    """One spun-gesture bar on the two-part keyboard whose TEXTURE runs the figure on the bass part (v1) under a held
    principal on the soprano part (v0), led by *lead_part* -- None: the rank roles would run it on the TOP seat. Its
    walk (v0) is laned across the right hand's compass, its figure planned at the runner's seat target, and it is
    root-pinned, as the planner stamps every spun span."""
    seats = a_seat_targets()
    texture = seated_texture(runner=1, principal=0, family="spun_gesture", cause="spin", principal_tacet=False,
                             runner_target=seat_target(seats=seats, part=1, runner=1),
                             principal_target=seat_target(seats=seats, part=0, runner=1))
    lanes = {0: {(1, 0): WindowLane(target=72, lo=53, hi=89, derived=False)}}
    variant = replace(a_variant(register_targets=(texture.runner_target,)), lanes=lanes)
    spec = replace(a_figuration_spec(bars=1, lead_part=lead_part, gait_variant=variant),
                   figure_family="spun_gesture", spun_cell=_CELL, texture=texture)
    (stamped,) = stamp_root_pins(figurations=[spec], scoring=a_keyboard_scoring())
    return stamped


def _rendered(spec: FigurationSpec) -> list[Note]:
    return _render_spun_gesture_span(
        spec=spec, scoring=a_keyboard_scoring(), bar_length=Fraction(1), metre=(4, 4),
        harmonic_grid=a_grid(slots=(a_slot(start=Fraction(0), end=Fraction(1)),)), seed_pos=None,
        carry=empty_carry(voice_count=2)).notes


def check_s2_14_a_texture_runner_off_the_rank_roles_runs_the_figure() -> None:
    """The binding: the figure on the texture's runner (v1, the BASS rank), the walk on its principal (v0) -- where
    `span_roles` of the same span (no lead part) runs the figure on v0."""
    spec = _bass_run(lead_part=None)
    assert texture_roles(spec=spec) == SpanRoles(
        fig_voice=spec.texture.runner, walk_voice=spec.texture.principal, fig_is_upper=False)
    assert (spec.texture.runner_target, spec.texture.principal_target) == (_BASS_TARGET, _TOP_TARGET + _LIFT)
    assert spec.texture.runner == 1


def check_s2_14_a_spun_render_places_the_figure_on_the_textures_runner() -> None:
    """The render: the figure spins on v1 (the cell tiled, more notes than v0's held strong-beat support), note for
    note the render of the same span led by part 1, where the rank roles and the texture agree. Falsifiable against a
    render that read the rank roles: it spins the figure on v0."""
    notes = _rendered(_bass_run(lead_part=None))
    count = {voice: sum(1 for n in notes if n.voice == voice) for voice in (0, 1)}
    assert count[1] > count[0] > 0, count
    assert notes == _rendered(_bass_run(lead_part=1))
