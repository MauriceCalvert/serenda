"""#0359: WHICH voice carries an unaccompanied `D.solo` line is drawn, not a literal.

Two literals used to agree by accident. The device ISA hardcoded `role="soprano"` on a plain
state spin, and render seam 3b hardcoded `n.voice == 0`; because every solo span was therefore
soprano-led, keeping voice 0 happened to keep the FIGURE. Change one without the other and the
solo keeps the WALK instead -- an unaccompanied accompaniment. These check the pair moves
together: the ISA seats the figure on the drawn register, and the seam reads the role rather
than a constant.
"""
from fractions import Fraction

import pytest

from common.constants_two_voice_texture import SOLO_LOWER_VOICE_PIECE_SHARE
from common.domain import GestureCell
from common.voice_layout import VoiceLayout
from device_schedule.device_schedule_device_isa import _SPUN, _spin, realise_device
from device_schedule.device_schedule_recipe_types import DeviceRecipe
from device_schedule.device_schedule_plan_tree_op import op_line
from register.span_frame import span_roles

_CELL = GestureCell(intervals=(2, -3), durations=(Fraction(1, 16),) * 3)
_WALK: tuple[int, ...] = (1, 4)
_TWO_VOICE = VoiceLayout(present=(0, 1))


def _solo_recipe() -> DeviceRecipe:
    """The shipped D.solo shape: a plain state spin (no swap, develop 'state')."""
    from composition_model.device_schedule_geometry import recipes
    return recipes().device("D.solo")


def check_a_bass_led_solo_seats_the_figure_on_the_LOWER_voice() -> None:
    """The whole point: lead_role 'bass' must move the FIGURE, not merely relabel the span.
    span_roles must resolve fig_voice to the layout's bass and the vertical sense to False."""
    specs = _spin(recipe=_solo_recipe(), start_bar=1, bars=2, key="C", cell=_CELL,
                  progression=_WALK, total_bars=8, develop_plan=None, lead_role="bass")
    assert len(specs) == 1, f"a plain state spin is one span, got {len(specs)}"
    assert specs[0].lead_role == "bass"
    roles = span_roles(spec=specs[0], layout=_TWO_VOICE)
    assert roles.fig_voice == _TWO_VOICE.bass, (
        f"a bass-led solo must carry the figure on the layout's bass voice "
        f"({_TWO_VOICE.bass}), got {roles.fig_voice} -- seam 3b keeps fig_voice, so a figure "
        f"left on the top voice would strand the WALK alone")
    assert roles.fig_is_upper is False


def check_the_default_stays_soprano_led() -> None:
    """THE BYTE-IDENTITY FIXTURE. Every caller that does not draw a role must be unchanged --
    this is what keeps the ~80% of pieces the corpus leaves alone identical."""
    specs = _spin(recipe=_solo_recipe(), start_bar=1, bars=2, key="C", cell=_CELL,
                  progression=_WALK, total_bars=8, develop_plan=None)
    assert specs[0].lead_role == "soprano"
    assert span_roles(spec=specs[0], layout=_TWO_VOICE).fig_voice == _TWO_VOICE.top


def check_a_CARRIER_SWAP_REFUSES_a_drawn_role() -> None:
    """REJECT FIXTURE. A trade computes its own per-turn roles, so an override would be silently
    dropped -- exactly the accidental-agreement failure this finding is about. It must throw."""
    from composition_model.device_schedule_geometry import recipes
    with pytest.raises(AssertionError, match="PLAIN state spin"):
        realise_device(recipe=recipes().device("D.trade"), start_bar=1, bars=4, key="C",
                       cell=_CELL, progression=(1, 4, 5, 1), total_bars=8, lead_role="bass")


def check_a_PEDAL_REFUSES_a_drawn_role() -> None:
    """REJECT FIXTURE. A pedal's registers are its own (bass holds, arpeggio moves above)."""
    from composition_model.device_schedule_geometry import recipes
    with pytest.raises(AssertionError, match="PLAIN state spin"):
        realise_device(recipe=recipes().device("D.pedal"), start_bar=1, bars=3, key="C",
                       cell=_CELL, progression=(5, 5, 5), total_bars=8, lead_role="bass")


def check_an_UNKNOWN_role_is_refused() -> None:
    """REJECT FIXTURE. The role set is closed; a typo must not seat a figure nowhere."""
    with pytest.raises(AssertionError, match="the roles are"):
        realise_device(recipe=_solo_recipe(), start_bar=1, bars=2, key="C", cell=_CELL,
                       progression=_WALK, total_bars=8, lead_role="tenor")


def check_the_trace_names_the_voice_that_actually_RESTS() -> None:
    """D003: the run's own explanation must state the truth. The op line said "bass tacet"
    unconditionally; on a bass-led solo the SOPRANO is the silent one."""
    recipe = _solo_recipe()
    bass = _spin(recipe=recipe, start_bar=1, bars=2, key="C", cell=_CELL, progression=_WALK,
                 total_bars=8, develop_plan=None, lead_role="bass")
    sop = _spin(recipe=recipe, start_bar=1, bars=2, key="C", cell=_CELL, progression=_WALK,
                total_bars=8, develop_plan=None)
    assert "soprano tacet" in op_line(recipe=recipe, specs=tuple(bass), from_key="C", to_key="C")
    assert "bass tacet" in op_line(recipe=recipe, specs=tuple(sop), from_key="C", to_key="C")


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
