"""Key signatures for notation (notation_output.md S5.3, S10.2).

`key_to_fifths` is the delivered contract of the old musicxml_writer spec,
now living beside the state machine that consumes it: A5 seeds each measure's
accidental state from the signature in force, and both backends print the
same `fifths` count, so the mapping lives once (A007).
"""

from common.constants import KEY_PC, NOTE_LETTERS

# Circle-of-fifths position of each key root the engraved frame supports, per
# mode: the fifteen signatures from seven flats to seven sharps. A minor key
# takes its RELATIVE major's signature, three fifths flatward of its same-root
# major (Am = 0, Em = 1, Cm = -3), so the minor table runs A-flat minor to
# A-sharp minor: G#m, D#m and A#m are engravable (5, 6, 7 sharps) although
# their same-root majors are not. A root outside its mode's table (a
# theoretical key past seven sharps or flats) is a spelling-frame fault, not a
# display case.
_MAJOR_FIFTHS: dict[str, int] = {
    "Cb": -7, "Gb": -6, "Db": -5, "Ab": -4, "Eb": -3, "Bb": -2, "F": -1,
    "C": 0, "G": 1, "D": 2, "A": 3, "E": 4, "B": 5, "F#": 6, "C#": 7,
}
_MINOR_FIFTHS: dict[str, int] = {
    "Ab": -7, "Eb": -6, "Bb": -5, "F": -4, "C": -3, "G": -2, "D": -1,
    "A": 0, "E": 1, "B": 2, "F#": 3, "C#": 4, "G#": 5, "D#": 6, "A#": 7,
}

# The order accidentals enter a signature: sharps F C G D A E B; flats reversed.
_SHARP_ORDER: tuple[str, ...] = ("F", "C", "G", "D", "A", "E", "B")


def key_to_fifths(key: str) -> int:
    """MusicXML `<fifths>` for a serenda key string ('C' -> 0, 'Am' -> 0)."""
    minor: bool = key.endswith("m") and len(key) > 1
    root: str = key[:-1] if minor else key
    table: dict[str, int] = _MINOR_FIFTHS if minor else _MAJOR_FIFTHS
    assert root in table, (
        f"key {key!r}: root {root!r} has no key signature in {mode_of(key)} -- "
        f"the engraved key frame supports {sorted(table)}; respell the key region"
    )
    return table[root]


def engravable_key(key: str) -> str:
    """Give a valid sounding key an available spelling when its own signature cannot be engraved."""
    minor = mode_of(key) == "minor"
    root = key[:-1] if minor else key
    table = _MINOR_FIFTHS if minor else _MAJOR_FIFTHS
    if root in table or root not in KEY_PC:
        return key
    pc = KEY_PC[root]
    name = min((name for name in table if KEY_PC.get(name) == pc), key=lambda name: abs(table[name]))
    return name + ("m" if minor else "")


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
