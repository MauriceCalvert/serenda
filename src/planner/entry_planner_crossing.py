"""Register-collision scoring for the entry realisation gate.

A vertical between the two voices is a COLLISION -- not counterpoint -- when the
upper-role voice sits within a third of the lower voice, or is crossed under it by
less than an octave: a unison/second smear or a muddy half-inversion. A clean
third-or-wider gap AND a clean octave+ crossing (the idiomatic octave stretto) are
both excluded. `_search_anchor_grid` uses the count as the final tiebreaker after
errors and warnings, so the gate prefers clean register separation without ever
penalising invertible counterpoint (register-collision report 2026-07-18).
"""

from checker.piece_checker_applicator import _verticals_for_pair
from common.domain import Note

# A minor third: at a narrower vertical the two lines smear into one voice.
MUDDY_MIN_SEPARATION: int = 3
# An octave: a wider crossing is a clean invertible event, not a collision.
MUDDY_INVERSION_LIMIT: int = 12


def muddy_crossing_count(
    *, notes: list[Note], lead_voice: int, cs_voice: int,
) -> int:
    """Common offsets where the two voices collide in register -- the tiebreaker
    for 'bass rises into soprano' / 'soprano wanders into bass'. Upper-role voice is
    the lower index; a vertical is muddy iff its interval is inside the open band
    (-octave, minor-third): a smear or a sub-octave inversion, never a clean third
    or a clean octave crossing."""
    upper: int = min(lead_voice, cs_voice)
    lower: int = max(lead_voice, cs_voice)
    verticals = _verticals_for_pair(
        va=upper, vb=lower,
        a_notes=[n for n in notes if n.voice == upper],
        b_notes=[n for n in notes if n.voice == lower],
    )
    return sum(
        1 for vp in verticals
        if -MUDDY_INVERSION_LIMIT < (vp.na.pitch - vp.nb.pitch) < MUDDY_MIN_SEPARATION
    )
