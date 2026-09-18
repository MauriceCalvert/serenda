# Degree convention: 1-based (tonic=1, leading tone=7)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""The BASS of a model piece, and of the piece drawn from it (see common.domain facade).

A Form that follows a model plans its bass as one ANCHOR per bar (`docs/Tier3_Design/cello_prelude.md`
S8.13): the lowest chord tone the bar stands on. `PlanBass` is part of the model's architecture -- the
model's own count, over its FREE anchors (the ones no pedal, device, step run or close fixes), of the chord
member each takes; how a member is reached is the family's habit, not the model's. `BassAnchor` is one
bar's anchor after the draw, carried on `FormalPlan.bass` for the line to stand on (S4).
"""
from dataclasses import dataclass

from common.constants import FULL_MIDI_RANGE

ANCHOR_MEMBERS = ("root", "third", "fifth", "seventh")
BASS_MOVES = ("step_down", "step_up", "leap_down", "leap_up")
NON_CHORD = "non_chord"
# What decided an anchor: drawn freely, a pedal run, the close, or a device whose bass is its root.
ANCHOR_KINDS = ("free", "pedal", "close", "root")
_MUST_BE_A_MEMBER = ("free", "root")


@dataclass(frozen=True)
class PlanBass:
    """The model's own free bass: per chord member, how many of its free anchors take it."""
    members: tuple[tuple[str, int], ...]

    def __post_init__(self) -> None:
        assert tuple(name for name, _n in self.members) == ANCHOR_MEMBERS and all(
            type(n) is int and n >= 0 for _name, n in self.members) and sum(n for _name, n in self.members) > 0, (
            f"the model's bass counts {self.members} must count each of {ANCHOR_MEMBERS} in order, some of them")

    def member(self, name: str) -> int:
        return dict(self.members)[name]


@dataclass(frozen=True)
class BassAnchor:
    """One bar's planned bass: its pitch, the member of the bar's chord it sounds (`non_chord` only under
    a pedal or the close, which hold against the chord), and what decided it (`ANCHOR_KINDS`)."""
    bar:    int
    midi:   int
    member: str
    kind:   str

    def __post_init__(self) -> None:
        assert type(self.bar) is int and self.bar >= 1, f"a bass anchor's bar is 1-based, got {self.bar!r}"
        assert FULL_MIDI_RANGE[0] <= self.midi <= FULL_MIDI_RANGE[1], f"bar {self.bar}: MIDI {self.midi!r}"
        assert self.kind in ANCHOR_KINDS, f"bar {self.bar}: anchor kind {self.kind!r} is not one of {ANCHOR_KINDS}"
        assert self.member in ANCHOR_MEMBERS + (NON_CHORD,) and not (
            self.kind in _MUST_BE_A_MEMBER and self.member == NON_CHORD), (
            f"bar {self.bar}: a {self.kind} anchor must be a member of its chord, got {self.member!r}")
        assert self.kind != "root" or self.member == "root", (
            f"bar {self.bar}: a root device's anchor is its chord's root, got {self.member!r}")
