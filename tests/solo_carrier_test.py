"""#0359: WHICH voice carries an unaccompanied `D.solo` line is drawn, not a literal.

Two literals used to agree by accident. The device ISA hardcoded `role="soprano"` on a plain
state spin, and render seam 3b hardcoded `n.voice == 0`; because every solo span was therefore
soprano-led, keeping voice 0 happened to keep the FIGURE. Change one without the other and the
solo keeps the WALK instead -- an unaccompanied accompaniment. These check the pair moves
together: the ISA seats the figure on the drawn register, and the solo sounds the span's runner
(the texture planner seats the span's lead part as its runner and the other voice T, S1.0 C7 and the parts
core's K5, and the render renders the runner alone, S1.4 B1) rather than a constant voice.

The drawn register now reaches the ISA as the device's slice of the planner's owner schedule
(planner.device_schedule_owner, prelude_voices.md S4.4), one owner PART per bar (K3: the parts the schedule
states, as they come). The ISA computes no owner of its own, so the refusals are of a slice it cannot
honour: the wrong length, an owner that is no part index, a varying slice on a one-carrier device, the
foundation on the pedal (which holds its degree there). A develop rosalia is no longer soprano-led by
definition: the preset's `develop` selector names its part (nvoice_parts.md S4.1), so a bass slice is
accepted there.
"""
import dataclasses
from fractions import Fraction

import pytest

from common.constants_two_voice_texture import SOLO_LOWER_VOICE_PIECE_SHARE
from common.domain import GestureCell, Scoring
from common.domain_owner_schedule import of_bars
from common.formation_load import load_formation
from common.testing.dto_builders import a_brief, a_scoring, a_seat_targets
from common.voice_layout import VoiceLayout
from composition_model.device_schedule_solo import solo_lead_part
from device_schedule.device_schedule_device_isa import _spin, realise_device
from device_schedule.device_schedule_recipe_types import DeviceRecipe
from device_schedule.device_schedule_plan_tree_op import op_line
from planner.texture_plan import plan_texture
from register.span_frame import texture_of

_CELL = GestureCell(intervals=(2, -3), durations=(Fraction(1, 16),) * 3)
_WALK: tuple[int, ...] = (1, 4)
_TWO_VOICE = VoiceLayout(present=(0, 1))
# keyboard_2's parts (K2): the first part 0 (the soprano) and the foundation 1 (the bass); the ISA runs them.
_FORMATION = load_formation("keyboard_2")
_FOUNDATION: int = _FORMATION.foundation()
_BASS_SLICE: tuple[int, ...] = (_FOUNDATION, _FOUNDATION)
_SOPRANO_SLICE: tuple[int, ...] = (_FORMATION.first_in_order(),) * 2


def _device(name: str) -> DeviceRecipe:
    """A shipped device recipe by name."""
    from composition_model.device_schedule_geometry import recipes
    return recipes().device(name)


def _solo_recipe() -> DeviceRecipe:
    """The shipped D.solo shape: a plain state spin (no swap, develop 'state')."""
    return _device("D.solo")


def check_a_bass_led_solo_seats_the_figure_on_the_LOWER_voice() -> None:
    """The whole point: a bass owner slice must move the FIGURE, not merely relabel the span. The planned
    texture must seat its runner on the layout's bass and below its principal (`runner_above` False)."""
    specs = _spin(recipe=_solo_recipe(), start_bar=1, bars=2, key="C", cell=_CELL,
                  progression=_WALK, owners=_BASS_SLICE, foundation=_FOUNDATION, develop_plan=None)
    assert len(specs) == 1, f"a plain state spin is one span, got {len(specs)}"
    assert specs[0].lead_part == _FOUNDATION
    texture = texture_of(spec=_planned(_BASS_SLICE)[0])
    assert texture.runner == _TWO_VOICE.bass, (
        f"a bass-led solo must carry the figure on the layout's bass voice "
        f"({_TWO_VOICE.bass}), got {texture.runner} -- the solo keeps the runner, so a figure "
        f"left on the top voice would strand the WALK alone")
    assert texture.runner_above is False


def check_a_SOPRANO_slice_stays_soprano_led() -> None:
    """THE BYTE-IDENTITY FIXTURE. Every solo the planner does not draw into the bass gets a
    soprano slice, and must seat the figure exactly where the retired default did -- this is what
    keeps the ~80% of pieces the corpus leaves alone identical."""
    specs = _spin(recipe=_solo_recipe(), start_bar=1, bars=2, key="C", cell=_CELL,
                  progression=_WALK, owners=_SOPRANO_SLICE, foundation=_FOUNDATION, develop_plan=None)
    assert specs[0].lead_part == _FORMATION.first_in_order()
    texture = texture_of(spec=_planned(_SOPRANO_SLICE)[0])
    assert (texture.runner, texture.runner_above) == (_TWO_VOICE.top, True)


def check_a_CARRIER_SWAP_runs_the_owners_it_is_handed() -> None:
    """A trade no longer computes its own per-turn parts, so a slice it dropped in favour of its
    own arithmetic would be exactly the accidental-agreement failure this finding is about. Every
    bar of the realisation must carry the owner the schedule handed it. The slice is one the swap
    law can NEVER produce (it opens on the bass), so an ISA that recomputed the swap would fail."""
    owners = (1, 0, 0, 1)
    specs = realise_device(recipe=_device("D.trade"), start_bar=1, bars=4, key="C",
                           cell=_CELL, progression=(1, 4, 5, 1), owners=owners, foundation=_FOUNDATION)
    per_bar = tuple(s.lead_part for s in specs for _ in range(s.bars))
    assert per_bar == owners, f"a trade must run its owner slice {owners} bar by bar, got {per_bar}"


def check_a_VARYING_slice_on_a_plain_spin_is_refused() -> None:
    """REJECT FIXTURE. A plain spin runs ONE carrier for its whole span; a slice that changes owner
    mid-span would be silently collapsed onto its first bar. It must throw."""
    with pytest.raises(AssertionError, match="runs ONE carrier"):
        realise_device(recipe=_solo_recipe(), start_bar=1, bars=2, key="C", cell=_CELL,
                       progression=_WALK, owners=(0, 1), foundation=_FOUNDATION)


def check_a_DEVELOP_ROSALIA_runs_the_bass_owner_it_is_handed() -> None:
    """The retired "soprano-led by definition" refusal is now a must-PASS (K2): the texture preset's `develop`
    selector decides which part a rosalia seats and the ISA reads it, so a constant bass slice seats the develop
    figure on the bass rather than being refused or dropped back onto the soprano."""
    specs = realise_device(recipe=_device("D.sequence.down"), start_bar=1, bars=2, key="C",
                           cell=_CELL, progression=_WALK, owners=_BASS_SLICE, foundation=_FOUNDATION)
    assert [(s.lead_part, s.spun_develop) for s in specs] == [(_FOUNDATION, "descend")], specs
    (planned,) = plan_texture(figurations=specs, owners=of_bars(first_bar=1, owners=list(_BASS_SLICE),
                                                               causes=["spin"] * 2),
                              scoring=_scoring(), base_subdivision=4, seat_targets=a_seat_targets())
    assert texture_of(spec=planned).runner == _TWO_VOICE.bass


def check_a_PEDAL_REFUSES_its_foundation_as_owner() -> None:
    """REJECT FIXTURE. A pedal's registers are its own (the foundation holds, ONE other part arpeggiates
    above). An all-foundation slice and a MIXED one are refused: a check of the first bar alone would pass
    the second. The foundation is the one the ISA is HANDED, never a literal part 1: on a three-part
    keyboard (foundation 2) part 2 is refused, a mixed slice of two upper parts is refused, and the first
    part is accepted."""
    for owners, foundation in (((1,) * 3, 1), ((0, 1, 0), 1), ((2,) * 3, 2), ((0, 1, 0), 2)):
        with pytest.raises(AssertionError, match=f"holds its degree in the foundation \\(part {foundation}\\)"):
            realise_device(recipe=_device("D.pedal"), start_bar=1, bars=3, key="C",
                           cell=_CELL, progression=(5, 5, 5), owners=owners, foundation=foundation)
    (spec,) = realise_device(recipe=_device("D.pedal"), start_bar=1, bars=3, key="C",
                             cell=_CELL, progression=(5, 5, 5), owners=(0,) * 3, foundation=2)
    assert spec.lead_part == 0


def check_an_owner_slice_of_the_WRONG_LENGTH_is_refused() -> None:
    """REJECT FIXTURE. The schedule gives one owner per bar; a short or long slice means the owner
    schedule and the block tiling disagree, and neither end may be guessed."""
    for owners in ((_FOUNDATION,), (_FOUNDATION,) * 3):
        with pytest.raises(AssertionError, match="exactly one owner per bar"):
            realise_device(recipe=_solo_recipe(), start_bar=1, bars=2, key="C", cell=_CELL,
                           progression=_WALK, owners=owners, foundation=_FOUNDATION)


@pytest.mark.parametrize("owner", ["bass", "tenor", -1, True])
def check_an_owner_that_is_no_part_index_is_refused(owner: object) -> None:
    """REJECT FIXTURE. An owner is a part index; a role name (the pre-K3 spelling), a typo, a negative index
    or a bool must not seat a figure nowhere."""
    with pytest.raises(AssertionError, match="an owner is a part index"):
        realise_device(recipe=_solo_recipe(), start_bar=1, bars=2, key="C", cell=_CELL,
                       progression=_WALK, owners=(owner, owner), foundation=_FOUNDATION)  # type: ignore[arg-type]


def _scoring() -> Scoring:
    """The two-voice fixture scoring carrying its formation (keyboard_2), as the texture planner requires."""
    return dataclasses.replace(a_scoring(), formation=_FORMATION)


def _planned(owners: tuple[int, ...]) -> tuple:
    """The solo device's spans with the texture the planner stamps over a `solo` owner turn (S1.0 C7, C21)."""
    specs = _spin(recipe=_solo_recipe(), start_bar=1, bars=2, key="C", cell=_CELL, progression=_WALK,
                  owners=owners, foundation=_FOUNDATION, develop_plan=None)
    schedule = of_bars(first_bar=1, owners=list(owners), causes=["solo"] * len(owners))
    return tuple(plan_texture(figurations=specs, owners=schedule, scoring=_scoring(), base_subdivision=4,
                              seat_targets=a_seat_targets()))


def check_the_trace_names_the_voice_that_actually_RESTS() -> None:
    """D003: the run's own explanation must state the truth. The op line said "bass tacet"
    unconditionally; on a bass-led solo the SOPRANO is the silent one. Since S1.0 C21 it names the voice
    the span's texture seats T."""
    recipe = _solo_recipe()
    bass = _planned(_BASS_SLICE)
    sop = _planned(_SOPRANO_SLICE)
    assert "soprano tacet" in op_line(recipe=recipe, specs=bass, from_key="C", to_key="C", formation=_FORMATION)
    assert "bass tacet" in op_line(recipe=recipe, specs=sop, from_key="C", to_key="C", formation=_FORMATION)


def check_a_solo_span_with_no_planned_tacet_seat_is_refused_by_the_trace() -> None:
    """Must-reject: the trace reads the plan's T seat, never works the silent voice out again."""
    bare = tuple(_spin(recipe=_solo_recipe(), start_bar=1, bars=2, key="C", cell=_CELL, progression=_WALK,
                       owners=_BASS_SLICE, foundation=_FOUNDATION, develop_plan=None))
    with pytest.raises(AssertionError, match="seats no voice tacet"):
        op_line(recipe=_solo_recipe(), specs=bare, from_key="C", to_key="C", formation=_FORMATION)
    sounding = tuple(plan_texture(figurations=list(bare), scoring=_scoring(), base_subdivision=4,
                                  owners=of_bars(first_bar=1, owners=list(_BASS_SLICE),
                                                 causes=["spin"] * 2), seat_targets=a_seat_targets()))
    with pytest.raises(AssertionError, match="seats no voice tacet"):
        op_line(recipe=_solo_recipe(), specs=sounding, from_key="C", to_key="C", formation=_FORMATION)


_SOLO_SEEDS: range = range(1, 201)


def check_the_solo_part_is_the_formations_foundation_or_its_first_part() -> None:
    """`solo_lead_part` answers a PART of the formation it is handed (K2): the foundation or the first part,
    never an index read off the voice count. On keyboard_3_rh the foundation is part 2, so the lower draw lands
    there and never on the middle part; the per-seed draw is the formation's alone (the same seed picks the
    foundation on keyboard_2 exactly when it does on keyboard_3_rh). Both answers occur over the seeds, the
    lower one at a minority share, so neither half is passed vacuously."""
    two, three = load_formation("keyboard_2"), load_formation("keyboard_3_rh")
    picks_two = [solo_lead_part(brief=a_brief(seed=s), formation=two) for s in _SOLO_SEEDS]
    picks_three = [solo_lead_part(brief=a_brief(seed=s), formation=three) for s in _SOLO_SEEDS]
    assert set(picks_two) == {0, 1} and set(picks_three) == {0, 2}, (set(picks_two), set(picks_three))
    assert [p == two.foundation() for p in picks_two] == [p == three.foundation() for p in picks_three]
    assert 0 < picks_two.count(1) < len(_SOLO_SEEDS) // 2, picks_two.count(1)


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
