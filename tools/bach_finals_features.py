"""Parsing/feature helpers for extract_bach_finals (kept separate for M008).

Pure functions over a movement's key string and note window; no I/O. See
extract_bach_finals.py for how they compose into a vocabulary entry.
"""

from fractions import Fraction

# The 192nd-note grid a consumer recovers exact Fractions on (cadence_retrieval).
# A gesture is admitted only if every onset and duration lands dyadically on it:
# a triplet/irregular timing neither reconstructs without drift (overlapping
# frames) nor writes to the dyadic .note grid, and does not belong on a running
# 16th-note invention anyway.
_GRID: int = 192

# The closing window is the last two bars of the movement: the dominant approach
# plus its tonic resolution -- enough to carry the clausula and its lead-in, few
# enough that nothing before the cadence leaks in.
WINDOW_BARS: int = 2

# Pitch-class of each note letter; accidentals fold in as +/- 1 (sharp/flat).
_LETTER_PC: dict[str, int] = {
    "C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}

# Accidental marks: ASCII plus the Unicode music signs the corpus keys use,
# built from their code points via chr() so the source stays ASCII (L019).
# U+266F is the sharp sign, U+266D the flat sign.
_SHARP_MARKS: frozenset[str] = frozenset({"#", chr(0x266F)})
_FLAT_MARKS: frozenset[str] = frozenset({"b", chr(0x266D)})

# Church modes fold to the two tonal genders by their THIRD: a consumer only
# asks major-vs-minor, and that is what the third decides.
_MINOR_THIRD_MODES: frozenset[str] = frozenset(
    {"minor", "dorian", "phrygian", "aeolian", "locrian"})
_MAJOR_THIRD_MODES: frozenset[str] = frozenset(
    {"major", "ionian", "lydian", "mixolydian"})


def is_dyadic(values: list[float]) -> bool:
    """Every value is a dyadic fraction on the grid (power-of-two denominator)."""
    for v in values:
        den: int = Fraction(v).limit_denominator(_GRID).denominator
        if den & (den - 1) != 0:
            return False
    return True


def tonic_pc(key: str) -> int:
    """The tonic pitch class of a `vMovement.key` string ('C major', 'E-flat
    minor', 'F# major'). The first token is the tonic name; a following sharp or
    flat glyph shifts it. Mode is read separately."""
    token: str = key.strip().split()[0]
    letter: str = token[0].upper()
    assert letter in _LETTER_PC, f"unparseable key tonic in {key!r}"
    pc: int = _LETTER_PC[letter]
    for mark in token[1:]:
        if mark in _SHARP_MARKS:
            pc += 1
        elif mark in _FLAT_MARKS:
            pc -= 1
    return pc % 12  # lawcheck: L028 pitch-class wrap -- an identity, not a clock


def mode(key: str) -> str:
    """'major' or 'minor' from a `vMovement.key` string, folding church modes to
    the tonal gender their third implies."""
    lowered: str = key.lower()
    if any(name in lowered for name in _MINOR_THIRD_MODES):
        return "minor"
    assert any(name in lowered for name in _MAJOR_THIRD_MODES), (
        f"no recognisable mode in {key!r}")
    return "major"
