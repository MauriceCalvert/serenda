"""The companion's degree helper (line_engine_socket.md S2 -- shared by follower/walk/drone).

A companion works in absolute MIDI (the chord-tone ladder is MIDI), but a `RawNote` carries a
1-based diatonic degree the emit tail hands to `Note.degree`. `degree_in_key` recovers that degree
from a realised pitch through the one pc-to-degree definition, `theory.grid_harmony.degree_of_pc`
(A007): a natural pc is its own degree, any other pc a raised natural of the degree below.

The degree is NOT inert. With the note's `local_key` it names the letter the engraver spells, and a
pitch that sits off that letter refuses at engrave (#0179). A degree read from the wrong natural --
F in C as a raised E -- misspells the note, or refuses it outright in a sharp-named key area (#0480).
"""
from __future__ import annotations

from theory.grid_harmony import degree_of_pc


def degree_in_key(*, pitch: int, local_key: str) -> int:
    """The 1-based diatonic degree of *pitch* in *local_key*'s natural scale; a raised chromatic tone
    maps to the degree one below."""
    return degree_of_pc(pc=pitch % 12, key=local_key)  # lawcheck: L028 midi -> pitch class
