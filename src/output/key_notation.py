"""Key signatures for notation (notation_output.md S5.3, S10.2).

`key_to_fifths` is the delivered contract of the old musicxml_writer spec,
now living beside the state machine that consumes it: A5 seeds each measure's
accidental state from the signature in force, and both backends print the
same `fifths` count, so the mapping lives once (A007).
"""

from common.constants import NOTE_LETTERS

# Circle-of-fifths position of each MAJOR key root the engraved frame
# supports. A minor key sits three fifths flatward of its same-root major
# (Am = 0, Em = 1, Cm = -3). Roots outside this table (theoretical keys
# past seven sharps/flats) are a spelling-frame fault, not a display case.
_MAJOR_FIFTHS: dict[str, int] = {
    "Cb": -7, "Gb": -6, "Db": -5, "Ab": -4, "Eb": -3, "Bb": -2, "F": -1,
    "C": 0, "G": 1, "D": 2, "A": 3, "E": 4, "B": 5, "F#": 6, "C#": 7,
}

# The order accidentals enter a signature: sharps F C G D A E B; flats reversed.
_SHARP_ORDER: tuple[str, ...] = ("F", "C", "G", "D", "A", "E", "B")


def key_to_fifths(key: str) -> int:
    """MusicXML `<fifths>` for a serenda key string ('C' -> 0, 'Am' -> 0)."""
    minor: bool = key.endswith("m") and len(key) > 1
    root: str = key[:-1] if minor else key
    assert root in _MAJOR_FIFTHS, (
        f"key {key!r}: root {root!r} has no key signature -- the engraved key "
        f"frame supports {sorted(_MAJOR_FIFTHS)}; respell the key region"
    )
    fifths: int = _MAJOR_FIFTHS[root] - (3 if minor else 0)
    assert -7 <= fifths <= 7, (
        f"key {key!r} needs {fifths} fifths -- outside the engravable "
        f"[-7, 7]; the key region frame is wrong"
    )
    return fifths


def key_signature_alters(key: str) -> dict[str, int]:
    """letter -> alter the printed signature imposes ('D' -> {'F': 1, 'C': 1}).

    The seed of A5's per-measure accidental state: a letter absent from the
    map sounds natural under the signature alone."""
    fifths: int = key_to_fifths(key)
    if fifths >= 0:
        return {letter: 1 for letter in _SHARP_ORDER[:fifths]}
    return {letter: -1 for letter in _SHARP_ORDER[::-1][:-fifths]}


def mode_of(key: str) -> str:
    """'major' | 'minor' from the serenda key string."""
    return "minor" if key.endswith("m") and len(key) > 1 else "major"


def cancelled_letters(old_key: str, new_key: str) -> tuple[str, ...]:
    """Letters whose signature alter is REMOVED by a key change, in signature
    order -- the letters A5 marks with explicit cancelling naturals so both
    renderers agree (S5.3 key cancellation)."""
    old_map: dict[str, int] = key_signature_alters(old_key)
    new_map: dict[str, int] = key_signature_alters(new_key)
    return tuple(
        letter for letter in NOTE_LETTERS
        if letter in old_map and letter not in new_map
    )
