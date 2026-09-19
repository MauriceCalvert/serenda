# Degree convention: 1-based (tonic=1, leading tone=7)

"""Read an imported line's MIDI pitches as DEGREES, pitch levels and alterations (import step 3).

The engine's line representation is keyless: a 1-based scale degree per note, the cumulative
signed diatonic contour (`pitch_levels`, [0] == 0) and a per-note chromatic alteration in
semitones. This module is the exact INVERSE of the realisation
(`theory.harmony_scale.diatonic_pos_to_midi`), and it inverts it by ENUMERATING that function
over every diatonic position rather than re-deriving its octave arithmetic -- so the two can
never drift apart.

A chromatic pitch has two diatonic readings (C# is a raised 1 or a lowered 2). The tie is broken
by the SHARP ruling (2026-07-08, CLAUDE.md Musical Notation): the internal default is sharp, so
the raised reading wins. Within one reading there is no tie to break -- the realisation is
strictly increasing in diatonic position, so a natural pitch names at most one position. A pitch
needing more than one semitone of alteration has no reading at all and is refused: the line
representation carries single accidentals, and doubling one silently would move the note.
"""
from dataclasses import dataclass

from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_to_midi, parse_key

# Diatonic positions spanning the whole MIDI compass (7 per octave over 11 octaves), so the
# enumerated inverse covers every pitch a file can carry.
_POSITION_SPAN: int = 77
# The alteration readings a note may take, in preference order: natural first, then the SHARP
# before the flat (the 2026-07-08 ruling), so a chromatic pitch reads as a raised degree.
_READINGS: tuple[int, ...] = (0, 1, -1)


@dataclass(frozen=True)
class DiatonicLine:
    """One line read keylessly: parallel per-note tuples. `pitch_levels[0]` is 0 by construction,
    so `degrees[0]` is the line's opening degree."""
    degrees:      tuple[int, ...]
    pitch_levels: tuple[int, ...]
    alteration:   tuple[int, ...] | None


def _positions(key: str) -> dict[int, int]:
    """NATURAL MIDI pitch -> its diatonic position, by enumerating the realisation itself. The
    realisation is strictly increasing in position, so the mapping is one-to-one."""
    root_pc, mode = parse_key(key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    return {diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale): pos
            for pos in range(_POSITION_SPAN)}


def _read_note(*, midi: int, positions: dict[int, int]) -> tuple[int, int]:
    """One pitch as (diatonic position, alteration), preferring the natural reading, then the
    sharp, then the flat. Refuses a pitch no single accidental reaches."""
    for alteration in _READINGS:
        natural: int = midi - alteration
        if natural in positions:
            return positions[natural], alteration
    assert False, (
        f"MIDI pitch {midi} is no diatonic degree of the key raised or lowered by a semitone; "
        f"an imported subject's notes carry at most one accidental each")


def read_degrees(*, pitches: tuple[int, ...], key: str) -> DiatonicLine:
    """*pitches* as degrees + contour + alterations in *key*. `alteration` is None when the line
    is wholly diatonic, the convention a pair and a manifest row both use."""
    positions_by_pitch: dict[int, int] = _positions(key)
    positions: list[int] = []
    alterations: list[int] = []
    for midi in pitches:
        pos, alteration = _read_note(midi=midi, positions=positions_by_pitch)
        positions.append(pos); alterations.append(alteration)
    return DiatonicLine(
        degrees=tuple((pos % 7) + 1 for pos in positions),  # lawcheck: L028 diatonic position mod 7, +1 -> 1-based degree (an identity, same unit)
        pitch_levels=tuple(pos - positions[0] for pos in positions),
        alteration=tuple(alterations) if any(alterations) else None)
