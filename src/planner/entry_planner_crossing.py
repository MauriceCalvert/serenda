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


def crossing_vertical_count(
    *, notes: list[Note], lead_voice: int, cs_voice: int,
) -> int:
    """Common offsets where the upper-role voice (lower index) sounds strictly BELOW the
    lower-role voice -- a true voice crossing of ANY width, including a clean octave. The
    entry-selection crossing-SEVERITY tiebreaker (0318): since VOICE_CROSSING_MIN_BAR_FRACTION
    became 0 an unplanned crossing is a binary check_piece ERROR (one fault per run), which
    can no longer tell a brief tail-dip from a sustained inversion -- so the register grid
    collapsed to a tie and the first (worse) candidate won. This per-vertical count restores
    the gradient: prefer the register that crosses LEAST. Unlike `muddy_crossing_count` it does
    NOT excuse a clean octave crossing -- for a NON-exempt entry (its caller's guard) an octave
    crossing is still an unplanned crossing the ruling forbids."""
    upper: int = min(lead_voice, cs_voice)
    lower: int = max(lead_voice, cs_voice)
    verticals = _verticals_for_pair(
        va=upper, vb=lower,
        a_notes=[n for n in notes if n.voice == upper],
        b_notes=[n for n in notes if n.voice == lower],
    )
    return sum(1 for vp in verticals if vp.na.pitch < vp.nb.pitch)
