# Degree convention: 1-based (tonic=1, leading tone=7)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""The UPPER STRAND of a model piece, and of the piece drawn from it (see common.domain facade).

A Form that follows a model plans a BAND per bar, not just a floor (`docs/Tier3_Design/cello_prelude.md`
S13): `common.domain_bass` plans the bar's lowest chord tone and this plans its highest note. Compound
melody is the reason -- S8.1 held that implied polyphony is "a constraint on the line, never an object",
and S13.1 measured what that costs: the lower strand is planned and moves like Bach's, the upper strand is
not and does not (its top leaps 0.634 of the time against BWV 1007's 0.341, four semitones at the median
against his one).

`PlanTop` is the model's own architecture: which member of its chord each body bar's top takes, the tie
between the top's move and the BASS's at the same bar line, and the band between the two anchors. That tie
cannot be pooled -- five of the six preludes leap both strands together and BWV 1007 inverts it (S13.3).
`TopAnchor` is one bar's roof after the draw, carried on `FormalPlan.top`; the line reads it as its ceiling
and must REACH it, because a roof that is only a bound reproduces the same corrugation one octave lower.
"""
from dataclasses import dataclass

from common.constants import FULL_MIDI_RANGE
from common.domain_bass import ANCHOR_MEMBERS, NON_CHORD

# The top reaches a non-chord tone often enough to be a member of its own: 25 of 179 body bars, and 9 of
# its 25 HELD tops are one -- a top held across a root change is the suspension (census statistic 9).
TOP_MEMBERS = ANCHOR_MEMBERS + (NON_CHORD,)
# Unlike the bass a repeat is an ordinary class here, not a pedal, so the vocabulary is five.
SAME = "same"
TOP_MOVES = (SAME, "step_down", "step_up", "leap_down", "leap_up")
# The three-way class the two strands are tied by, direction dropped (S13.3).
COARSE_MOVES = (SAME, "step", "leap")
# What decided a top: drawn, or the apex the model's architecture names.
TOP_KINDS = ("free", "apex")


@dataclass(frozen=True)
class PlanTop:
    """The model's own upper strand: per chord member, how many of its body bars' tops take it; per class
    of the BASS's move at a bar line, how many of its tops then moved by each class; and the band between
    the two anchors, inclusive, that every drawn bar must sit inside."""
    members:      tuple[tuple[str, int], ...]
    by_bass_move: tuple[tuple[str, tuple[tuple[str, int], ...]], ...]
    gap_band:     tuple[int, int]

    def __post_init__(self) -> None:
        assert tuple(name for name, _n in self.members) == TOP_MEMBERS and all(
            type(n) is int and n >= 0 for _name, n in self.members) and sum(
            n for _name, n in self.members) > 0, (
            f"the model's top counts {self.members} must count each of {TOP_MEMBERS} in order, some of them")
        assert tuple(name for name, _row in self.by_bass_move) == COARSE_MOVES, (
            f"the model's by_bass_move {self.by_bass_move} must key each of {COARSE_MOVES} in order")
        assert all(tuple(k for k, _n in row) == COARSE_MOVES and all(type(n) is int and n >= 0 for _k, n in row)
                   for _name, row in self.by_bass_move), (
            f"every by_bass_move row must count each of {COARSE_MOVES} in order, got {self.by_bass_move}")
        assert all(sum(n for _k, n in row) > 0 for _name, row in self.by_bass_move), (
            f"a bass move class the model never made leaves the top nothing to draw: {self.by_bass_move}")
        assert (type(self.gap_band[0]) is int and type(self.gap_band[1]) is int
                and 0 < self.gap_band[0] <= self.gap_band[1]), (
            f"the model's gap band {self.gap_band} must be [lowest, highest] semitones, the top above the bass")

    def member(self, name: str) -> int:
        return dict(self.members)[name]

    def tied(self, bass_move: str) -> dict[str, int]:
        """What the top did, by class, at the bar lines where the bass moved by `bass_move`."""
        return dict(dict(self.by_bass_move)[bass_move])


@dataclass(frozen=True)
class TopAnchor:
    """One bar's planned roof: its pitch, the member of the bar's chord it sounds, and what decided it."""
    bar:    int
    midi:   int
    member: str
    kind:   str

    def __post_init__(self) -> None:
        assert type(self.bar) is int and self.bar >= 1, f"a top anchor's bar is 1-based, got {self.bar!r}"
        assert FULL_MIDI_RANGE[0] <= self.midi <= FULL_MIDI_RANGE[1], f"bar {self.bar}: MIDI {self.midi!r}"
        assert self.kind in TOP_KINDS, f"bar {self.bar}: top kind {self.kind!r} is not one of {TOP_KINDS}"
        assert self.member in TOP_MEMBERS, (
            f"bar {self.bar}: a top anchor sounds one of {TOP_MEMBERS}, got {self.member!r}")
