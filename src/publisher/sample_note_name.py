"""Read the note a sample file's NAME gives it, as a MIDI key.

A sample library names each file for the note it holds -- the Philharmonia cello's
``cello_A2_025_forte_arco-normal.mp3`` is A2, played for 0.25 s, forte. That name is what the
measured pitch (``publisher.sample_pitch``) is checked against, so reading it is a check in
its own right and anything ambiguous is refused rather than guessed at.
"""
import re

_NOTE: re.Pattern[str] = re.compile(r"([A-Ga-g])([b#]?)(-?\d+)")
_LETTER: dict[str, int] = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}
_ACCIDENTAL: dict[str, int] = {"#": 1, "b": -1, "": 0}


def midi_of(name: str) -> int:
    """``C2`` / ``Ab4`` / ``Gb3`` as a MIDI key, scientific pitch (C4 = 60)."""
    m: re.Match[str] | None = _NOTE.fullmatch(name)
    assert m is not None, f"{name!r} is not a note name like C2, Ab4 or Gb3"
    key: int = (_LETTER[m[1].lower()] + _ACCIDENTAL[m[2]] + (int(m[3]) + 1) * 12)
    assert 0 <= key <= 127, f"{name!r} is outside MIDI 0-127"
    return key
