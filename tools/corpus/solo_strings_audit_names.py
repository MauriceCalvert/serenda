"""How the solo-string audit writes a pitch and a place, so every report section reads the same.

Part of `tools/corpus/solo_strings_audit.py`. A pitch is its sharp-spelled name plus its MIDI number
(internal spelling is sharp, CLAUDE.md); a place is a 1-based bar and `at`, the distance from that
bar's line in QUARTERS as an exact fraction ("0" is the downbeat, "7/4" the eighth semiquaver of a
3/4 bar).
"""
from __future__ import annotations

from fractions import Fraction

from solo_strings_audit_midi import BarGrid, locate

_NAMES: tuple[str, ...] = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
_OCTAVE: int = 12
_OCTAVE_OF_MIDI_ZERO: int = -1


def pitch_name(midi: int) -> str:
    return f"{_NAMES[midi % _OCTAVE]}{midi // _OCTAVE + _OCTAVE_OF_MIDI_ZERO}({midi})"


def at_text(position: Fraction) -> str:
    return str(Fraction(position))


def where_of(grid: BarGrid, tick: int) -> dict:
    bar, position = locate(grid, tick)
    return {"bar": bar, "at": at_text(position)}
