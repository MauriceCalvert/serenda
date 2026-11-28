# Degree convention: 1-based (tonic=1, leading tone=7)

"""Purely-melodic minor leading-tone spelling for one diatonic line (stage E).

The spelling RULE the counterpoint solver's `law_leading_tone` encodes as CP-SAT
constraints, here as a pure function on a single realised line: the reference the
conformance suite measures the solver against, and the spelling the subject demo sounds.

A minor degree 7 is the raised leading tone UNLESS it is left by a descending step (a
falling leading tone is no leading tone); a degree 6 stepping UP into a raised 7 is
itself raised (melodic minor, so the ascent is a whole tone, not an augmented second).
Major lines carry no alteration. The raise is decided by melodic DIRECTION, diatonic and
slot-independent -- so the same gesture is spelled the same wherever it falls, and the
report's mixed bar-1-natural / bar-2-raised spelling is gone by construction
(sg_implementation_instructions stage E). Cross-voice false relations are a JOINT
constraint the solver's law forbids; a single line cannot see them, so they are not here.
"""

from theory.harmony_scale import parse_key

# The two minor degrees whose spelling the melodic context decides (definitions.md sec 9).
LEADING_TONE_DEGREE: int = 7
SUBMEDIANT_DEGREE: int = 6
# The raise applied on top of the natural degree, in semitones (the +1 the realiser adds).
RAISED: int = 1
# A descending / ascending diatonic step is a second: one staff position down / up.
_STEP_DOWN: int = -1
_STEP_UP: int = 1


def leading_tone_alterations(
    degrees: list[int], pitch_levels: list[int], key: str, *, natural_minor: bool = False,
) -> list[int]:
    """The per-note chromatic alteration (RAISED or 0) of one minor line, by melodic rule.

    *pitch_levels* is the line's cumulative diatonic staff offset (pl[0] = 0), so the step
    to the next note is `pl[i+1] - pl[i]` (a diatonic second is +-1). *degrees* is 1-based.
    A major *key* returns all zeros, and so does a minor one read as *natural_minor* (the subject generator's
    scale: no melodic raise anywhere, so the line sounds the white keys of A minor). Pass 1 raises every leading tone not left by a
    descending step; pass 2, reading pass 1, raises a submediant stepping up into a raised
    leading tone (the melodic-minor ascent)."""
    assert len(degrees) == len(pitch_levels), (
        f"degrees ({len(degrees)}) and pitch_levels ({len(pitch_levels)}) length mismatch"
    )
    alt: list[int] = [0] * len(degrees)
    if parse_key(key)[1] != "minor" or natural_minor:
        return alt
    for i, deg in enumerate(degrees):
        if deg == LEADING_TONE_DEGREE and not _steps(pitch_levels, i, _STEP_DOWN):
            alt[i] = RAISED
    for i, deg in enumerate(degrees):
        if deg == SUBMEDIANT_DEGREE and _steps(pitch_levels, i, _STEP_UP) and alt[i + 1] == RAISED:
            alt[i] = RAISED
    return alt


def _steps(pitch_levels: list[int], i: int, direction: int) -> bool:
    """True when note *i* is left by a diatonic second in *direction* (+1 up, -1 down):
    a successor exists and the staff-position delta into it is exactly *direction*."""
    return i + 1 < len(pitch_levels) and pitch_levels[i + 1] - pitch_levels[i] == direction
