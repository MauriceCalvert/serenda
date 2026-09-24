"""Planned staff homes for the texture presets (prelude_voices.md S4.10 "Engraving", S10 C20; R18, RQ3).

A grand staff seats each voice at a HOME staff and lets it make committed excursions onto the other
(`staff_assign`). HEAD took every home from the voice's realised median against the split. A texture preset's
voices take theirs from the PLAN: the register frame's home for the voice (its `home[voice].centre`, not the
script target) against the layout's split point, an exact split going to the scoring's register preference --
the one divide `staff_excursion.staff_of_centre` draws for both. A texture genre that draws no frame
(`ResolvedBrief.draws_register_frame`: it declares no register slice, prelude_arch before S1.1a) takes the
layout's rank order, the top voice on the upper staff and the rest on the lower (RQ3): a plan fact read through the SEAT layout, the one planned exception
to "the output decides by pitch" (voice_layout's module docstring); the excursions, stems and numbering still
decide by the sounding register. One that declares a slice and still reaches the engraver frameless is refused,
never read off the realised median. A genre with no texture preset, or a layout with no grand staff, keeps the
median (None). Engraving only: no note moves.

N=4's {S, A} / {T, B} allocation is S5's (its build list): no four-voice texture preset exists at S1.0, and
centres that would seat three natives on one staff are refused here, never mis-seated.
"""
from common.constants import (NOTATION_MAX_NATIVES, NOTATION_POLICY_GRAND_STAFF, NOTATION_STAFF_LOWER,
                              NOTATION_STAFF_UPPER)
from common.domain import FormalPlan, ResolvedBrief, Scoring
from common.domain_register import RegisterFrame
from common.voice_layout import VoiceLayout, from_scoring
from output.layout_types import LayoutConfig
from output.staff_excursion import staff_of_centre



def planned_homes(*, plan: FormalPlan | None, brief: ResolvedBrief, scoring: Scoring,
                  config: LayoutConfig) -> dict[int, int] | None:
    """voice -> its planned home staff, or None where the genre plans no texture or the layout is no grand staff."""
    if not brief.texture or config.policy != NOTATION_POLICY_GRAND_STAFF:   # the one policy with homes
        return None
    assert plan is not None, (
        f"{brief.genre}: a texture preset ({brief.texture}) engraves its staff homes from its plan, and none was "
        f"given -- pass plan= to engrave_score")
    layout: VoiceLayout = from_scoring(scoring=scoring)
    frame: RegisterFrame | None = plan.register_frame
    assert all(v in scoring.preferences for v in layout.present), (
        f"{brief.genre}: the scoring seats {layout.present} but states register preferences for "
        f"{sorted(scoring.preferences)} -- a planned home's tie needs every seated voice's")
    if frame is None:
        assert not brief.draws_register_frame, (
            f"{brief.genre} declares register slice {brief.register_slice!r} and texture {brief.texture!r}, but its "
            f"plan carries no register frame: a planned staff home reads the frame's home, never the realised "
            f"median -- the frame is drawn in formal_planner.plan")
        homes: dict[int, int] = {v: NOTATION_STAFF_UPPER if v == layout.top else NOTATION_STAFF_LOWER
                                 for v in layout.present}
    else:
        assert sorted(frame.home) == list(layout.present), (
            f"{brief.genre}: the register frame homes voices {sorted(frame.home)} but the scoring seats "
            f"{layout.present} -- the frame is drawn for the scoring's layout (register_frame_draw)")
        homes = {v: staff_of_centre(frame.home[v].centre, config.split_point, scoring.preferences[v])
                 for v in layout.present}
    for staff in (NOTATION_STAFF_UPPER, NOTATION_STAFF_LOWER):
        natives: list[int] = sorted(v for v, s in homes.items() if s == staff)
        assert len(natives) <= NOTATION_MAX_NATIVES, (
            f"{brief.genre}: {len(natives)} voices {natives} are planned native to staff {staff}; a staff holds at most "
            f"{NOTATION_MAX_NATIVES} (R18) -- re-plan the homes")
    return homes
