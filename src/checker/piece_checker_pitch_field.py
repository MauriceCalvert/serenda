"""The piece-level pitch-field gate (planner_authority.md S10.6).

A movement of >= ``_MIN_BARS`` bars that sounds fewer than ``_MIN_DISTINCT_PCS`` distinct pitch
classes across its WHOLE span is harmonically inert -- the monotony Bob hears as "one figure,
ninety-six times" read on the harmonic axis. The threshold is measured, not invented: >= 10
distinct pitch classes for a movement of >= 32 bars rejects 3.0% of real Bach movements in band
(the accepted cost). The LENGTH conditioning is not optional -- a short piece legitimately visits
few pitch classes.

The per-window shape (`>= 9 distinct pcs in EVERY 8-bar window`) is REFUSED, not built
(planner_authority.md S10.6): it rejects 60.9% of real Bach, and the minimum-over-windows shape
cannot be rescued at any threshold. This gate reads the WHOLE movement once.

Tier: a WARNING, like ``bar_shape_repeat`` -- it flags monotony for the audition/Bob step and
steers the generators; it is not an unconditional error, because the checker's error tier is
reserved for what Bach essentially never does and this rejects 3% of real Bach. Promote it to a
gate only on an operator ruling.
"""
from fractions import Fraction

from checker.piece_checker_faults import PieceFault
from common.domain import Note
from theory.metre import bar_length

# Measured in planner_authority.md S10.6. Module-private: only this gate reads them.
_MIN_BARS: int = 32
_MIN_DISTINCT_PCS: int = 10


def check_pitch_field(*, notes: list[Note], metre: tuple[int, int]) -> list[PieceFault]:
    """One piece-level fault if a >= ``_MIN_BARS``-bar movement sounds < ``_MIN_DISTINCT_PCS``
    distinct pitch classes. Empty for a shorter movement (length conditioning) or a richer one."""
    assert notes, "check_pitch_field: empty note list"
    span_end: int = max(n.onset.ticks + n.duration.ticks for n in notes)
    bars: int = -(-span_end // bar_length(metre=metre).ticks)  # ceil of the division, on raw ticks
    if bars < _MIN_BARS:
        return []
    pcs: frozenset[int] = frozenset(n.pitch % 12 for n in notes)
    if len(pcs) >= _MIN_DISTINCT_PCS:
        return []
    return [PieceFault(
        kind="monotone_pitch_field",
        onset=Fraction(0),
        voices=(),
        detail=(
            f"the movement is {bars} bars but sounds only {len(pcs)} distinct pitch classes "
            f"({', '.join(str(p) for p in sorted(pcs))}); a movement of >= {_MIN_BARS} bars "
            f"needs >= {_MIN_DISTINCT_PCS} to escape harmonic monotony (planner_authority S10.6)"
        ),
    )]
