"""Chord-context consonance: the 6/3 fourth relaxation (R2.6(a), #0100, design S8).

A perfect fourth (interval class 5) is dissonant between a BARE pair, so
`PIECE_CONSONANT_SEMITONE_CLASSES` excludes it. But in a three-voice (or richer) texture a
fourth is CONSONANT when it is the upper two notes of a first-inversion (6/3) triad -- some
other sounding voice a third BELOW the fourth's lower member. This is the single checker
authority for that judgement, read by the strong-beat dissonance detector
(`piece_checker_dissonance`) and the masked-resolution detector (`piece_checker_proximity`),
so both agree; the CP-SAT solver (`counterpoint.law_dissonance`) mirrors the same rule on the
grid, keeping feasible == legal.

Two-voice byte-identity: with no other sounding voice a fourth has no third below it, so this
returns exactly the bare-consonance verdict -- the two-voice checker is unchanged.
"""

from common.constants import (
    PIECE_CONSONANT_SEMITONE_CLASSES,
    PIECE_FOURTH_SEMITONE_CLASS,
    PIECE_THIRD_SEMITONE_CLASSES,
)


def chord_context_consonant(
    *, iv_class: int, lower_pitch: int, other_pitches: list[int],
) -> bool:
    """True iff the interval class *iv_class* between two voices is consonant given the rest
    of the chord. Bare consonances (`PIECE_CONSONANT_SEMITONE_CLASSES`) always pass. A perfect
    fourth passes ONLY when some *other* voice sounds a third (minor or major) BELOW the
    fourth's *lower_pitch* -- the 6/3 triad (R2.6(a)). *lower_pitch* is the lower of the two
    voices forming the interval; *other_pitches* are the simultaneous concert-MIDI pitches of
    every other sounding voice. A 6/4 chord (the other voice a FIFTH below, not a third) and a
    bare two-voice fourth (no other voice) both stay dissonant."""
    if iv_class in PIECE_CONSONANT_SEMITONE_CLASSES:
        return True
    if iv_class != PIECE_FOURTH_SEMITONE_CLASS:
        return False
    return any(
        0 < (lower_pitch - p) and (lower_pitch - p) % 12 in PIECE_THIRD_SEMITONE_CLASSES  # lawcheck: L028 octave-reduced semitone pitch difference
        for p in other_pitches
    )
