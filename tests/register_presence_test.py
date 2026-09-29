"""The register plan's presence rule (`planner.register_presence`; prelude_voices.md S4.5 "Script and presence",
S10 S1.4): the texture's seats are the authority for R/C/H/T, so the runner is never scripted and a non-runner is None
in the script exactly where its seat is T.

Asserted in `register_driver_step.run_register_plan` right after the solve since S1.4 B3; the S1.4 dark reporter read it
first. The fixture is one soprano-led piece of four bars: a
sounding spun span (bars 1-2, the walk v1 the principal peer) and a D.solo span (bars 3-4, v1 tacet), its T seat
built directly in the form S1.4 B1 gives it, `(T, principal, rest, solo)`, so these fixtures outlive B1 unedited.
Each fault names its seat (voice, bar) as fields, and its text as the assert quotes it.
Must-rejects (E007): a window on a T seat, a sounding principal left None, a scripted runner, a span with no texture,
a figuration bar the script does not cover, the HEAD-shaped script (every walk scripted, the T bars too) -- whose
faults are exactly its T bars -- and `assert_presence` refusing by name.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.constants_figuration import FIGURE_FAMILY_DIALOGUE
from common.constants_texture import PRINCIPAL_BY_FAMILY, SEAT_MATERIAL_REST
from common.domain import FigurationSpec, GestureCell
from common.domain_register import BarWindow, RegisterScript
from common.domain_span_texture import SeatRole, SpanTexture
from common.testing.dto_builders import a_figuration_spec, a_seat_targets
from planner.register_presence import PresenceFault, assert_presence, presence_faults
from register.span_frame import seat_target

WALK = BarWindow(target=48, lo=45, hi=52)
CELL = GestureCell(intervals=(1, 1), durations=(Fraction(1, 4),) * 3)
RUNNER_SCRIPTED = "the runner is scripted -- its figure keeps its own trajectory"
SEATS = a_seat_targets()     # the seat targets the planner stamps on each seat (S3.3); the presence rule reads none


def _texture(*, principal: SeatRole) -> SpanTexture:
    """Runner v0 on the figure, above *principal* on v1."""
    runner = SeatRole(part=0, role="R", klass="runner", material="figure", cause=principal.cause,
                      target=seat_target(seats=SEATS, part=0, above_runner=False))
    return SpanTexture(seats=(runner, principal), principal_family=FIGURE_FAMILY_DIALOGUE,
                       strike_rule=PRINCIPAL_BY_FAMILY[FIGURE_FAMILY_DIALOGUE][2], runner_above=True)


def _span(*, start: int, principal: SeatRole, spun: bool) -> FigurationSpec:
    return replace(a_figuration_spec(start_bar=start, bars=2), figure_family=FIGURE_FAMILY_DIALOGUE,
                   texture=_texture(principal=principal), spun_cell=CELL if spun else None)


PRINCIPAL_TARGET: int = seat_target(seats=SEATS, part=1, above_runner=False)
SOUNDING = _span(start=1, principal=SeatRole(part=1, role="C", klass="principal", material="peer", cause="spin",
                                             target=PRINCIPAL_TARGET), spun=True)
SOLO = _span(start=3, principal=SeatRole(part=1, role="T", klass="principal", material=SEAT_MATERIAL_REST,
                                         cause="solo", target=PRINCIPAL_TARGET), spun=True)


def _script(*, walk: tuple[BarWindow | None, ...], runner: tuple[BarWindow | None, ...] = (None,) * 4) -> RegisterScript:
    return RegisterScript(bars={0: runner, 1: walk}, events=())


def check_a_script_keeping_the_textures_presence_has_no_fault() -> None:
    """The walk scripted where it sounds, None where it is tacet, the runner None throughout."""
    script = _script(walk=(WALK, WALK, None, None))
    assert presence_faults(script=script, figurations=[SOUNDING, SOLO]) == ()
    assert_presence(script=script, figurations=[SOUNDING, SOLO])


def check_a_window_on_a_tacet_seat_is_a_fault() -> None:
    faults = presence_faults(script=_script(walk=(WALK, WALK, WALK, None)), figurations=[SOUNDING, SOLO])
    assert faults == (PresenceFault(voice=1, bar=3, why="seat T is scripted -- a tacet seat is None in the script"),)
    assert faults[0].text() == "v1 bar 3: seat T is scripted -- a tacet seat is None in the script"


def check_a_sounding_principal_left_none_is_a_fault() -> None:
    faults = presence_faults(script=_script(walk=(WALK, None, None, None)), figurations=[SOUNDING, SOLO])
    assert faults == (PresenceFault(voice=1, bar=2, why="seat C sounds but is None in the script (= T)"),)


def check_a_scripted_runner_is_a_fault() -> None:
    """Also on a solo bar: the runner is the one voice a solo keeps, and it is never scripted either."""
    script = _script(walk=(WALK, WALK, None, None), runner=(WALK, None, None, WALK))
    assert presence_faults(script=script, figurations=[SOUNDING, SOLO]) == (
        PresenceFault(voice=0, bar=1, why=RUNNER_SCRIPTED), PresenceFault(voice=0, bar=4, why=RUNNER_SCRIPTED))


def check_the_head_shaped_script_faults_exactly_its_tacet_bars() -> None:
    """HEAD scripts every walk, a D.solo span's too: one fault per (T voice, T bar), nothing else."""
    faults = presence_faults(script=_script(walk=(WALK,) * 4), figurations=[SOUNDING, SOLO])
    assert [(fault.voice, fault.bar) for fault in faults] == [(1, 3), (1, 4)]


def check_a_span_without_a_texture_is_refused() -> None:
    with pytest.raises(AssertionError, match="span at bar 3 carries no planned texture"):
        presence_faults(script=_script(walk=(WALK,) * 4), figurations=[SOUNDING, replace(SOLO, texture=None)])


def check_a_figuration_bar_beyond_the_script_is_refused() -> None:
    """The solo's bar 4 lies past a three-bar script: never read as a silent seat."""
    script = RegisterScript(bars={0: (None,) * 3, 1: (WALK, WALK, None)}, events=())
    with pytest.raises(AssertionError, match="span at bar 3 seats voices \\[0, 1\\] at bar 4, outside the script"):
        presence_faults(script=script, figurations=[SOUNDING, SOLO])


def check_assert_presence_refuses_by_name() -> None:
    with pytest.raises(AssertionError, match="register plan presence .*'Script and presence', S1.4.*'v1 bar 3: seat T "
                                             "is scripted.*fix the walk span builder"):
        assert_presence(script=_script(walk=(WALK,) * 4), figurations=[SOUNDING, SOLO])
