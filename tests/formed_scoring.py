"""Test scorings that carry their FORMATION (docs/Tier3_Design/nvoice_parts.md S10.6 item 66; the parts core's K6).

NOT collected (no `_test` suffix). The K6 readers -- the root pin and the close floor (the foundation), the close
order the final's draw and render read, the template close (the first part and the foundation) -- read the
scoring's formation and REFUSE a scoring with none. A hand-built test scoring (`dto_builders.a_scoring`, a tests-
local builder) carries none, so a test that reaches those readers gives it the matching SHIPPED formation here:
its instruments, and so every range the test pins, are untouched. The test-builder rebuild is K9's (S9.3).

`with_foundation` builds the one fixture the loader cannot: a formation whose foundation is NOT its last part
(`common.formation_rules` refuses it by name), so a test can prove a reader names the FOUNDATION, not the last part.
`with_bodies_reversed` builds another (K9a): every body's order read bottom to top, so a test can prove a reader
takes a body's top part from `BodySpec.order`, not from the part index.
"""
from dataclasses import replace

from common.constants_formation import PART_FUNCTION_FOUNDATION, PART_FUNCTION_LINE
from common.domain import Scoring
from common.domain_formation import Formation
from common.formation_load import load_formation


def formed(scoring: Scoring, *, formation: str) -> Scoring:
    """*scoring* carrying the shipped formation `data/formations/<formation>.yaml`, its instruments untouched."""
    loaded: Formation = load_formation(formation)
    assert set(scoring.assignments) <= set(range(len(loaded.parts))), (
        f"formation {formation!r} has parts 0..{len(loaded.parts) - 1}, but the scoring seats "
        f"{sorted(scoring.assignments)}: give it a formation with a part for every seat")
    return replace(scoring, formation=loaded)


def with_foundation(formation: Formation, *, part: int) -> Formation:
    """*formation* with its foundation function moved onto *part* (the old foundation becomes a line): a UNIT
    fixture that bypasses the loader, which refuses a foundation that is not the last part."""
    assert 0 <= part < len(formation.parts), f"formation {formation.name!r} has no part {part}"
    parts = tuple(replace(p, function=PART_FUNCTION_FOUNDATION if i == part else PART_FUNCTION_LINE)
                  for i, p in enumerate(formation.parts))
    return replace(formation, parts=parts)


def with_staff_of_undeclared(formation: Formation) -> Formation:
    """*formation* with every body's `staff_of` emptied (the body declares no staff for any part): a UNIT fixture for
    the by-order and by-median rules a declaring formation (keyboard_4_rh, keyboard_4_hands) no longer reaches."""
    return replace(formation, bodies=tuple(replace(b, staff_of=()) for b in formation.bodies))


def with_bodies_reversed(formation: Formation) -> Formation:
    """*formation* with every body's order read bottom to top: a UNIT fixture that bypasses the loader, which
    refuses a foundation that is not the last of its body's order."""
    return replace(formation, bodies=tuple(replace(b, order=tuple(reversed(b.order))) for b in formation.bodies))
