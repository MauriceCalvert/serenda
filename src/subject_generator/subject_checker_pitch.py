"""Register SEATING and contour-faithful realisation for the stretto certifier.

The certifier judges two realised lines, so it must realise the line the composer
WROTE. It used to re-derive one: `_assign_octaves` chose every note's octave to keep
the line inside the reference register's 14-semitone window, targeting the previous
note, so a diatonic step DOWN out of the window came back as a leap UP of an octave
less a step (#0519). The vertical survived that -- an interval class is invariant
under an octave displacement of either voice -- but the LINE did not: 6.0% of the
committed library's true step-downs read as something else in the leader's register,
3.6% in the follower's, and the two registers disagreed with each other on 1.9% of
all note pairs. Any rule reading CONTOUR (a resolution, an approach, a parallel
direction) was therefore silently wrong.

A line's absolute pitch is `(degree, pitch_level)` against an opening octave
(`theory.harmony_scale`): the HEAD is seated in the reference register and every later
note follows the composed contour, wherever it goes. That is the system's own realiser,
the one the subject demo already SOUNDS, so the certifier and the audible line are now
the same line. The register is a seat, not a clamp.
"""
import logging

from theory.harmony_scale import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    degrees_to_midi_with_octave,
    diatonic_pos_to_midi,
    parse_key,
)

_logger: logging.Logger = logging.getLogger(__name__)

_OCTAVE_SEARCH_RANGE: range = range(0, 11)


def seat_octave(
    degree: int,
    key: str,
    register: tuple[int, int],
) -> int:
    """The opening octave placing *degree* INSIDE *register*, nearest its centre.

    The head seat only -- the contour places every other note. Ascending search with a
    strict-less tie-break keeps the lowest octave on a tie, and no octave in register is
    an error (the caller asked for a seat that does not exist), never a nearest guess."""
    assert 1 <= degree <= 7, f"scale degree must be in 1-7, got {degree}"
    reg_low, reg_high = register
    assert reg_low <= reg_high, f"register must be (low, high), got {register}"
    centre: float = (reg_low + reg_high) / 2.0
    root_pc, mode = parse_key(key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    best_octave: int = -1
    best_dist: float = float("inf")
    for opening_octave in _OCTAVE_SEARCH_RANGE:
        midi: int = diatonic_pos_to_midi(
            pos=opening_octave * 7 + (degree - 1), root_pc=root_pc, scale=scale)
        if not reg_low <= midi <= reg_high:
            continue
        dist: float = abs(midi - centre)
        if dist < best_dist:
            best_dist = dist
            best_octave = opening_octave
    assert best_octave >= 0, (
        f"No octave places degree {degree} of {key} within register {register}"
    )
    return best_octave


def _seated_head_position(
    degrees: list[int],
    pitch_levels: list[int],
    key: str,
    register: tuple[int, int],
) -> int:
    """The head's absolute diatonic position once seated -- the anchor both readings share."""
    assert len(degrees) > 0, "an empty line has no head to seat"
    assert len(degrees) == len(pitch_levels), (
        f"degrees ({len(degrees)}) != pitch_levels ({len(pitch_levels)})"
    )
    assert pitch_levels[0] == 0, (
        f"pitch_levels must be relative to the line's own head (pl[0] == 0), got "
        f"{pitch_levels[0]}; normalise before seating"
    )
    seat: int = seat_octave(degree=degrees[0], key=key, register=register)
    return seat * 7 + (degrees[0] - 1)


def line_midi(
    degrees: list[int],
    pitch_levels: list[int],
    key: str,
    register: tuple[int, int],
    alterations: list[int] | None = None,
) -> list[int]:
    """Every note's MIDI: the head seated in *register*, the rest on the composed contour.

    *alterations* is the per-note chromatic delta (the solver's raised leading tone), added
    by the realiser so the certifier judges what SOUNDS."""
    head: int = _seated_head_position(
        degrees=degrees, pitch_levels=pitch_levels, key=key, register=register)
    return degrees_to_midi_with_octave(
        degrees=degrees,
        pitch_levels=pitch_levels,
        home_key=key,
        opening_degree=degrees[0],
        opening_octave=head // 7,
        alterations=alterations,
    )


def diatonic_positions(
    degrees: list[int],
    pitch_levels: list[int],
    key: str,
    register: tuple[int, int],
) -> list[int]:
    """The line's absolute DIATONIC positions on the same seat `line_midi` realises.

    The unit in which a third is a third wherever it falls: the semitone distance of a
    diatonic interval alternates with the scale's tone/semitone pattern, so a chain of
    tenths is three different semitone classes and one diatonic interval (#0509)."""
    head: int = _seated_head_position(
        degrees=degrees, pitch_levels=pitch_levels, key=key, register=register)
    return [head + pl for pl in pitch_levels]
