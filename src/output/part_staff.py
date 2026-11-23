"""The staff a part's BODY seats it on (docs/Tier3_Design/nvoice_parts.md S9.1 S90; S10.6 item 90).

A body that DECLARES `staff_of` (R18's {S, A} / {T, B}; the four-part grand-staff formations) seats each part on its
declared staff, and that staff is the part's HOME on the grand staff (`declared_staff`): `staff_assign._grand_staff`
and `staff_home_planned` read it before the realised median and before a texture preset's planned centre, so one
player's four parts never put three natives on one staff when the alto's median falls below middle C (capriccio
D/1004, 2026-10-07). Its excursions are still judged by register. The loader guarantees a declared `staff_of`
names every part of a grand body that is its formation's only body (`common.formation_rules`).

A body that declares none homes each part by its register (`staff_excursion.home_staff`, the realised median; or
the planned home, `staff_home_planned`). Where the register sits exactly ON the split, and for a voice that only
rests, the register cannot say, and the body's FIRST part (`BodySpec.order[0]`, its top) goes on the upper staff
and every other part on the lower (`part_staff`). This replaced the scoring's rank preference ("high" for the top
seat of the layout), value-identical: a grand staff engraves ONE body (`staff_layout.config_for`), and every shipped
body lists its parts in part order.
"""
from common.constants import NOTATION_STAFF_LOWER, NOTATION_STAFF_UPPER
from common.domain import Scoring
from common.domain_formation import BodySpec, PartSpec
from output.staff_excursion import home_staff


def _seat(*, scoring: Scoring, voice: int) -> tuple[PartSpec, BodySpec]:
    """*voice*'s part and the body it rides, from the scoring's formation."""
    formation = scoring.formation
    assert formation is not None, (
        f"voice {voice}: a grand staff seats a part by its FORMATION's body (Scoring.formation, set by "
        f"driver_scoring.scoring_from_formation), and this scoring carries none -- give a test scoring its "
        f"shipped formation")
    assert 0 <= voice < len(formation.parts), (
        f"formation {formation.name!r} has parts 0..{len(formation.parts) - 1}; there is no voice {voice} to seat")
    part = formation.parts[voice]
    return part, formation.body(part.body)


def declared_staff(*, scoring: Scoring, voice: int) -> int | None:
    """The HOME staff (1 upper, 2 lower) *voice*'s body declares for it, None where the body declares no `staff_of`
    (module docstring)."""
    part, body = _seat(scoring=scoring, voice=voice)
    if not body.staff_of:
        return None
    staves = dict(body.staff_of)
    assert part.name in staves, (
        f"body {body.name!r} declares staff_of {staves} but declares no staff for part {part.name!r}: a declared "
        f"staff_of names every part of its body (common.formation_rules) -- load the formation through "
        f"common.formation_load")
    return staves[part.name]


def part_staff(*, scoring: Scoring, voice: int) -> int:
    """The staff (1 upper, 2 lower) *voice*'s body seats it on when its register cannot say: its declared staff,
    else its body's first part upper and every other part lower (module docstring)."""
    declared = declared_staff(scoring=scoring, voice=voice)
    if declared is not None:
        return declared
    part, body = _seat(scoring=scoring, voice=voice)
    return NOTATION_STAFF_UPPER if body.order[0] == part.name else NOTATION_STAFF_LOWER


def voice_home(*, scoring: Scoring, voice: int, midis: list[int], split: int,
               planned_homes: dict[int, int] | None) -> int:
    """*voice*'s HOME staff on a grand staff (`staff_assign._grand_staff`): the staff its body DECLARES, else its
    planned home (a texture preset, `staff_home_planned`), else its realised median *midis* against *split*; a
    median on the split, or a voice that only rests (*midis* empty), takes the staff its body seats it on."""
    declared = declared_staff(scoring=scoring, voice=voice)
    if declared is not None:
        return declared
    if planned_homes is not None:
        return planned_homes[voice]
    if not midis:
        return part_staff(scoring=scoring, voice=voice)
    return home_staff(midis, split, part_staff(scoring=scoring, voice=voice))
