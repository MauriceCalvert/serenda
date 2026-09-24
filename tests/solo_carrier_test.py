"""#0359: WHICH voice carries an unaccompanied `D.solo` line is drawn, not a literal.

Two literals used to agree by accident. The device ISA hardcoded `role="soprano"` on a plain
state spin, and render seam 3b hardcoded `n.voice == 0`; because every solo span was therefore
soprano-led, keeping voice 0 happened to keep the FIGURE. Change one without the other and the
solo keeps the WALK instead -- an unaccompanied accompaniment. These check the pair moves
together: the ISA seats the figure on the drawn register, and the solo sounds the span's runner
(the texture planner seats the other voice T from the span's roles, S1.0 C7, and the render renders the
runner alone, S1.4 B1) rather than a constant voice.

The drawn register now reaches the ISA as the device's slice of the planner's owner schedule
(planner.device_schedule_owner, prelude_voices.md S4.4), one lead role per bar. The ISA computes
no owner of its own, so the refusals are of a slice it cannot honour: the wrong length, a role
outside the set, a varying slice on a one-carrier device, a bass on a soprano-led one.
"""
from fractions import Fraction

import pytest

from common.constants_two_voice_texture import SOLO_LOWER_VOICE_PIECE_SHARE
from common.domain import GestureCell
from common.domain_span_texture import of_bars
from common.testing.dto_builders import a_scoring
from common.voice_layout import VoiceLayout
from device_schedule.device_schedule_device_isa import _spin, realise_device
from device_schedule.device_schedule_recipe_types import DeviceRecipe
from device_schedule.device_schedule_plan_tree_op import op_line
from planner.texture_plan import plan_texture
from register.span_frame import span_roles

_CELL = GestureCell(intervals=(2, -3), durations=(Fraction(1, 16),) * 3)
_WALK: tuple[int, ...] = (1, 4)
_TWO_VOICE = VoiceLayout(present=(0, 1))
_BASS_SLICE: tuple[str, ...] = ("bass", "bass")
_SOPRANO_SLICE: tuple[str, ...] = ("soprano", "soprano")


def _device(name: str) -> DeviceRecipe:
    """A shipped device recipe by name."""
    from composition_model.device_schedule_geometry import recipes
    return recipes().device(name)


def _solo_recipe() -> DeviceRecipe:
    """The shipped D.solo shape: a plain state spin (no swap, develop 'state')."""
    return _device("D.solo")


def check_a_bass_led_solo_seats_the_figure_on_the_LOWER_voice() -> None:
    """The whole point: a bass owner slice must move the FIGURE, not merely relabel the span.
    span_roles must resolve fig_voice to the layout's bass and the vertical sense to False."""
    specs = _spin(recipe=_solo_recipe(), start_bar=1, bars=2, key="C", cell=_CELL,
                  progression=_WALK, owners=_BASS_SLICE, develop_plan=None)
    assert len(specs) == 1, f"a plain state spin is one span, got {len(specs)}"
    assert specs[0].lead_role == "bass"
    roles = span_roles(spec=specs[0], layout=_TWO_VOICE)
    assert roles.fig_voice == _TWO_VOICE.bass, (
        f"a bass-led solo must carry the figure on the layout's bass voice "
        f"({_TWO_VOICE.bass}), got {roles.fig_voice} -- the solo keeps the runner (fig_voice), so a figure "
        f"left on the top voice would strand the WALK alone")
    assert roles.fig_is_upper is False


def check_a_SOPRANO_slice_stays_soprano_led() -> None:
    """THE BYTE-IDENTITY FIXTURE. Every solo the planner does not draw into the bass gets a
    soprano slice, and must seat the figure exactly where the retired default did -- this is what
    keeps the ~80% of pieces the corpus leaves alone identical."""
    specs = _spin(recipe=_solo_recipe(), start_bar=1, bars=2, key="C", cell=_CELL,
                  progression=_WALK, owners=_SOPRANO_SLICE, develop_plan=None)
    assert specs[0].lead_role == "soprano"
    assert span_roles(spec=specs[0], layout=_TWO_VOICE).fig_voice == _TWO_VOICE.top


def check_a_CARRIER_SWAP_runs_the_owners_it_is_handed() -> None:
    """A trade no longer computes its own per-turn roles, so a slice it dropped in favour of its
    own arithmetic would be exactly the accidental-agreement failure this finding is about. Every
    bar of the realisation must carry the owner the schedule handed it. The slice is one the swap
    law can NEVER produce (it opens on the bass), so an ISA that recomputed the swap would fail."""
    owners = ("bass", "soprano", "soprano", "bass")
    specs = realise_device(recipe=_device("D.trade"), start_bar=1, bars=4, key="C",
                           cell=_CELL, progression=(1, 4, 5, 1), owners=owners)
    per_bar = tuple(s.lead_role for s in specs for _ in range(s.bars))
    assert per_bar == owners, f"a trade must run its owner slice {owners} bar by bar, got {per_bar}"


def check_a_VARYING_slice_on_a_plain_spin_is_refused() -> None:
    """REJECT FIXTURE. A plain spin runs ONE carrier for its whole span; a slice that changes owner
    mid-span would be silently collapsed onto its first bar. It must throw."""
    with pytest.raises(AssertionError, match="runs ONE carrier"):
        realise_device(recipe=_solo_recipe(), start_bar=1, bars=2, key="C", cell=_CELL,
                       progression=_WALK, owners=("soprano", "bass"))


def check_a_DEVELOP_ROSALIA_REFUSES_a_bass_owner() -> None:
    """REJECT FIXTURE. A develop rosalia is soprano-led by definition; a constant bass slice passes
    the one-carrier gate and must still be refused rather than dropped."""
    with pytest.raises(AssertionError, match="soprano-led by definition"):
        realise_device(recipe=_device("D.sequence.down"), start_bar=1, bars=2, key="C",
                       cell=_CELL, progression=_WALK, owners=_BASS_SLICE)


def check_a_PEDAL_REFUSES_a_bass_owner() -> None:
    """REJECT FIXTURE. A pedal's registers are its own (bass holds, arpeggio moves above). Both an
    all-bass slice and a MIXED one are refused: a check of the first bar alone would pass the second."""
    for owners in (("bass",) * 3, ("soprano", "bass", "soprano")):
        with pytest.raises(AssertionError, match="soprano-led by definition"):
            realise_device(recipe=_device("D.pedal"), start_bar=1, bars=3, key="C",
                           cell=_CELL, progression=(5, 5, 5), owners=owners)


def check_an_owner_slice_of_the_WRONG_LENGTH_is_refused() -> None:
    """REJECT FIXTURE. The schedule gives one owner per bar; a short or long slice means the owner
    schedule and the block tiling disagree, and neither end may be guessed."""
    for owners in (("bass",), ("bass",) * 3):
        with pytest.raises(AssertionError, match="exactly one owner per bar"):
            realise_device(recipe=_solo_recipe(), start_bar=1, bars=2, key="C", cell=_CELL,
                           progression=_WALK, owners=owners)


def check_an_UNKNOWN_role_is_refused() -> None:
    """REJECT FIXTURE. The role set is closed; a typo must not seat a figure nowhere."""
    with pytest.raises(AssertionError, match="an owner is a lead role"):
        realise_device(recipe=_solo_recipe(), start_bar=1, bars=2, key="C", cell=_CELL,
                       progression=_WALK, owners=("tenor", "tenor"))


def _planned(owners: tuple[str, ...]) -> tuple:
    """The solo device's spans with the texture the planner stamps over a `solo` owner turn (S1.0 C7, C21)."""
    specs = _spin(recipe=_solo_recipe(), start_bar=1, bars=2, key="C", cell=_CELL, progression=_WALK,
                  owners=owners, develop_plan=None)
    schedule = of_bars(first_bar=1, owners=list(owners), causes=["solo"] * len(owners))
    return tuple(plan_texture(figurations=specs, owners=schedule, scoring=a_scoring(), base_subdivision=4))


def check_the_trace_names_the_voice_that_actually_RESTS() -> None:
    """D003: the run's own explanation must state the truth. The op line said "bass tacet"
    unconditionally; on a bass-led solo the SOPRANO is the silent one. Since S1.0 C21 it names the voice
    the span's texture seats T."""
    recipe = _solo_recipe()
    bass = _planned(_BASS_SLICE)
    sop = _planned(_SOPRANO_SLICE)
    assert "soprano tacet" in op_line(recipe=recipe, specs=bass, from_key="C", to_key="C")
    assert "bass tacet" in op_line(recipe=recipe, specs=sop, from_key="C", to_key="C")


def check_a_solo_span_with_no_planned_tacet_seat_is_refused_by_the_trace() -> None:
    """Must-reject: the trace reads the plan's T seat, never works the silent voice out again."""
    bare = tuple(_spin(recipe=_solo_recipe(), start_bar=1, bars=2, key="C", cell=_CELL, progression=_WALK,
                       owners=_BASS_SLICE, develop_plan=None))
    with pytest.raises(AssertionError, match="seats no voice tacet"):
        op_line(recipe=_solo_recipe(), specs=bare, from_key="C", to_key="C")
    sounding = tuple(plan_texture(figurations=list(bare), scoring=a_scoring(), base_subdivision=4,
                                  owners=of_bars(first_bar=1, owners=list(_BASS_SLICE), causes=["spin"] * 2)))
    with pytest.raises(AssertionError, match="seats no voice tacet"):
        op_line(recipe=_solo_recipe(), specs=sounding, from_key="C", to_key="C")


def check_the_drawn_share_is_a_MOVEMENT_rate_in_the_measured_band() -> None:
    """The constant is the per-MOVEMENT commitment share (4 of 21 two-voice prelude movements
    that carry a single-line bar give one to the lower voice), NOT a pooled per-bar rate -- the
    bar rate reads 12.8% or 30.1% depending on the two-voice selection, because one movement
    contributes 37 lower bars. Guards the number against being 'corrected' to a bar share."""
    assert 0.15 <= SOLO_LOWER_VOICE_PIECE_SHARE <= 0.25, (
        f"the solo carrier share is a per-movement rate measured at 19.0% (4/21) and 22.7% "
        f"(5/22) across the two two-voice selections; {SOLO_LOWER_VOICE_PIECE_SHARE} is outside "
        f"that band -- if the corpus was re-measured, update the provenance in "
        f"constants_two_voice_texture.py with it")
