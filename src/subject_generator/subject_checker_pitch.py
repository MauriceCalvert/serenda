"""Key parsing and deterministic (degree, octave, key) -> MIDI placement.

Extracted from subject_checker (M008 size split). The oversized _assign_octaves
is decomposed here: its two structurally-identical octave searches (first note
targets the register centre, later notes target the previous MIDI) collapse into
one pure helper _best_octave_for_target, called with the two targets. No logic
change: same search range, same strict-less tie-break, same assert.
"""
import logging

from theory.sg_constants import MAJOR_SEMITONES, MINOR_SEMITONES

_logger: logging.Logger = logging.getLogger(__name__)

# Root pitch classes for key parsing.
_ROOT_PITCH_CLASS: dict[str, int] = {
    "C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11,
}

_OCTAVE_SEARCH_RANGE: range = range(0, 11)


def _parse_key(key: str) -> tuple[int, str]:
    """Parse a key string into (root_pitch_class, mode).

    Returns (root_pc 0-11, 'major' or 'minor').
    Convention: uppercase root = major ("C", "F#"), lowercase root + "m" = minor ("Am", "F#m").
    """
    if key.endswith("m"):
        mode = "minor"
        root_str = key[:-1]
    else:
        mode = "major"
        root_str = key

    # Extract base letter (uppercase)
    base_letter: str = root_str[0].upper()
    assert base_letter in _ROOT_PITCH_CLASS, (
        f"Unknown root letter {base_letter!r} in key {key!r}; "
        f"expected one of {sorted(_ROOT_PITCH_CLASS)}"
    )
    pc: int = _ROOT_PITCH_CLASS[base_letter]

    # Apply accidentals
    accidentals: str = root_str[1:]
    for ch in accidentals:
        if ch == "#":
            pc = (pc + 1) % 12
        elif ch == "b":
            pc = (pc - 1) % 12
        else:
            assert False, (
                f"Unknown accidental {ch!r} in key {key!r}; expected '#' or 'b'"
            )
    return pc, mode


def _degree_and_octave_to_midi(
    degree: int,
    octave: int,
    key: str,
) -> int:
    """Deterministic MIDI from (degree, octave, key). raise_degree_7 always False."""
    root_pc, mode = _parse_key(key=key)
    semitone_table: dict[int, int] = (
        MAJOR_SEMITONES if mode == "major" else MINOR_SEMITONES
    )
    return root_pc + semitone_table[degree] + 12 * octave


def _best_octave_for_target(
    semitone_offset: int,
    register: tuple[int, int],
    target: float,
    degree: int,
) -> int:
    """Octave in range placing semitone_offset within register nearest *target*.

    Strict-less tie-break keeps the lowest octave on ties. Asserts when no octave
    lands in register (degree quoted for the message)."""
    reg_low, reg_high = register
    best_octave: int = -1
    best_dist: float = float("inf")
    for oct_candidate in _OCTAVE_SEARCH_RANGE:
        midi_candidate: int = semitone_offset + 12 * oct_candidate
        if reg_low <= midi_candidate <= reg_high:
            dist: float = abs(midi_candidate - target)
            if dist < best_dist:
                best_dist = dist
                best_octave = oct_candidate
    assert best_octave >= 0, (
        f"No octave places degree {degree} (semitone offset {semitone_offset}) "
        f"within register ({reg_low}, {reg_high})"
    )
    return best_octave


def _assign_octaves(
    degrees: list[int],
    key: str,
    register: tuple[int, int],
) -> list[int]:
    """Assign octaves so notes fall within register; first note nearest centre.

    raise_degree_7 is always False (natural minor convention).
    """
    assert len(degrees) > 0, "degrees list must not be empty"
    reg_low, reg_high = register
    centre: float = (reg_low + reg_high) / 2.0
    root_pc, mode = _parse_key(key=key)
    semitone_table: dict[int, int] = (
        MAJOR_SEMITONES if mode == "major" else MINOR_SEMITONES
    )

    octaves: list[int] = []
    prev_midi: int = 0

    for i, deg in enumerate(degrees):
        semitone_offset: int = root_pc + semitone_table[deg]
        # First note targets the register centre; later notes target prev_midi.
        target: float = centre if i == 0 else float(prev_midi)
        best_octave: int = _best_octave_for_target(
            semitone_offset=semitone_offset,
            register=register,
            target=target,
            degree=deg,
        )
        octaves.append(best_octave)
        prev_midi = semitone_offset + 12 * best_octave
    return octaves
