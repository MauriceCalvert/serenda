"""Planned staff homes for the texture presets (prelude_voices.md S4.10 "Engraving", S10 C20; R18, RQ3).

A grand staff seats each voice at a HOME staff and lets it make committed excursions onto the other
(`staff_assign`). HEAD took every home from the voice's realised median against the split. A texture preset's
voices take theirs from the PLAN: the register frame's home for the voice (its `home[voice].centre`, not the
script target) against the layout's split point, an exact split going to the staff the part's body seats it on
(`part_staff`, nvoice_parts.md S10.6 item 90) -- the one divide `staff_excursion.staff_of_centre` draws for both. That is a plan fact, the one planned exception
to "the output decides by pitch" (the output decides every other home by pitch); the excursions, stems and numbering still
decide by the sounding register. A texture preset that reaches the engraver with no frame is refused: every
texture genre declares a register slice, so its plan carries the frame (`ResolvedBrief.draws_register_frame`),
and a missing one is never read off a rank order or the realised median. The rank-order branch
(RQ3) that seated prelude_arch while it drew no frame was deleted at S1.1a, when it joined the register plan.
A genre with no texture preset, or a layout with no grand staff, keeps the median (None). Engraving only: no
note moves.

A part whose body DECLARES `staff_of` (R18's {S, A} / {T, B}, four-part grand-staff formations; nvoice_parts.md S10.6
item 90, 2026-10-07) is planned on its declared staff, ahead of its frame centre (`part_staff.declared_staff`). No
four-voice texture preset exists, and centres that would seat three natives on one staff are refused here, never
mis-seated.
"""
from common.constants import (NOTATION_MAX_NATIVES, NOTATION_POLICY_GRAND_STAFF, NOTATION_STAFF_LOWER,
                              NOTATION_STAFF_UPPER)
from common.domain import FormalPlan, ResolvedBrief, Scoring
from common.domain_register import RegisterFrame
from output.layout_types import LayoutConfig
from output.part_staff import declared_staff, part_staff
from output.staff_excursion import staff_of_centre


def _planned(*, scoring: Scoring, voice: int, centre: float, split: int) -> int:
    """*voice*'s planned home: the staff its body declares, else its frame centre against the split."""
    declared: int | None = declared_staff(scoring=scoring, voice=voice)
    if declared is not None:
        return declared
    return staff_of_centre(centre, split, part_staff(scoring=scoring, voice=voice))


def planned_homes(*, plan: FormalPlan | None, brief: ResolvedBrief, scoring: Scoring,
                  config: LayoutConfig) -> dict[int, int] | None:
    """voice -> its planned home staff, or None where the genre plans no texture or the layout is no grand staff."""
    if not brief.texture or config.policy != NOTATION_POLICY_GRAND_STAFF:   # the one policy with homes
        return None
    assert plan is not None, (
        f"{brief.genre}: a texture preset ({brief.texture}) engraves its staff homes from its plan, and none was "
        f"given -- pass plan= to engrave_score")
    parts: tuple[int, ...] = tuple(sorted(scoring.assignments))
    frame: RegisterFrame | None = plan.register_frame
    assert frame is not None, (
        f"{brief.genre}: texture preset {brief.texture!r} reaches the engraver with register slice "
        f"{brief.register_slice!r} but its plan carries no register frame: a planned staff home reads the frame's "
        f"home, never a rank order or the realised median -- a texture genre declares `register_slice:` "
        f"and formal_planner.plan draws its frame")
    assert sorted(frame.home) == list(parts), (
        f"{brief.genre}: the register frame homes voices {sorted(frame.home)} but the scoring's parts are "
        f"{parts} -- the frame is drawn for the scoring's parts (register_frame_draw)")
    homes: dict[int, int] = {v: _planned(scoring=scoring, voice=v, centre=frame.home[v].centre,
                                         split=config.split_point)
                             for v in parts}
    for staff in (NOTATION_STAFF_UPPER, NOTATION_STAFF_LOWER):
        natives: list[int] = sorted(v for v, s in homes.items() if s == staff)
        assert len(natives) <= NOTATION_MAX_NATIVES, (
            f"{brief.genre}: {len(natives)} voices {natives} are planned native to staff {staff}; a staff holds at most "
            f"{NOTATION_MAX_NATIVES} (R18) -- re-plan the homes")
    return homes
