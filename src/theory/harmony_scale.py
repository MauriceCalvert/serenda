"""Key parsing and diatonic-position to MIDI realisation."""

KEY_PC: dict[str, int] = {
    "C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3,
    "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7,
    "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11,
}

MAJOR_SCALE_ST: tuple[int, ...] = (0, 2, 4, 5, 7, 9, 11)
MINOR_SCALE_ST: tuple[int, ...] = (0, 2, 3, 5, 7, 8, 10)
# HARMONIC minor (raised 7th, 11), DISTINCT from the natural MINOR_SCALE_ST above:
# a minor dominant must carry its leading tone. The chord-tone spin (fortspinnung
# thread) and the tower ride chord tones, so its scale/degree arithmetic
# (scale_pcs/degree_pc/chord_pcs/step_below below) uses THIS tuple -- reusing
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


# --- harmonic-minor diatonic / chord-tone arithmetic --------------------------
# Re-homed from the doomed fortspinnung tower's scale.py (finding 0162 /
# fortspinnung_circle_of_fifths.md step 1) so the new spun_thread renderer and the
# tower share ONE definition and no live code imports the doomed package. Triads
# stack on the MAJOR / HARMONIC-minor scale of the home key -- the pitch-class
# arithmetic the S1 probe proved "pure Bach"; the figure rides absolute chord-tone
# pitch classes, not scale degrees.


def scale_pcs(key_pc: int, mode: str) -> tuple[int, ...]:
    """The seven pitch classes of ``key_pc``'s scale (major / HARMONIC minor)."""
    assert mode in ("major", "minor"), f"mode must be major|minor, got {mode!r}"
    offs: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_HARMONIC_ST
    return tuple((key_pc + x) % 12 for x in offs)


def degree_pc(key_pc: int, mode: str, degree: int) -> int:
    """The pitch class of scale degree ``degree`` (1-7) in ``key_pc``'s scale."""
    assert 1 <= degree <= 7, f"scale degree must be in 1-7, got {degree}"
    return scale_pcs(key_pc, mode)[degree - 1]


def chord_pcs(
    key_pc: int, mode: str, degree: int, *, seventh: bool = False,
) -> tuple[frozenset[int], int]:
    """The (pitch-class set, root pitch class) of the diatonic chord on ``degree``
    (1-7) of ``key_pc``'s scale -- stacked thirds 1-3-5, plus the diatonic 7th above
    the root when ``seventh`` (the dominant/diminished sevenths the rosalia rides)."""
    sp: tuple[int, ...] = scale_pcs(key_pc, mode)
    i: int = degree - 1
    tones: set[int] = {sp[i % 7], sp[(i + 2) % 7], sp[(i + 4) % 7]}
    if seventh:
        tones.add(sp[(i + 6) % 7])
    return frozenset(tones), sp[i % 7]


def triad(key_pc: int, mode: str, degree: int) -> tuple[frozenset[int], int]:
    """The (pitch-class set, root pitch class) of the diatonic triad on ``degree``
    (1-7) of ``key_pc``'s scale -- stacked thirds 1-3-5."""
    return chord_pcs(key_pc, mode, degree)


def step_below(key_pc: int, mode: str, midi: int) -> int:
    """The MIDI note one diatonic scale-step below ``midi`` (itself a scale tone of
    ``key_pc``'s scale). A diatonic second is one, two, or -- across the harmonic-minor
    6th-to-7th augmented second -- three semitones, read off the scale rather than
    guessed at a fixed 2. This is what makes a ``follow`` rosalia land one true degree
    down every chord."""
    scale: set[int] = set(scale_pcs(key_pc, mode))
    assert midi % 12 in scale, (
        f"step_below expects a scale tone: MIDI {midi} (pc {midi % 12}) is not in "
        f"the {key_pc}/{mode} scale {sorted(scale)}"
    )
    for d in (1, 2, 3):
        if (midi - d) % 12 in scale:
            return midi - d
    assert False, (
        f"no scale tone within 3 semitones below {midi} -- a 7-note scale always has one"
    )


def snap_to_scale(midi: int, key_pc: int, mode: str) -> int:
    """The nearest MIDI whose pitch class is a scale tone of ``(key_pc, mode)`` (ties to
    the lower). Guards ``step_below`` against a chromatic chord tone -- a secondary-dominant
    raised pc that is not a scale tone (design 6, the chromatic seam): the thread snaps the
    elision source to the nearest scale degree before stepping down, so the seam never
    throws. An already-diatonic pitch is returned unchanged."""
    scale: set[int] = set(scale_pcs(key_pc, mode))
    best: int | None = None
    for cand in range(midi - 6, midi + 7):
        if cand % 12 not in scale:
            continue
        if best is None or abs(cand - midi) < abs(best - midi):
            best = cand
    assert best is not None, (
        f"no scale tone within 6 semitones of {midi} in {key_pc}/{mode} -- impossible for "
        f"a 7-note scale"
    )
    return best


def local_degree(pc: int, key_pc: int, mode: str) -> int:
    """The 1-based diatonic degree of pitch-class ``pc`` in ``(key_pc, mode)``
    (harmonic minor, so a minor leading tone reads as degree 7). The figure rides
    chord tones -- scale tones -- so an exact match is the normal path; a rare
    off-ladder chromatic tone borrows the nearest scale degree (ties to the lower).
    The MIDI->degree bridge for a figure carried in absolute chord-tone MIDI (the
    fortspinnung thread), keeping the .note degree column, the checker and the scorer
    defined for every pitch."""
    sp: tuple[int, ...] = scale_pcs(key_pc, mode)
    if pc in sp:
        return sp.index(pc) + 1
    best_d, best_dist = 1, 12
    for d in range(1, 8):
        dist: int = min((pc - sp[d - 1]) % 12, (sp[d - 1] - pc) % 12)
        if dist < best_dist:
            best_d, best_dist = d, dist
    return best_d
