"""The staff a part's BODY seats it on (docs/Tier3_Design/nvoice_parts.md S9.1 S90; S10.6 item 90).

A grand staff homes each voice by its register (`staff_excursion.home_staff`, the realised median; or the planned
home, `staff_home_planned`). Where the register sits exactly ON the split, and for a voice that only rests, the
register cannot say, and the FORMATION seats the part: its body's `staff_of` (R18's {S, A} / {T, B}, read from
KB4) or, with `staff_of` empty -- every shipped formation -- the body's FIRST part (`BodySpec.order[0]`, its top)
on the upper staff and every other part on the lower. This replaced the scoring's rank preference ("high" for the
top seat of the layout), value-identical: a grand staff engraves ONE body (`staff_layout.config_for`), and every
shipped body lists its parts in part order.
"""
from common.constants import NOTATION_STAFF_LOWER, NOTATION_STAFF_UPPER
from common.domain import Scoring


def part_staff(*, scoring: Scoring, voice: int) -> int:
    """The staff (1 upper, 2 lower) *voice*'s body seats it on when its register cannot say (module docstring)."""
    formation = scoring.formation
    assert formation is not None, (
        f"voice {voice}: a grand staff seats a part by its FORMATION's body (Scoring.formation, set by "
        f"driver_scoring.scoring_from_formation), and this scoring carries none -- give a test scoring its "
        f"shipped formation")
    assert 0 <= voice < len(formation.parts), (
        f"formation {formation.name!r} has parts 0..{len(formation.parts) - 1}; there is no voice {voice} to seat")
    part = formation.parts[voice]
    body = formation.body(part.body)
    assert not body.staff_of, (
        f"formation {formation.name!r} body {body.name!r} declares staff_of {dict(body.staff_of)}: a part's own "
        f"staff is R18's four-voice allocation, read from KB4; until then a body seats its parts by its order")
    return NOTATION_STAFF_UPPER if body.order[0] == part.name else NOTATION_STAFF_LOWER
