"""Planned staff homes (prelude_voices.md S4.10 "Engraving", S10 C20; R18, RQ3).

A texture preset's voices take their home staff from the plan -- the frame's home centre against the split,
an exact split to the staff the part's body seats it on (`part_staff`); every other genre, and every layout with
no grand staff, keeps the
realised median. Must-rejects (E007): a texture preset engraved with no plan, a texture preset whose plan
carries no frame -- with a register slice (no median fallback) or without one (the rank-order branch RQ3
gave prelude_arch until S1.1a, deleted) -- a frame homing other voices than the scoring seats, three voices
native to one staff, and a sounding voice with no planned home.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain_register import ApexSpan, GatherSpec, HomeBand, RegisterFrame
from common.formation_load import load_formation
from common.testing.dto_builders import a_brief, a_instrument, a_plan, a_scoring
from output.bar_geometry import BarGeometry
from output.layout_types import LayoutConfig, StaffAssignment
from output.score_types import NotatedNote
from output.staff_assign import assign_staves
from output.staff_home_planned import planned_homes
from tests.formed_scoring import formed, with_bodies_reversed

_CONFIG = LayoutConfig(policy="grand_staff")


def _frame(centres: dict[int, float]) -> RegisterFrame:
    voices = tuple(centres)
    return RegisterFrame(home={v: HomeBand(centre=c, half_width=3) for v, c in centres.items()},
                         shape={v: "flat" for v in voices}, opening={v: 0 for v in voices},
                         apex=ApexSpan(bar_lo=1, bar_hi=4, midi_by_voice={v: 84 for v in voices}),
                         gather=GatherSpec(bars_from_end=2, target_by_voice={v: 60 for v in voices}), home_shift=None)


def _brief(*, texture: str = "runner_companions_2v", register_slice: str = "preludes"):
    return replace(a_brief(genre="prelude"), texture=texture, register_slice=register_slice)


def _homes(centres: dict[int, float], scoring=None) -> dict[int, int] | None:
    plan = replace(a_plan(genre="prelude"), register_frame=_frame(centres))
    return planned_homes(plan=plan, brief=_brief(), scoring=scoring or formed(a_scoring(), formation="keyboard_2"), config=_CONFIG)


def check_no_texture_keeps_the_realised_median() -> None:
    assert planned_homes(plan=None, brief=_brief(texture=""), scoring=a_scoring(), config=_CONFIG) is None


@pytest.mark.parametrize("policy", ["single_staff", "one_per_voice"])
def check_a_layout_with_no_grand_staff_keeps_the_realised_median(policy: str) -> None:
    """Homes are a grand-staff fact: a texture preset engraved on one staff, or a staff per voice, plans none."""
    plan = replace(a_plan(genre="prelude"), register_frame=_frame({0: 70.0, 1: 54.0}))
    assert planned_homes(plan=plan, brief=_brief(), scoring=a_scoring(), config=LayoutConfig(policy=policy)) is None


@pytest.mark.parametrize("centres, homes", [
    ({0: 70.0, 1: 54.0}, {0: 1, 1: 2}),
    ({0: 64.5, 1: 61.0}, {0: 1, 1: 1}),
    ({0: 60.0, 1: 48.0}, {0: 1, 1: 2}),
], ids=["apart", "both above middle C", "a tie at middle C to the part's body staff"])
def check_the_frames_home_centre_decides_the_staff(centres: dict[int, float], homes: dict[int, int]) -> None:
    assert _homes(centres) == homes


def check_the_tie_follows_the_bodys_order_not_the_rank() -> None:
    """Part 1 sits exactly on middle C: the staff its body seats it on decides (nvoice_parts.md S10.6 item 90) --
    the lower staff as keyboard_2 ships, the upper where the body's order is read bottom to top and part 1 is its
    first part (rank order would put it lower either way)."""
    reversed_keyboard = replace(a_scoring(preferences={0: "low", 1: "high"}),
                                formation=with_bodies_reversed(load_formation("keyboard_2")))
    assert _homes({0: 72.0, 1: 60.0}, scoring=reversed_keyboard) == {0: 1, 1: 1}
    assert _homes({0: 72.0, 1: 60.0}) == {0: 1, 1: 2}


def check_a_frameless_texture_preset_with_no_slice_is_refused_not_ranked() -> None:
    """Must-reject (S1.1a): a texture preset that declares no register slice, and so reaches the engraver with
    no frame, is refused naming the fix. Falsifiable: the deleted RQ3 branch returned the rank order
    {0: 1, 1: 2} here instead."""
    plan = replace(a_plan(genre="prelude_arch"), register_frame=None)
    with pytest.raises(AssertionError, match=r"register slice '' but its plan carries no register frame.*"
                                             r"never the layout's rank order.*declares `register_slice:`"):
        planned_homes(plan=plan, brief=_brief(texture="arch_2v", register_slice=""), scoring=a_scoring(),
                      config=_CONFIG)


def check_a_texture_preset_engraved_without_its_plan_is_refused() -> None:
    """Must-reject: the plan is where the homes come from."""
    with pytest.raises(AssertionError, match="pass plan= to engrave_score"):
        planned_homes(plan=None, brief=_brief(), scoring=a_scoring(), config=_CONFIG)


def check_a_sliced_texture_genre_without_its_frame_is_refused() -> None:
    """Must-reject: no median fallback."""
    plan = replace(a_plan(genre="prelude"), register_frame=None)
    with pytest.raises(AssertionError, match="carries no register frame"):
        planned_homes(plan=plan, brief=_brief(), scoring=a_scoring(), config=_CONFIG)


@pytest.mark.parametrize("centres", [{0: 70.0}, {0: 70.0, 1: 54.0, 2: 48.0}], ids=["a seat missing", "a seat extra"])
def check_a_frame_homing_other_voices_than_the_scoring_seats_is_refused(centres: dict[int, float]) -> None:
    with pytest.raises(AssertionError, match="the register frame homes voices"):
        _homes(centres)


def check_three_voices_native_to_one_staff_are_refused() -> None:
    scoring = formed(a_scoring(assignments={v: a_instrument(name=f"v{v}") for v in (0, 1, 2)},
                               preferences={0: "high", 1: "mid", 2: "low"}), formation="keyboard_3_rh")
    plan = replace(a_plan(genre="prelude", voice_count=3), register_frame=_frame({0: 74.0, 1: 68.0, 2: 62.0}))
    with pytest.raises(AssertionError, match="planned native to staff 1"):
        planned_homes(plan=plan, brief=_brief(), scoring=scoring, config=_CONFIG)


# ---- the engraver reads the planned home ------------------------------------------------------------------------

def _note(*, voice: int, midi: int, bar: int) -> NotatedNote:
    return NotatedNote(onset=Fraction(bar - 1), duration=Fraction(1), bar=bar, voice=voice, is_rest=False, midi=midi,
                       letter="C", alter=0, octave=midi // 12 - 1, tie_start=False, tie_stop=False, degree=1)


def _assign(planned: dict[int, int] | None) -> StaffAssignment:
    notes = tuple(_note(voice=v, midi=m, bar=b) for b in (1, 2, 3, 4) for v, m in ((0, 84), (1, 72)))
    return assign_staves(notes=notes, scoring=formed(a_scoring(), formation="keyboard_2"), policy="grand_staff", split=_CONFIG.split_point,
                         hysteresis=_CONFIG.hysteresis, min_dwell=_CONFIG.min_dwell, ledger_limit=_CONFIG.ledger_limit,
                         geometry=BarGeometry(metre=(4, 4), total_bars=4, anacrusis=Fraction(0)),
                         planned_homes=planned)


def _voice_one(assignment: StaffAssignment) -> set[tuple[int, int]]:
    """(staff, engraving voice number) of every voice-1 note (the notes alternate voice 0, voice 1)."""
    return {(assignment.staff_index[i], assignment.voice_number[i]) for i in range(1, 8, 2)}


def check_a_voice_above_middle_c_with_a_lower_planned_home_engraves_on_the_lower_staff() -> None:
    """Voice 1 sounds C5 throughout -- its median is above middle C, so the median homes it on the upper staff
    as the second voice there (number 2); its planned home is the lower, and there it is engraved as that
    staff's first voice (number 3), on ledger lines, since the upper staff is occupied and it never migrates."""
    assert _voice_one(_assign(None)) == {(1, 2)}
    assert _voice_one(_assign({0: 1, 1: 2})) == {(2, 3)}


def check_a_sounding_voice_with_no_planned_home_is_refused() -> None:
    with pytest.raises(AssertionError, match="have no planned home"):
        _assign({0: 1})
