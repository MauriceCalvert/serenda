"""`register.span_frame.texture_of`: a span's PLANNED texture, the one read of the render and of every planner step
after `planner.texture_plan` (docs/Tier3_Design/nvoice_parts.md S03, S79, K3b; the parts core's K5, which retired the
rank role binding `texture_roles` read off it; the harvested S2.14).

The figure rides the texture's runner and the walk its principal; the figure sits above its principal exactly where
the texture's stamped side says so (`SpanTexture.runner_above`, read off `Formation.partner_side` where the texture is
planned), whatever the layout's outer seats are. Every expected value is written by hand. The seat targets are the
texture's own seats' (nvoice_parts.md S3.3, K4): the runner at its part's target, the principal at its part's, lifted
above a runner below -- the shipped file's values (`data/seat_targets/ear_approved_2v.yaml`), read here off the file,
never restated.

Must-reject (E007, L021): a span carrying no planned texture is refused by name.

THE S2.14 FIXTURE (`check_s2_14_...`, the K3 card): a span whose texture seats its runner where its lead part would
not -- no lead part, so a reader of the lead part runs the figure on the top seat, but the texture runs it on the
bass part -- reads the TEXTURE's runner, and a spun render places its figure there, note for note as the span led by
that part.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import FigurationSpec, GestureCell, Note
from common.domain_lane import WindowLane
from common.domain_span_texture import SeatRole, SpanTexture, seated_texture
from common.seat_targets_load import load_seat_target_table
from common.testing.dto_builders import (a_figuration_spec, a_grid, a_seat_targets, a_slot, a_textured,
                                         a_variant)
from common.testing.scoring_builders import a_keyboard_scoring
from planner.root_pin import stamp_root_pins
from realizer.seam_carry import empty_carry
from realizer.spun_gesture import _render_spun_gesture_span
from register.span_frame import seat_target, texture_of

_TABLE = load_seat_target_table(name="ear_approved_2v")
_TOP_TARGET: int = dict(_TABLE.targets)["first_in_order"]      # the first part's seat target
_BASS_TARGET: int = dict(_TABLE.targets)["foundation"]         # the foundation's
_LIFT: int = _TABLE.principal_lift                              # a principal's above a runner below it
_INNER_TARGET: int = 60    # a resting secondary's: no reader until the home windows (K7), any MIDI note
_PEER_STRIKE: str = "runner_strong_onsets_and_drawn_slots"
_CELL: GestureCell = GestureCell(intervals=(1, 1, -1), durations=(Fraction(1, 8),) * 4)


def _read(spec: FigurationSpec) -> tuple[int, int, bool]:
    texture = texture_of(spec=spec)
    return texture.runner, texture.principal, texture.runner_above


@pytest.mark.parametrize("lead_part, expected, targets", [
    (0, (0, 1, True), (_TOP_TARGET, _BASS_TARGET)),
    (1, (1, 0, False), (_BASS_TARGET, _TOP_TARGET + _LIFT)),
], ids=["runner_above_rides_top", "runner_below_rides_bass"])
def check_the_runner_sits_above_its_principal_iff_the_formation_puts_it_there(
        lead_part: int, expected: tuple[int, int, bool], targets: tuple[int, int]) -> None:
    """The planned texture on the two-part keyboard, and the seat targets its seats carry: the runner at its part's
    target, the principal at its part's, lifted when it sits above the runner (what the rank map gave the TOP and
    BASS ranks)."""
    spec = a_textured(spec=a_figuration_spec(lead_part=lead_part), scoring=a_keyboard_scoring())
    assert _read(spec) == expected
    assert (spec.texture.runner_target, spec.texture.principal_target) == targets


def _three_part(*, runner: int, principal: int, runner_above: bool) -> FigurationSpec:
    """A three-part dialogue span led by *runner*: the runner and principal on the outer parts, the inner part (1) a
    resting secondary -- a structural rest (T) beside a sounding principal."""
    seats3 = a_seat_targets(voice_count=3)
    seats = sorted((SeatRole(part=runner, role="R", klass="runner", material="figure", cause="spin",
                             target=seat_target(seats=seats3, part=runner, above_runner=False)),
                    SeatRole(part=1, role="T", klass="secondary", material="rest", cause="spin", target=_INNER_TARGET),
                    SeatRole(part=principal, role="C", klass="principal", material="peer", cause="spin",
                             target=seat_target(seats=seats3, part=principal, above_runner=not runner_above))),
                   key=lambda seat: seat.part)
    return replace(a_figuration_spec(lead_part=runner), figure_family="spun_dialogue", spun_cell=_CELL,
                   texture=SpanTexture(seats=tuple(seats), principal_family="spun_dialogue", strike_rule=_PEER_STRIKE,
                                       runner_above=runner_above))


@pytest.mark.parametrize("runner, principal, runner_above, targets", [
    (0, 2, True, (_TOP_TARGET, _BASS_TARGET)),
    (2, 0, False, (_BASS_TARGET, _TOP_TARGET + _LIFT)),
], ids=["soprano_led", "bass_led"])
def check_at_three_parts_the_walk_is_the_principal_never_the_inner_part(runner: int, principal: int,
                                                                        runner_above: bool,
                                                                        targets: tuple[int, int]) -> None:
    spec = _three_part(runner=runner, principal=principal, runner_above=runner_above)
    assert _read(spec) == (runner, principal, runner_above)
    assert 1 not in _read(spec)[:2]
    assert (spec.texture.runner_target, spec.texture.principal_target) == targets


def check_a_span_with_no_planned_texture_is_refused() -> None:
    with pytest.raises(AssertionError, match="the span at bar 1 carries no planned texture: .*planner.texture_plan"):
        texture_of(spec=a_figuration_spec())


# ---- THE S2.14 FIXTURE: the texture's runner, not the lead part's seat, runs the figure --------------------------

def _bass_run(*, lead_part: int | None) -> FigurationSpec:
    """One spun-gesture bar on the two-part keyboard whose TEXTURE runs the figure on the bass part (v1) under a held
    principal on the soprano part (v0), led by *lead_part* -- None: a reader of the lead part would run it on the TOP
    seat. Its walk (v0) is laned across the right hand's compass, its figure planned at the runner's seat target, and
    it is root-pinned, as the planner stamps every spun span."""
    seats = a_seat_targets()
    texture = seated_texture(runner=1, principal=0, runner_above=False, family="spun_gesture", cause="spin",
                             principal_tacet=False,
                             runner_target=seat_target(seats=seats, part=1, above_runner=False),
                             principal_target=seat_target(seats=seats, part=0, above_runner=True))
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


def check_s2_14_a_texture_runner_off_the_lead_parts_seat_is_the_one_read() -> None:
    """The read: the figure on the texture's runner (v1, the bass part), the walk on its principal (v0), the runner
    below -- where the span names no lead part, so a lead-part reader would run the figure on v0."""
    spec = _bass_run(lead_part=None)
    assert spec.lead_part is None
    assert _read(spec) == (1, 0, False)
    assert (spec.texture.runner_target, spec.texture.principal_target) == (_BASS_TARGET, _TOP_TARGET + _LIFT)


def check_s2_14_a_spun_render_places_the_figure_on_the_textures_runner() -> None:
    """The render: the figure spins on v1 (the cell tiled, more notes than v0's held strong-beat support), note for
    note the render of the same span led by part 1, where the lead part and the texture agree. Falsifiable against a
    render that read the lead part's seat: it spins the figure on v0."""
    notes = _rendered(_bass_run(lead_part=None))
    count = {voice: sum(1 for n in notes if n.voice == voice) for voice in (0, 1)}
    assert count[1] > count[0] > 0, count
    assert notes == _rendered(_bass_run(lead_part=1))
