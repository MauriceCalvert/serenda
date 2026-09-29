"""register.span_frame.span_roles, keyed on RANK (prelude_voices.md S10 S1.0 C2, RQ10; nvoice_parts.md K3).

A span's lead PART names the rank the figure rides by the seat it occupies (a part index IS its voice); the walk
takes the other outer rank; the layout seats both. Pinned here: the five role values for both outer leads at
N=2 and N=3, and for a span with no lead part (a Form that plans no owner schedule: the top seat), written out by
hand, not derived through the code under test; the principal rule (the walk is the register bass unless the
figure is there); the closed rank set, one register target per outer rank; and the refusals -- a lead part that
is no part index at FigurationSpec construction, and a part on no outer seat (an inner part, or one the layout
does not seat) by span_roles itself.
"""
import pytest

from common.constants import (
    FIGURATION_LOWER_TARGET_MIDI,
    FIGURATION_RANK_BASS,
    FIGURATION_RANK_TARGET_MIDI,
    FIGURATION_RANK_TOP,
    FIGURATION_UPPER_TARGET_MIDI,
)
from common.testing.dto_builders import a_figuration_spec
from common.voice_layout import dense
from register.span_frame import SpanRoles, span_roles

_UP: int = FIGURATION_UPPER_TARGET_MIDI
_LO: int = FIGURATION_LOWER_TARGET_MIDI
_TOP_LED_2 = SpanRoles(fig_voice=0, walk_voice=1, fig_target=_UP, walk_target=_LO, fig_is_upper=True)
_TOP_LED_3 = SpanRoles(fig_voice=0, walk_voice=2, fig_target=_UP, walk_target=_LO, fig_is_upper=True)


@pytest.mark.parametrize("voices, lead_part, expected", [
    (2, 0, _TOP_LED_2),
    (2, 1, SpanRoles(fig_voice=1, walk_voice=0, fig_target=_LO, walk_target=_UP, fig_is_upper=False)),
    (2, None, _TOP_LED_2),
    (3, 0, _TOP_LED_3),
    (3, 2, SpanRoles(fig_voice=2, walk_voice=0, fig_target=_LO, walk_target=_UP, fig_is_upper=False)),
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


def check_the_rank_set_is_the_two_outer_ranks_each_with_its_target() -> None:
    assert FIGURATION_RANK_TARGET_MIDI == {FIGURATION_RANK_TOP: _UP, FIGURATION_RANK_BASS: _LO}


@pytest.mark.parametrize("lead_part", [-1, "alto", True, 1.0])
def check_a_lead_part_that_is_no_part_index_is_refused_at_construction(lead_part: object) -> None:
    with pytest.raises(AssertionError, match="lead_part must be a part index"):
        a_figuration_spec(lead_part=lead_part)  # type: ignore[arg-type]


@pytest.mark.parametrize("voices, lead_part", [(3, 1), (4, 1), (4, 2), (2, 2)])
def check_a_part_on_no_outer_seat_is_refused_by_span_roles(voices: int, lead_part: int) -> None:
    """An inner part (N=3's middle, N=4's two), and a part the layout does not seat, name no rank."""
    with pytest.raises(AssertionError, match="sits on neither outer seat"):
        span_roles(spec=a_figuration_spec(lead_part=lead_part), layout=dense(voice_count=voices))
