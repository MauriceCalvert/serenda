"""Key parsing and diatonic-position to MIDI realisation, and its exact inverse (`diatonic_pos_of_midi`)."""
from common.constants import DIATONIC_DEGREE_COUNT, KEY_PC
from common.domain_model_parts import PITCH_CLASSES

MAJOR_SCALE_ST: tuple[int, ...] = (0, 2, 4, 5, 7, 9, 11)
MINOR_SCALE_ST: tuple[int, ...] = (0, 2, 3, 5, 7, 8, 10)
# HARMONIC minor (raised 7th, 11), DISTINCT from the natural MINOR_SCALE_ST above:
# a minor dominant must carry its leading tone. The scale/degree arithmetic below
# (scale_pcs/degree_pc, read by planner.journey_goal_resolve) uses THIS tuple -- reusing
# MINOR_SCALE_ST would silently drop every minor leading tone (finding 0162 trap).
MINOR_HARMONIC_ST: tuple[int, ...] = (0, 2, 3, 5, 7, 8, 11)
# MELODIC minor ASCENDING (raised 6th AND 7th, 9 and 11). Minor genuinely uses all three
# forms -- the locally-complete palette (theory.locally_complete) unions over them, and the
# raised 6 is what makes the Dorian ii, the melodic IV and the melodic vi degree tractable.
MINOR_MELODIC_ST: tuple[int, ...] = (0, 2, 3, 5, 7, 9, 11)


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


def diatonic_pos_of_midi(*, midi: int, root_pc: int, scale: tuple[int, ...]) -> int | None:
    """The diatonic position of *midi*: the EXACT inverse of `diatonic_pos_to_midi` on the same origin, or None
    where its pitch class is no degree of *scale* on *root_pc* -- a chromatic pitch has no position, and is never
    snapped to the nearest one (L025). Stated once for every reader that turns a natural pitch back into a
    position (the solo line's `solo_line_pitch.to_pos`, the N-voice companion thread across a key seam)."""
    rel = (midi - root_pc) % PITCH_CLASSES  # lawcheck: L028 pitch-class fold
    if rel not in scale:
        return None
    step = scale.index(rel)
    octave = (midi - root_pc - scale[step]) // PITCH_CLASSES - 1  # lawcheck: L028 pitch to octave, one unit
    pos = octave * DIATONIC_DEGREE_COUNT + step  # lawcheck: L028 octave and step to position
    assert diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale) == midi, (
        f"MIDI {midi} does not round-trip through position {pos} (root pc {root_pc}, scale {scale}): the inverse "
        f"and diatonic_pos_to_midi disagree on the origin")
    return pos


def degrees_to_midi_or_none(
    degrees: list[int],
    pitch_levels: list[int],
    home_key: str,
    opening_degree: int,
    opening_octave: int,
    alterations: list[int] | None = None,
) -> list[int] | None:
    """Line MIDI for the given opening octave, or None if any note leaves valid
    MIDI [0, 127]. The screening variant of degrees_to_midi_with_octave: an
    octave-fitting probe (exordium_octave) sweeps opening octaves to find the
    least-breach seat, some of which are not viable (a low consort line probed at
    octave 1 underflows), and skips a None line rather than crashing. The strict
    variant below asserts instead, for a line that MUST seat. The degree/pitch-level
    consistency (a real invariant) is asserted in both; only the MIDI range screens.

    *alterations* is an OPTIONAL per-note chromatic delta in semitones (the minor
    raised leading tone is +1 on a degree 7, theory.leading_tone), added to the
    diatonic MIDI so the line SOUNDS its warranted spelling. None (or all zeros) is
    byte-identical to the natural realisation, so every major and every
    already-natural caller is unaffected."""
    assert len(degrees) == len(pitch_levels) and (
        alterations is None or len(alterations) == len(degrees)
    ), (
        f"length mismatch: degrees {len(degrees)}, pitch_levels {len(pitch_levels)}, "
        f"alterations {None if alterations is None else len(alterations)}"
    )
    root_pc, mode = parse_key(home_key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    base_pos: int = opening_octave * 7 + (opening_degree - 1)
    result: list[int] = []
    for i, (deg, pl) in enumerate(zip(degrees, pitch_levels)):
        abs_pos: int = base_pos + pl
        assert (abs_pos % 7) + 1 == deg, (  # lawcheck: L028 diatonic position mod 7, +1 -> 1-based scale degree (same unit)
            f"Pitch level inconsistency: degree={deg}, pitch_level={pl}, "
            f"opening=({opening_degree}, oct {opening_octave}), "
            f"expected degree={(abs_pos % 7) + 1}"
        )
        midi: int = diatonic_pos_to_midi(pos=abs_pos, root_pc=root_pc, scale=scale) + (
            alterations[i] if alterations is not None else 0)
        if not 0 <= midi <= 127:
            return None
        result.append(midi)
    return result


def degrees_to_midi_with_octave(
    degrees: list[int],
    pitch_levels: list[int],
    home_key: str,
    opening_degree: int,
    opening_octave: int,
    alterations: list[int] | None = None,
) -> list[int]:
    """Convert degrees + explicit pitch levels to MIDI. L025-compliant: no proximity.

    Hoisted from subject_writer (component_refactor_plan.md Phase 1) so the pure
    degree->MIDI helper lives with the scale/key arithmetic it uses and theory
    no longer reaches into the writer/imitative path. Byte-identical: each note
    is `diatonic_pos_to_midi(pos=opening + pl, ...)`, the same octave-corrected
    arithmetic the old local `_pc_and_octave_to_midi` performed. The strict
    variant: a line that MUST seat, so out-of-range MIDI is an error, not a skip
    (degrees_to_midi_or_none is the screening variant for octave-fit probes).

    *alterations* (optional) is the per-note chromatic delta the natural realisation
    adds to sound a warranted spelling (theory.leading_tone); None is byte-identical."""
    result: list[int] | None = degrees_to_midi_or_none(
        degrees=degrees, pitch_levels=pitch_levels, home_key=home_key,
        opening_degree=opening_degree, opening_octave=opening_octave,
        alterations=alterations,
    )
    assert result is not None, (
        f"MIDI out of range: line at opening=({opening_degree}, oct "
        f"{opening_octave}), key={home_key} leaves valid MIDI [0, 127]"
    )
    return result


# --- harmonic-minor diatonic arithmetic ---------------------------------------
# Re-homed from the fortspinnung tower's scale.py (finding 0162 /
# fortspinnung_circle_of_fifths.md step 1). The tower and the spun_thread renderer
# that shared these are gone (the renderer deleted 2026-09-15, with the chord /
# step / degree-bridge helpers only it read); the journey goal resolver reads the two
# that remain, on the MAJOR / HARMONIC-minor scale of the key.


def scale_pcs(key_pc: int, mode: str) -> tuple[int, ...]:
    """The seven pitch classes of ``key_pc``'s scale (major / HARMONIC minor)."""
    assert mode in ("major", "minor"), f"mode must be major|minor, got {mode!r}"
    offs: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_HARMONIC_ST
    return tuple((key_pc + x) % PITCH_CLASSES for x in offs)  # lawcheck: L028 pitch-class fold


def degree_pc(key_pc: int, mode: str, degree: int) -> int:
    """The pitch class of scale degree ``degree`` (1-7) in ``key_pc``'s scale."""
    assert 1 <= degree <= 7, f"scale degree must be in 1-7, got {degree}"
    return scale_pcs(key_pc, mode)[degree - 1]
