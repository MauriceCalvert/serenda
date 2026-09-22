"""Register-collision scoring for the entry realisation gate.

A vertical between the two voices is a COLLISION -- not counterpoint -- when the
upper-role voice sits within a third of the lower voice, or is crossed under it by
less than an octave: a unison/second smear or a muddy half-inversion. A clean
third-or-wider gap AND a clean octave+ crossing (the idiomatic octave stretto) are
both excluded. `_search_anchor_grid` uses the count as the final tiebreaker after
errors and warnings, so the gate prefers clean register separation without ever
penalising invertible counterpoint (register-collision report 2026-07-18).

The same band at a WIDER separation is the entry's FUSION count (#0414): two lines a third
apart are clean counterpoint vertical by vertical and one band to the ear -- Bob, blind,
invention G/1000, "the two hands tangle into a single band". The grid keeps its historic
smear band; `entry_pair_yield` counts fusion, and an entry that sounds any is decided again as
one register decision for the pair.
"""

from checker.piece_checker_applicator import _verticals_for_pair
from common.domain import Note

# A minor third: at a narrower vertical the two lines smear into one voice.
MUDDY_MIN_SEPARATION: int = 3
# An octave: a wider crossing is a clean invertible event, not a collision.
MUDDY_INVERSION_LIMIT: int = 12
# A perfect fourth: a vertical inside it -- a third or less -- is FUSION at an entry (#0414). Bach
# sounds one at 1 of his 33 lower-voice-led invention entries (exact entries, one bar each,
# canonical.db); master sounded one at 10 of 18.
FUSION_MIN_SEPARATION: int = 5


def muddy_crossing_count(
    *, notes: list[Note], lead_voice: int, cs_voice: int,
    min_separation: int = MUDDY_MIN_SEPARATION,
) -> int:
    """Common offsets where the two voices collide in register -- the tiebreaker
    for 'bass rises into soprano' / 'soprano wanders into bass'. Upper-role voice is
    the lower index; a vertical is muddy iff its interval is inside the open band
    (-octave, minor-third): a smear or a sub-octave inversion, never a clean third
    or a clean octave crossing. *min_separation* moves the band's top: FUSION_MIN_SEPARATION
    counts a third as well (#0414)."""
    upper: int = min(lead_voice, cs_voice)
    lower: int = max(lead_voice, cs_voice)
    verticals = _verticals_for_pair(
        va=upper, vb=lower,
        a_notes=[n for n in notes if n.voice == upper],
        b_notes=[n for n in notes if n.voice == lower],
    )
    return sum(
        1 for vp in verticals
        if -MUDDY_INVERSION_LIMIT < (vp.na.pitch - vp.nb.pitch) < min_separation
    )


# Bach's own two-part inventions (BWV 772-786) crossed at 6 of 5795 shared attacks -- 0.1%, with
# 9 of the 15 never crossing at all -- and NEVER deeper than 4 semitones (median 3, max 4). So a
# crossing deeper than this is not a device, an idiom, or a brief tail-dip: it is the two parts
# swapping roles. Measured 2026-09-05 from canonical.db for finding #0358.
DEEP_INVERSION_SEMITONES: int = 4


def deep_inversion_count(
    *, notes: list[Note], lead_voice: int, cs_voice: int,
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
    upper: int = min(lead_voice, cs_voice)
    lower: int = max(lead_voice, cs_voice)
    verticals = _verticals_for_pair(
        va=upper, vb=lower,
        a_notes=[n for n in notes if n.voice == upper],
        b_notes=[n for n in notes if n.voice == lower],
    )
    return sum(1 for vp in verticals
               if vp.nb.pitch - vp.na.pitch > DEEP_INVERSION_SEMITONES)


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
