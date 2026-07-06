"""The map -- the circle of fifths (prelude_planner_design.md section 4c).

Keys are arranged so one click = one accidental of difference; the click
distance between a journey's stations is the design's travel-cost metric
(near on the map = cheap to modulate between, section 4c). A minor key sits
at its relative major's position (Am=0, Em=1, Dm=-1).
"""

from typing import NamedTuple

from theory.harmony_scale import parse_key

# Sharps (positive) / flats (negative) of each MAJOR tonic pitch class, i.e.
# the tonic's position on the map: pc = (7 * index) mod 12, index in -5..6.
_MAJOR_FIFTHS_INDEX: dict[int, int] = {
    0: 0, 7: 1, 2: 2, 9: 3, 4: 4, 11: 5, 6: 6,
    1: -5, 8: -4, 3: -3, 10: -2, 5: -1,
}
_RELATIVE_MAJOR_OFFSET: int = 3   # a minor tonic's relative major sits 3 semitones up
_MAP_POSITIONS: int = 12          # the circle has twelve positions
_DOMINANT_OFFSET: int = 7         # a fifth up, in semitones


class Key(NamedTuple):
    """A key: tonic pitch class (0-11) and mode ("major" | "minor")."""

    pc: int
    mode: str


def fifths_index(key: Key) -> int:
    """``key``'s position on the map (sharps positive, C/Am = 0)."""
    assert key.mode in ("major", "minor"), f"mode must be major|minor, got {key.mode!r}"
    pc = key.pc if key.mode == "major" else (key.pc + _RELATIVE_MAJOR_OFFSET) % 12
    return _MAJOR_FIFTHS_INDEX[pc % 12]


def clicks(a: Key, b: Key) -> int:
    """The circular click distance between two keys on the map -- the cost of
    travelling between them (0 = same neighbourhood, 6 = opposite side)."""
    d = abs(fifths_index(a) - fifths_index(b)) % _MAP_POSITIONS
    return min(d, _MAP_POSITIONS - d)


def dominant_pc(key: Key) -> int:
    """The pitch class of ``key``'s dominant -- the bend's alignment target
    (the wheel step whose root is this pc becomes the applied dominant)."""
    return (key.pc + _DOMINANT_OFFSET) % 12


def key_from_name(name: str) -> Key:
    """Parse a key name into a Key via the shared theory parser: a note name,
    sharp OR flat ('C', 'F#', 'Eb'), optionally suffixed 'm' for minor ('Am',
    'F#m', 'Ebm'). The map math is pitch-class based, so a flat resolves to the
    same Key as its sharp enharmonic (Eb == D#). Defensive: an unknown name
    throws at source (parse_key). One key vocabulary across the engine -- no
    private note table to drift from theory.harmony_scale.KEY_PC (A007)."""
    pc, mode = parse_key(name)
    return Key(pc, mode)
