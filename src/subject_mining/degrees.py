"""MIDI -> diatonic degree + pitch-level + chromatic-alteration for mined lines.

A real Bach line carries notes outside the diatonic scale. Each note is reduced
to the nearest diatonic scale step (degree 1-7, cumulative pitch level) plus a
per-note SEMITONE alteration = actual - nearest-diatonic MIDI (0 for a diatonic
note). The alteration is what GeneratedSubjectPair.*_alteration carries so the
realiser colours the diatonic degree back to Bach's pitch.
"""

from theory.harmony_scale import MAJOR_SCALE_ST, diatonic_pos_to_midi

# Diatonic positions to search when inverting MIDI -> position (~8 octaves).
_SEARCH: range = range(-60, 60)


def _nearest_pos(midi: int, root_pc: int) -> tuple[int, bool]:
    """(diatonic position, is_chromatic) for a MIDI pitch in a MAJOR key. An
    exact scale member returns its position; a chromatic note snaps to the
    nearest diatonic position (its colour is carried as the alteration)."""
    for pos in _SEARCH:
        if diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=MAJOR_SCALE_ST) == midi:
            return pos, False
    best: int = min(_SEARCH, key=lambda p: abs(
        diatonic_pos_to_midi(pos=p, root_pc=root_pc, scale=MAJOR_SCALE_ST) - midi))
    return best, True


def reduce_line(
    midis: list[int],
    root_pc: int,
) -> tuple[list[int], list[int], list[int], int]:
    """Return (degrees, pitch_levels, alteration, n_chromatic) for a MAJOR-key
    MIDI line. pitch_levels are cumulative diatonic offsets with pl[0] = 0;
    alteration[i] colours degree i back to midis[i] (a diatonic note alters 0)."""
    assert midis, "cannot reduce an empty line"
    pc: list[tuple[int, bool]] = [_nearest_pos(m, root_pc) for m in midis]
    positions: list[int] = [p for p, _ in pc]
    pos0: int = positions[0]
    degrees: list[int] = [(p % 7) + 1 for p in positions]
    pitch_levels: list[int] = [p - pos0 for p in positions]
    alteration: list[int] = [
        m - diatonic_pos_to_midi(pos=p, root_pc=root_pc, scale=MAJOR_SCALE_ST)
        for m, p in zip(midis, positions)
    ]
    n_chromatic: int = sum(1 for _, chromatic in pc if chromatic)
    return degrees, pitch_levels, alteration, n_chromatic
