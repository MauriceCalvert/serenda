"""The solo line's NATURAL pitch in a key: a pitch's diatonic position, its degree, and the natural a raised
pitch sounds.

Everything here is NATURAL pitch in a key -- the grid raises what its chord declares when the line is spelled. A
pitch's diatonic POSITION counts scale steps from the key's tonic at MIDI octave 1
(`theory.harmony_scale.diatonic_pos_to_midi`'s origin), so the octave of every pitch is explicit (L025). The
passage engine reads each written pitch's degree through it (`solo_line_passage`). The module was
`solo_line_tiles`: the weave's tile seating and its re-fit left with the weave, and the module took the name of
what it holds (`docs/Tier3_Design/cello_prelude_passage.md` S5.5, S7.11 commit 9).
"""
from __future__ import annotations

from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_of_midi

Key = tuple[int, str]
_STEPS = 7
_OCTAVE = 12


def scale(key: Key) -> tuple[int, ...]:
    return MAJOR_SCALE_ST if key[1] == "major" else MINOR_SCALE_ST


def to_pos(midi: int, key: Key) -> int:
    """The diatonic position of a NATURAL pitch of `key` (the inverse of `diatonic_pos_to_midi`): the one inverse,
    `theory.harmony_scale.diatonic_pos_of_midi`, asserted to find one -- the line seats natural pitches only."""
    pos = diatonic_pos_of_midi(midi=midi, root_pc=key[0], scale=scale(key))
    assert pos is not None, f"MIDI {midi} is not on {key}'s natural scale; the line seats natural pitches only"
    return pos


def natural(midi: int, key: Key, raised: frozenset[int]) -> int:
    """The NATURAL pitch of `key` that `midi` sounds: itself, or the natural its slot raises a semitone."""
    if (midi - key[0]) % _OCTAVE in scale(key):  # lawcheck: L028 pitch-class fold
        return midi
    assert (midi - 1) % _OCTAVE in raised, (  # lawcheck: L028 pitch-class fold
        f"MIDI {midi} is off {key}'s natural scale and its slot raises no natural under it ({sorted(raised)}); "
        f"a solo line reads natural pitches and lets the grid raise what its chord declares")
    return midi - 1


def degree(midi: int, key: Key) -> int:
    return to_pos(midi, key) % _STEPS + 1  # lawcheck: L028 diatonic-degree wrap
