"""`register.span_frame.texture_roles`: a span's role binding read off its PLANNED texture (docs/Tier3_Design/
nvoice_parts.md S03, S79, K3b; the harvested S2.14) -- the reader of every step after `planner.texture_plan`.

The figure rides the texture's runner and the walk its principal; the runner takes the TOP rank when it sits above
the principal (the lower part index, L004) and the BASS rank otherwise, whatever the layout's outer seats are. Every
expected binding is written by hand (the rank targets E4 = 64 and E3 = 52, `constants_figuration`).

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
from common.testing.dto_builders import a_figuration_spec, a_grid, a_scoring, a_slot, a_textured, a_variant
from common.testing.scoring_builders import a_keyboard_scoring
from planner.root_pin import stamp_root_pins
from realizer.seam_carry import empty_carry
from realizer.spun_gesture import _render_spun_gesture_span
from register.span_frame import SpanRoles, texture_roles

_TOP_TARGET: int = 64      # E4, the TOP rank's register target
_BASS_TARGET: int = 52     # E3, the BASS rank's
_PEER_STRIKE: str = "runner_strong_onsets_and_drawn_slots"
_CELL: GestureCell = GestureCell(intervals=(1, 1, -1), durations=(Fraction(1, 8),) * 4)


@pytest.mark.parametrize("lead_part, expected", [
    (0, SpanRoles(fig_voice=0, walk_voice=1, fig_target=_TOP_TARGET, walk_target=_BASS_TARGET, fig_is_upper=True)),
    (1, SpanRoles(fig_voice=1, walk_voice=0, fig_target=_BASS_TARGET, walk_target=_TOP_TARGET, fig_is_upper=False)),
], ids=["runner_above_rides_top", "runner_below_rides_bass"])
def check_the_runner_rides_the_top_rank_iff_it_sits_above_its_principal(lead_part: int, expected: SpanRoles) -> None:
    spec = a_textured(spec=a_figuration_spec(lead_part=lead_part), scoring=a_scoring())
    assert texture_roles(spec=spec) == expected


def _three_part(*, runner: int, principal: int) -> FigurationSpec:
    """A three-part dialogue span led by *runner*: the runner and principal on the outer parts, the inner part (1) a
    resting secondary -- a structural rest (T) beside a sounding principal."""
    seats = sorted((SeatRole(part=runner, role="R", klass="runner", material="figure", cause="spin"),
                    SeatRole(part=1, role="T", klass="secondary", material="rest", cause="spin"),
                    SeatRole(part=principal, role="C", klass="principal", material="peer", cause="spin")),
                   key=lambda seat: seat.part)
    return replace(a_figuration_spec(lead_part=runner), figure_family="spun_dialogue", spun_cell=_CELL,
                   texture=SpanTexture(seats=tuple(seats), principal_family="spun_dialogue", strike_rule=_PEER_STRIKE))


@pytest.mark.parametrize("runner, principal, expected", [
    (0, 2, SpanRoles(fig_voice=0, walk_voice=2, fig_target=_TOP_TARGET, walk_target=_BASS_TARGET, fig_is_upper=True)),
    (2, 0, SpanRoles(fig_voice=2, walk_voice=0, fig_target=_BASS_TARGET, walk_target=_TOP_TARGET, fig_is_upper=False)),
], ids=["soprano_led", "bass_led"])
def check_at_three_parts_the_walk_is_the_principal_never_the_inner_part(runner: int, principal: int,
                                                                        expected: SpanRoles) -> None:
    assert texture_roles(spec=_three_part(runner=runner, principal=principal)) == expected


def check_a_span_with_no_planned_texture_is_refused() -> None:
    with pytest.raises(AssertionError, match="the span at bar 1 carries no planned texture: .*planner.texture_plan"):
        texture_roles(spec=a_figuration_spec())


# ---- THE S2.14 FIXTURE: the texture's runner, not the rank roles', runs the figure --------------------------------

def _bass_run(*, lead_part: int | None) -> FigurationSpec:
    """One spun-gesture bar on the two-part keyboard whose TEXTURE runs the figure on the bass part (v1) under a held
    principal on the soprano part (v0), led by *lead_part* -- None: the rank roles would run it on the TOP seat. Its
    walk (v0) is laned across the right hand's compass and it is root-pinned, as the planner stamps every spun span."""
    lanes = {0: {(1, 0): WindowLane(target=72, lo=53, hi=89, derived=False)}}
    spec = replace(a_figuration_spec(bars=1, lead_part=lead_part, gait_variant=replace(a_variant(), lanes=lanes)),
                   figure_family="spun_gesture", spun_cell=_CELL, texture=seated_texture(
                       runner=1, principal=0, family="spun_gesture", cause="spin", principal_tacet=False))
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
        fig_voice=spec.texture.runner, walk_voice=spec.texture.principal, fig_target=_BASS_TARGET,
        walk_target=_TOP_TARGET, fig_is_upper=False)
    assert spec.texture.runner == 1


def check_s2_14_a_spun_render_places_the_figure_on_the_textures_runner() -> None:
    """The render: the figure spins on v1 (the cell tiled, more notes than v0's held strong-beat support), note for
    note the render of the same span led by part 1, where the rank roles and the texture agree. Falsifiable against a
    render that read the rank roles: it spins the figure on v0."""
    notes = _rendered(_bass_run(lead_part=None))
    count = {voice: sum(1 for n in notes if n.voice == voice) for voice in (0, 1)}
    assert count[1] > count[0] > 0, count
    assert notes == _rendered(_bass_run(lead_part=1))
