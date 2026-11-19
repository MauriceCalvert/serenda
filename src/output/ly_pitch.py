"""LilyPond pitch and duration tokens (notation_output.md S6.3).

In LilyPond the note NAME is the spelling (`gis` vs `aes`), so section 4's
enharmonic verdict is unlosable in the emitted token. Absolute octave marks
(c' = C4); durations from the shared symbol table.
"""

from fractions import Fraction

from output.rhythm_split import split_symbols, symbol_for

_ALTER_SUFFIX: dict[int, str] = {
    -2: "eses", -1: "es", 0: "", 1: "is", 2: "isis",
}

_DURATION_DIGITS: dict[str, str] = {
    "whole": "1", "half": "2", "quarter": "4",
    "eighth": "8", "16th": "16", "32nd": "32", "64th": "64",
}


def note_name(letter: str, alter: int) -> str:
    """'G',+1 -> 'gis'; 'B',0 -> 'b'; 'F',+2 -> 'fisis'."""
    return letter.lower() + _ALTER_SUFFIX[alter]


def octave_marks(octave: int) -> str:
    """Absolute-mode marks: C4 = c' (octave 3 is unmarked)."""
    delta: int = octave - 3
    return ("'" * delta) if delta >= 0 else ("," * -delta)


def duration_token(duration: Fraction) -> str:
    """A single symbol's token: 1/4 -> '4', 3/16 -> '8.'."""
    name, dots = symbol_for(duration)
    return _DURATION_DIGITS[name] + "." * dots


def pitch_token(letter: str, alter: int, octave: int) -> str:
    return note_name(letter, alter) + octave_marks(octave)


def rest_tokens(duration: Fraction) -> list[str]:
    """Plain rests covering *duration* exactly (greedy symbol split)."""
    return [f"r{duration_token(piece)}" for piece in split_symbols(duration)]
