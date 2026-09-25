"""Convert a Roman-numeral key journey and a concrete home key into concrete key strings.

`ROMAN_OFFSETS` maps each itinerary label to its tonic's semitones above home and its mode. The labels are
case-sensitive and read from the home's own degree, not from the key signature: `VI` is the MAJOR key +9 (from a
minor home, the raised sixth -- F minor to D major), and `bVI` the major key +8, the flat submediant (F minor to
D-flat, F-sharp minor to D, E minor to C), the cello prelude's third middle key in minor
(`data/grammars/cello_prelude/frame.yaml` `keys.third`). The table is also the alphabet
`imitative.imitative_journey` filters mined tokens by: a label added here widens it, and `bVI` is inert there
while no mined token spells it.
"""

from common.constants import PITCH_CLASS_NAMES, PITCH_CLASS_NAMES_FLAT

ROMAN_OFFSETS: dict[str, tuple[int, str]] = {
    "I":   (0,  "major"),
    "ii":  (2,  "minor"),
    "iii": (4,  "minor"),
    "IV":  (5,  "major"),
    "V":   (7,  "major"),
    "vi":  (9,  "minor"),
    "VII": (10, "major"),
    "i":   (0,  "minor"),
    "III": (3,  "major"),
    "iv":  (5,  "minor"),
    "v":   (7,  "minor"),
    "VI":  (9,  "major"),
    "bVI": (8,  "major"),
}

SCOPE_LENGTHS: dict[str, int | None] = {
    "short":    3,
    "medium":   4,
    "extended": None,
}

VALID_ROOTS: frozenset[str] = frozenset({"A", "B", "C", "D", "E", "F", "G"})

SHARP_KEYS: frozenset[str] = frozenset({
    "C", "G", "D", "A", "E", "B", "F#", "C#",
    "Am", "Em", "Bm", "F#m", "C#m", "G#m", "D#m", "A#m",
})


def resolve_journey(home_key: str, journey: list[str]) -> list[str]:
    """Map each Roman numeral label in journey to a concrete key string relative to home_key."""
    if not journey:
        raise ValueError("journey must not be empty")
    if not home_key or home_key[0] not in VALID_ROOTS:
        raise ValueError(
            f"invalid home_key {home_key!r}: first character must be one of {sorted(VALID_ROOTS)}"
        )
    for label in journey:
        if label not in ROMAN_OFFSETS:
            raise ValueError(
                f"unknown Roman numeral label {label!r}: valid labels are {sorted(ROMAN_OFFSETS)}"
            )

    root_str = home_key[:-1] if home_key.endswith("m") else home_key

    if root_str in PITCH_CLASS_NAMES:
        home_semitone = PITCH_CLASS_NAMES.index(root_str)
    elif root_str in PITCH_CLASS_NAMES_FLAT:
        home_semitone = PITCH_CLASS_NAMES_FLAT.index(root_str)
    else:
        raise ValueError(
            f"cannot parse root {root_str!r} from home_key {home_key!r}: "
            f"root not found in sharp or flat pitch-class tables"
        )

    use_sharps: bool = home_key in SHARP_KEYS

    result: list[str] = []
    for label in journey:
        offset, dest_mode = ROMAN_OFFSETS[label]
        dest_semitone = (home_semitone + offset) % 12
        dest_name = (PITCH_CLASS_NAMES[dest_semitone] if use_sharps
                     else PITCH_CLASS_NAMES_FLAT[dest_semitone])
        suffix = "m" if dest_mode == "minor" else ""
        result.append(dest_name + suffix)
    return result


def truncate_journey(journey: list[str], scope: str) -> list[str]:
    """Return a prefix of journey whose length is determined by scope."""
    if scope not in SCOPE_LENGTHS:
        raise ValueError(
            f"scope {scope!r} must be one of {sorted(SCOPE_LENGTHS)}"
        )
    n = SCOPE_LENGTHS[scope]
    return list(journey) if n is None else list(journey[:n])
