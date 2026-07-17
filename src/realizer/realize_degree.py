"""The companion's degree helper (line_engine_socket.md S2 -- shared by follower/walk/drone).

A companion works in absolute MIDI (the chord-tone ladder is MIDI), but a `RawNote` carries a
1-based diatonic degree the emit tail hands to `Note.degree`. `degree_in_key` recovers that degree
from a realised pitch, mapping a raised chromatic tone to the degree one below (as
`figuration._skeleton._root_degree_in_frame` does). The degree is inert past `spell_and_emit` (the
grid drives chromatic spelling), so a plausible diatonic degree is sufficient. One definition (A007).
"""
from __future__ import annotations

from theory.grid_harmony import natural_scale_pcs


def degree_in_key(*, pitch: int, local_key: str) -> int:
    """The 1-based diatonic degree of *pitch* in *local_key*'s natural scale; a raised chromatic tone
    maps to the degree one below. Defaults to 1 for a pc that is neither diatonic nor a raised tone."""
    pcs: tuple[int, ...] = natural_scale_pcs(local_key)
    pc: int = pitch % 12
    for d in range(1, 8):
        if pcs[d - 1] == pc or (pcs[d - 1] + 1) % 12 == pc:
            return d
    return 1
