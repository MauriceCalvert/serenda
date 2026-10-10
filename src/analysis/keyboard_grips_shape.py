"""The CONTEXT an upper grip is mined in: its line's ROLE in the expert chord label sounding there (docs/Tier3_Design/
scarlatti_grips/design.md S6.2-S6.3). The grip CLASSES (the upper interval, the lower shape, the bass band) are
`common.grip_classes`, one definition with the surface's grip candidates (L017; moved there by G3d B8).

The role is `root`, `third`, `fifth`, `seventh`, or `other` (not a member of the label's chord: root plus
`chord_type`'s stacked intervals; the Italian sixth stacks above its bass, W1-07's method).
"""
from __future__ import annotations

from dataclasses import dataclass

from common.grip_classes import chord_role

# DCML chord types: (semitones above the reference, role) per member; the Italian sixth's reference is its bass.
_CHORD_MEMBERS: dict[str, tuple[tuple[int, str], ...]] = {
    "M": ((0, "root"), (4, "third"), (7, "fifth")), "m": ((0, "root"), (3, "third"), (7, "fifth")),
    "o": ((0, "root"), (3, "third"), (6, "fifth")), "+": ((0, "root"), (4, "third"), (8, "fifth")),
    "Mm7": ((0, "root"), (4, "third"), (7, "fifth"), (10, "seventh")),
    "mm7": ((0, "root"), (3, "third"), (7, "fifth"), (10, "seventh")),
    "o7": ((0, "root"), (3, "third"), (6, "fifth"), (9, "seventh")),
    "%7": ((0, "root"), (3, "third"), (6, "fifth"), (10, "seventh")),
    "MM7": ((0, "root"), (4, "third"), (7, "fifth"), (11, "seventh")),
    "mM7": ((0, "root"), (3, "third"), (7, "fifth"), (11, "seventh")),
    "It": ((0, "root"), (4, "third"), (10, "seventh"))}
_FROM_BASS: frozenset[str] = frozenset({"It"})


@dataclass(frozen=True)
class Label:
    """One expert chord label: the tick it starts at, its root and bass pitch classes, its DCML chord type."""
    at_tick: int
    root_pc: int
    bass_pc: int
    chord_type: str


def line_role(*, pc: int, label: Label) -> str:
    """The role of pitch class *pc* in *label*'s chord, or `other` when it is no member: the one role reading
    (`common.grip_classes.chord_role`, which the grip candidates call with the slot chord) on the label's members."""
    assert label.chord_type in _CHORD_MEMBERS, (
        f"chord type {label.chord_type!r} at tick {label.at_tick} is not a DCML type this reader knows "
        f"({sorted(_CHORD_MEMBERS)}): add its stacked intervals here")
    reference: int = label.bass_pc if label.chord_type in _FROM_BASS else label.root_pc
    return chord_role(pc=pc, reference_pc=reference, members=dict(_CHORD_MEMBERS[label.chord_type]))
