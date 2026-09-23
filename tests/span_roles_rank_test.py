"""register.span_frame.span_roles, keyed on RANK (prelude_voices.md S10 S1.0 C2, RQ10).

A lead role names the rank the figure rides; the walk takes the other outer rank; the layout
seats both. Pinned here: the five role values for both leads at N=2 and N=3 (written out by
hand, not derived through the code under test), the principal rule (the walk is the register
bass unless the figure is there), the closed role set DERIVED from the rank map, and the refusal
of a role that names no rank -- at FigurationSpec construction and by span_roles itself.
"""
import dataclasses

import pytest

from common.constants import (
    FIGURATION_LEAD_RANK,
    FIGURATION_LEAD_ROLES,
    FIGURATION_LOWER_TARGET_MIDI,
    FIGURATION_UPPER_TARGET_MIDI,
)
from common.testing.dto_builders import a_figuration_spec
from common.voice_layout import dense
from register.span_frame import SpanRoles, span_roles

_UP: int = FIGURATION_UPPER_TARGET_MIDI
_LO: int = FIGURATION_LOWER_TARGET_MIDI


@pytest.mark.parametrize("voices, lead_role, expected", [
    (2, "soprano", SpanRoles(fig_voice=0, walk_voice=1, fig_target=_UP, walk_target=_LO, fig_is_upper=True)),
    (2, "bass", SpanRoles(fig_voice=1, walk_voice=0, fig_target=_LO, walk_target=_UP, fig_is_upper=False)),
    (3, "soprano", SpanRoles(fig_voice=0, walk_voice=2, fig_target=_UP, walk_target=_LO, fig_is_upper=True)),
    (3, "bass", SpanRoles(fig_voice=2, walk_voice=0, fig_target=_LO, walk_target=_UP, fig_is_upper=False)),
])
def check_the_roles_resolve_by_rank(voices: int, lead_role: str, expected: SpanRoles) -> None:
    assert span_roles(spec=a_figuration_spec(lead_role=lead_role), layout=dense(voice_count=voices)) == expected


@pytest.mark.parametrize("voices", [2, 3, 4])
def check_the_walk_is_the_register_bass_unless_the_figure_is_there(voices: int) -> None:
    layout = dense(voice_count=voices)
    soprano_led = span_roles(spec=a_figuration_spec(lead_role="soprano"), layout=layout)
    bass_led = span_roles(spec=a_figuration_spec(lead_role="bass"), layout=layout)
    assert soprano_led.walk_voice == layout.bass
    assert bass_led.fig_voice == layout.bass and bass_led.walk_voice == layout.top
    inner = set(layout.present) - {layout.top, layout.bass}
    assert not inner & {soprano_led.fig_voice, soprano_led.walk_voice, bass_led.fig_voice, bass_led.walk_voice}


def check_the_role_set_is_derived_from_the_rank_map() -> None:
    assert FIGURATION_LEAD_ROLES == frozenset(FIGURATION_LEAD_RANK)


def check_a_role_naming_no_rank_is_refused_at_construction() -> None:
    with pytest.raises(AssertionError, match="lead_role must be one of"):
        a_figuration_spec(lead_role="alto")


def check_a_role_naming_no_rank_is_refused_by_span_roles() -> None:
    spec = a_figuration_spec()
    object.__setattr__(spec, "lead_role", "alto")      # past the constructor's own guard
    assert dataclasses.is_dataclass(spec)
    with pytest.raises(AssertionError, match="names no rank"):
        span_roles(spec=spec, layout=dense(voice_count=2))
