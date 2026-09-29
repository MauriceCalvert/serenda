"""Register-collision scoring for the entry realisation gate.

A vertical between the two voices is a COLLISION -- not counterpoint -- when the
upper-role voice sits within a third of the lower voice, or is crossed under it by
less than an octave: a unison/second smear or a muddy half-inversion. A clean
third-or-wider gap AND a clean octave+ crossing (the idiomatic octave stretto) are
both excluded. `_search_anchor_grid` uses the count as the final tiebreaker after
errors and warnings, so the gate prefers clean register separation without ever
penalising invertible counterpoint (register-collision report 2026-07-18).

Which of the two is the UPPER-role voice is the formation's (`_upper_lower`: the part
`Formation.partner_side` seats above the other -- a body's declared order within a body, the part
order across bodies; nvoice_parts.md S10.6 item 121), never the lower voice index.
"""

from checker.piece_checker_applicator import _verticals_for_pair
from common.constants_formation import SIDE_ABOVE
from common.domain import Note
from common.domain_formation import Formation

# A minor third: at a narrower vertical the two lines smear into one voice.
MUDDY_MIN_SEPARATION: int = 3
# An octave: a wider crossing is a clean invertible event, not a collision.
MUDDY_INVERSION_LIMIT: int = 12


def _upper_lower(formation: Formation, lead: int, cs: int) -> tuple[int, int]:
    """The entry's (upper-role, lower-role) voices: the one the formation seats above the other
    (`Formation.partner_side`), whichever of the two leads."""
    upper: int = lead if formation.partner_side(runner=cs, partner=lead) == SIDE_ABOVE else cs
    lower: int = cs if upper == lead else lead
    return upper, lower


def muddy_crossing_count(
    *, notes: list[Note], lead_voice: int, cs_voice: int, formation: Formation,
) -> int:
    """Common offsets where the two voices collide in register -- the tiebreaker
    for 'bass rises into soprano' / 'soprano wanders into bass'. Upper-role voice is
    the one the formation seats above (`_upper_lower`); a vertical is muddy iff its
    interval is inside the open band (-octave, minor-third): a smear or a sub-octave
    inversion, never a clean third or a clean octave crossing."""
    upper, lower = _upper_lower(formation, lead_voice, cs_voice)
    verticals = _verticals_for_pair(
        va=upper, vb=lower,
        a_notes=[n for n in notes if n.voice == upper],
        b_notes=[n for n in notes if n.voice == lower],
    )
    return sum(
        1 for vp in verticals
        if -MUDDY_INVERSION_LIMIT < (vp.na.pitch - vp.nb.pitch) < MUDDY_MIN_SEPARATION
    )


# Bach's own two-part inventions (BWV 772-786) crossed at 6 of 5795 shared attacks -- 0.1%, with
# 9 of the 15 never crossing at all -- and NEVER deeper than 4 semitones (median 3, max 4). So a
# crossing deeper than this is not a device, an idiom, or a brief tail-dip: it is the two parts
# swapping roles. Measured 2026-09-05 from canonical.db for finding #0358.
DEEP_INVERSION_SEMITONES: int = 4


def deep_inversion_count(
    *, notes: list[Note], lead_voice: int, cs_voice: int, formation: Formation,
) -> int:
    """Common offsets where the upper-role voice sounds MORE than a major third below the
    lower-role one -- the two parts swapping places, not crossing.

    The entry grid searches `lead_drop in (0, 12, 5, 17)`, so it can seat the lead a whole octave
    down; and for a self-imitation DEVICE (stretto, mirror stretto) `crossing_vertical_count` and
    `muddy_crossing_count` are both deliberately exempt, because the device's vertical is the canon's
    own relationship and optimising it would second-guess the certified offset. That exemption is
    right about the OFFSET and wrong about the OCTAVE: `lead_drop` is a free register choice, not the
    device, and with the crossing terms zeroed nothing priced it -- `voice_crossing` is also dropped
    from the entry tally (development entries are crossing-exempt at the final gate, #0318) and a
    keyboard's two hands share one UNION compass (S001), so an octave-dropped soprano is neither a
    fault nor out of range. #0358: invention C/1000 put the bass up to 15 semitones ABOVE the soprano
    for half of bars 27 and 33, at 0 errors.

    This term prices exactly that and nothing else. It is NOT exempt for a device -- a canon may
    cross, it may not turn upside down -- and Bach's own inventions score 0 on it by construction, so
    it cannot penalise idiomatic writing."""
    upper, lower = _upper_lower(formation, lead_voice, cs_voice)
    verticals = _verticals_for_pair(
        va=upper, vb=lower,
        a_notes=[n for n in notes if n.voice == upper],
        b_notes=[n for n in notes if n.voice == lower],
    )
    return sum(1 for vp in verticals
               if vp.nb.pitch - vp.na.pitch > DEEP_INVERSION_SEMITONES)


def crossing_vertical_count(
    *, notes: list[Note], lead_voice: int, cs_voice: int, formation: Formation,
) -> int:
    """Common offsets where the upper-role voice (`_upper_lower`) sounds strictly BELOW the
    lower-role voice -- a true voice crossing of ANY width, including a clean octave. The
    entry-selection crossing-SEVERITY tiebreaker (0318): since VOICE_CROSSING_MIN_BAR_FRACTION
    became 0 an unplanned crossing is a binary check_piece ERROR (one fault per run), which
    can no longer tell a brief tail-dip from a sustained inversion -- so the register grid
    collapsed to a tie and the first (worse) candidate won. This per-vertical count restores
    the gradient: prefer the register that crosses LEAST. Unlike `muddy_crossing_count` it does
    NOT excuse a clean octave crossing -- for a NON-exempt entry (its caller's guard) an octave
    crossing is still an unplanned crossing the ruling forbids."""
    upper, lower = _upper_lower(formation, lead_voice, cs_voice)
    verticals = _verticals_for_pair(
        va=upper, vb=lower,
        a_notes=[n for n in notes if n.voice == upper],
        b_notes=[n for n in notes if n.voice == lower],
    )
    return sum(1 for vp in verticals if vp.na.pitch < vp.nb.pitch)
