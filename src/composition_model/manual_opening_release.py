"""Validate the boundary between organ opening and body."""

from fractions import Fraction

from common.domain_chordal import ChordalPlan
from composition_model.manual_suspension import BEAT


def validate_opening_release(*, opening: ChordalPlan, boundary: Fraction, carry_part: int | None = None) -> None:
    """Only a declared prepared note may sound across the opening boundary."""
    carried = {part for part, line in opening.lines.items() for onset, duration, _ in line
               if onset + duration > boundary}
    if carry_part is not None:
        assert carried == {carry_part}, (
            f"only the prepared voice may carry into the body at {boundary}")
        onset, duration, _ = opening.lines[carry_part][-1]
        assert onset == boundary - BEAT and onset + duration == boundary + BEAT, (
            f"the prepared voice must tie across the boundary at {boundary}")
        return
    assert not carried, (
        f"the organ opening must release every voice by the body entrance at {boundary}")
