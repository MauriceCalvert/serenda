"""The every-part guarantee, `every_part_turn` (T1b.2: output/nvoice_parts/t1/design.md S15; docs/Tier3_Design/
nvoice_parts.md S4.2): every eligible part holds at least one single-owner turn of `MIN_TURN_BARS` or more.

A plan invariant with must-reject fixtures. Under `turns.every_part: hard` a starved part is REFUSED by name (L030) --
S4.2's third rung; the first two (re-place an event's octave, accept a shorter rival) change the law's inputs and land
with the seat machinery and the marks they need (T1c/T1d). The third clause of S4.2's guarantee, "entered by a marked
hand-off", lands with the marks (T1d). Under `report` the tool reads the same predicate and nothing is refused.
"""
from collections.abc import Sequence

from planner.rotation_law import MIN_TURN_BARS, Turn


def starved_parts(*, turns: Sequence[Turn], eligible: Sequence[int], body_end: int) -> tuple[int, ...]:
    """The eligible parts with no single-owner turn of `MIN_TURN_BARS` or more; the last turn runs to *body_end*
    (one past the last body bar)."""
    assert turns, "a lead plan has at least one turn"
    ends = [start for start, _owner in turns[1:]] + [body_end]
    held = {owner for (start, owner), end in zip(turns, ends) if end - start >= MIN_TURN_BARS}
    return tuple(p for p in eligible if p not in held)


def assert_every_part_turn(*, turns: Sequence[Turn], eligible: Sequence[int], body_end: int) -> None:
    """Refuse (L030) a plan whose rotation left an eligible part without a turn of its own, naming it."""
    starved = starved_parts(turns=turns, eligible=eligible, body_end=body_end)
    assert not starved, (
        f"parts {list(starved)} hold no single-owner turn of {MIN_TURN_BARS} bars or more (every_part_turn, "
        f"nvoice_parts.md S4.2): the rotating events {[start for start, _o in turns]} never reached them -- the "
        f"Form's events, the tenure bound or the parts' eligibility must change, never the guarantee")
