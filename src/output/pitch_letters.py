"""Diatonic letter arithmetic for notated spelling (notation_output.md S4).

The pure vocabulary every notation module shares: the seven letters, their
natural pitch classes, the diatonic letter cycle, and the exact
(letter, alter, octave) <-> MIDI correspondence (L025: the octave is explicit
and computed, never inferred). A spelling is an enharmonic RESPELLING of a
sounding pitch -- `midi_of` is the invariant every constructed spelling is
asserted against.
"""

LETTERS: tuple[str, ...] = ("C", "D", "E", "F", "G", "A", "B")

# Natural (unaltered) pitch class of each letter.
NATURAL_PC: dict[str, int] = {
    "C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11,
}


def base_letter_of(key: str) -> str:
    """The tonic LETTER of a serenda key string ('Am' -> 'A', 'F#' -> 'F')."""
    root: str = key[:-1] if key.endswith("m") and len(key) > 1 else key
    letter: str = root[0]
    assert letter in LETTERS, f"key {key!r} has no letter tonic {letter!r}"
    return letter


def advance(letter: str, steps: int) -> str:
    """Step *steps* positions along the diatonic letter cycle C D E F G A B."""
    assert letter in LETTERS, f"unknown letter {letter!r}"
    return LETTERS[(LETTERS.index(letter) + steps) % 7]


def midi_of(letter: str, alter: int, octave: int) -> int:
    """The sounding MIDI of a spelling (middle C = C4 = 60, L025)."""
    assert letter in LETTERS, f"unknown letter {letter!r}"
    assert -2 <= alter <= 2, f"alter {alter} outside [-2, 2]"
    return (octave + 1) * 12 + NATURAL_PC[letter] + alter


def octave_for(midi: int, letter: str, alter: int) -> int:
    """The scientific octave that makes (letter, alter, octave) sound *midi*.

    Exact by construction: the letter's natural pitch plus the alter must land
    on *midi* in SOME octave (this subsumes the B-sharp/C-flat wrap cases --
    B#3 sounds midi 60, Cb4 sounds midi 59). Anything else is a spelling-frame
    fault upstream."""
    base: int = midi - alter - NATURAL_PC[letter]
    assert base % 12 == 0, (
        f"midi {midi} is not spellable as {letter}{alter:+d} in any octave -- "
        f"the letter/alter pair is wrong for this pitch"
    )
    return base // 12 - 1


def staff_step(letter: str, octave: int) -> int:
    """Diatonic staff position (C0 = 0, one per line/space): octave*7 + letter.

    The vertical coordinate stems, beams, ledger counts, and rest placement
    share -- an enharmonic respelling MOVES this while the pitch stands."""
    assert letter in LETTERS, f"unknown letter {letter!r}"
    return octave * 7 + LETTERS.index(letter)
