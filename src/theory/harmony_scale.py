"""Key parsing and diatonic-position to MIDI realisation."""

KEY_PC: dict[str, int] = {
    "C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3,
    "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7,
    "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11,
}

MAJOR_SCALE_ST: tuple[int, ...] = (0, 2, 4, 5, 7, 9, 11)
MINOR_SCALE_ST: tuple[int, ...] = (0, 2, 3, 5, 7, 8, 10)


def parse_key(key: str) -> tuple[int, str]:
    """Return (root_pitch_class, mode) from a serenda key string."""
    if key.endswith("m") and len(key) > 1:
        root, mode = key[:-1], "minor"
    else:
        root, mode = key, "major"
    assert root in KEY_PC, f"Unknown key root: {root!r}"
    return KEY_PC[root], mode


def diatonic_pos_to_midi(
    pos: int,
    root_pc: int,
    scale: tuple[int, ...],
) -> int:
    """MIDI pitch for a diatonic position (0-based). Handles pc wraparound."""
    octave: int = pos // 7
    deg_idx: int = pos % 7
    pc: int = (root_pc + scale[deg_idx]) % 12
    if pc < root_pc:
        return (octave + 2) * 12 + pc
    return (octave + 1) * 12 + pc


def degrees_to_midi_with_octave(
    degrees: list[int],
    pitch_levels: list[int],
    home_key: str,
    opening_degree: int,
    opening_octave: int,
) -> list[int]:
    """Convert degrees + explicit pitch levels to MIDI. L025-compliant: no proximity.

    Hoisted from subject_writer (component_refactor_plan.md Phase 1) so the pure
    degree->MIDI helper lives with the scale/key arithmetic it uses and theory
    no longer reaches into the writer/imitative path. Byte-identical: each note
    is `diatonic_pos_to_midi(pos=opening + pl, ...)`, the same octave-corrected
    arithmetic the old local `_pc_and_octave_to_midi` performed."""
    assert len(degrees) == len(pitch_levels), (
        f"degrees ({len(degrees)}) and pitch_levels ({len(pitch_levels)}) length mismatch"
    )
    root_pc, mode = parse_key(home_key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    base_pos: int = opening_octave * 7 + (opening_degree - 1)
    result: list[int] = []
    for deg, pl in zip(degrees, pitch_levels):
        abs_pos: int = base_pos + pl
        assert (abs_pos % 7) + 1 == deg, (
            f"Pitch level inconsistency: degree={deg}, pitch_level={pl}, "
            f"opening=({opening_degree}, oct {opening_octave}), "
            f"expected degree={(abs_pos % 7) + 1}"
        )
        midi: int = diatonic_pos_to_midi(pos=abs_pos, root_pc=root_pc, scale=scale)
        assert 0 <= midi <= 127, (
            f"MIDI {midi} out of range: degree={deg}, octave={abs_pos // 7}, "
            f"key={home_key}"
        )
        result.append(midi)
    return result
