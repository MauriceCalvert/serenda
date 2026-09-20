# Degree convention: 1-based (tonic=1, leading tone=7)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""The UPPER STRAND of a model piece, and of the piece drawn from it (see common.domain facade).

A Form that follows a model plans a BAND per bar, not just a floor (`docs/Tier3_Design/cello_prelude.md`
S13): `common.domain_bass` plans the bar's lowest chord tone and this plans its highest note. Compound
melody is the reason -- S8.1 held that implied polyphony is "a constraint on the line, never an object",
and S13.1 measured what that costs: the lower strand is planned and moves like Bach's, the upper strand is
not and does not (its top leaps 0.634 of the time against BWV 1007's 0.341, four semitones at the median
against his one).

`PlanTop` is the model's own architecture: which member of its chord each top takes, the tie between the
top's move and the BASS's at the same bar line, and the band between the two anchors. That tie cannot be
pooled -- five of the six preludes leap both strands together and BWV 1007 inverts it (S13.3).
`TopAnchor` is one roof after the draw, carried on `FormalPlan.top`; the line reads it as its ceiling and
must REACH it, because a roof that is only a bound reproduces the same corrugation one octave lower.

THE GRAIN IS THE FIGURE WINDOW, not the bar (S19, the operator's redirection of 2026-09-19: "two separate
voices which are woven by the rolling chords"). The bar grain held ONE pitch a bar for a strand whose top
strikes 4.048 times a bar in BWV 1007, so the soprano was a ceiling and never a line. `WindowMotion` is
that line's own grammar -- how the top moves from one figure window to the next, measured on the model
itself -- and `WindowGap` is how far above the bass it then sits, measured at the same grain. The two
BAR-grain fields are kept, promoted and checked at load, but the window draw does not read them: a bar's
top is the MAX over its windows, so its gap band and its histogram seat every window at the bar's
maximum (BWV 1007 median 16 semitones against 12 per window, BWV 1009 15 against 8).
"""
from dataclasses import dataclass

from common.constants import FULL_MIDI_RANGE
from common.domain_bass import ANCHOR_MEMBERS, NON_CHORD
from theory.melodic_motion import COARSE_CLASSES, coarse_of_class, is_motion_class

# The top reaches a non-chord tone often enough to be a member of its own: 25 of 179 body bars, and 9 of
# its 25 HELD tops are one -- a top held across a root change is the suspension (census statistic 9).
TOP_MEMBERS = ANCHOR_MEMBERS + (NON_CHORD,)
# Unlike the bass a repeat is an ordinary class here, not a pedal, so the vocabulary is five.
SAME = "same"
TOP_MOVES = (SAME, "step_down", "step_up", "leap_down", "leap_up")
# The three-way class the two strands are tied by, direction dropped (S13.3). One definition, shared with
# the strands mine that measures it (`theory.melodic_motion`), so the two cannot drift apart.
COARSE_MOVES = COARSE_CLASSES
# What decided a top: drawn, or the apex the model's architecture names.
TOP_KINDS = ("free", "apex")


# A promoted share is rounded to three decimals by the mine, so a re-derivation agrees to within one.
SHARE_TOLERANCE = 0.001
@dataclass(frozen=True)
class WindowMotion:
    """The model's own SOPRANO, window to window (S19): `by_class[signed class]` counts how many of its
    figure-window moves took that class -- BWV 1007 holds 35 of 83, steps down 14, up 11, and reaches a
    seventh twice. It is the one table the window draw chains on, and it is the model's own and never the
    family's, because the two models disagree outright: 1007 steps 0.301 of the time and leaps 0.277,
    1009 leaps 0.406.

    The promoted `same_step_leap`, `up_share` and `down_share` are not carried, because `by_class` already
    states them -- they are re-derived here and asserted against the promotion instead, so the model file
    keeps its readable summary and a promotion that disagrees with itself fails at load."""
    by_class: tuple[tuple[str, int], ...]

    def __post_init__(self) -> None:
        assert self.by_class and all(type(n) is int and n > 0 and is_motion_class(name)
                                     for name, n in self.by_class), (
            f"a window-motion table counts signed melodic classes, each seen: {self.by_class}")
        assert len({name for name, _n in self.by_class}) == len(self.by_class), (
            f"a window-motion class is counted twice: {self.by_class}")

    @property
    def moves(self) -> int:
        return sum(n for _name, n in self.by_class)

    def coarse(self) -> dict[str, float]:
        """The share of each COARSE class, summed out of the signed one."""
        found = {c: 0.0 for c in COARSE_MOVES}
        for name, n in self.by_class:
            found[coarse_of_class(name)] += n / self.moves
        return found

    def within(self, coarse: str) -> dict[str, float]:
        """Each signed class's share of its own coarse class, so the coarse draw is not made twice."""
        live = {name: n for name, n in self.by_class if coarse_of_class(name) == coarse}
        mass = sum(live.values())
        return {name: n / mass for name, n in live.items()} if mass else {}

    def directions(self) -> tuple[float, float]:
        """The share of moves that went up and the share that went down."""
        return (sum(n for name, n in self.by_class if name.startswith("up_")) / self.moves,
                sum(n for name, n in self.by_class if name.startswith("down_")) / self.moves)


@dataclass(frozen=True)
class WindowGap:
    """How far the model's top sits above its bass, ONE FIGURE WINDOW at a time (S19): the band and the
    whole histogram inside it. The histogram is what seats a drawn roof, and it must be this one and not
    the bar's: a bar's top is the max over its windows, so the bar histogram puts every window at the
    bar's maximum -- BWV 1009 writes 144 of its 254 windows 3 to 8 semitones apart, where its BAR gaps
    have their mass at 15."""
    band:  tuple[int, int]
    sizes: tuple[tuple[int, int], ...]

    def __post_init__(self) -> None:
        assert self.sizes and all(type(size) is int and type(n) is int and n > 0
                                  for size, n in self.sizes), (
            f"a window-gap histogram counts positive sizes, each seen: {self.sizes}")
        seen = tuple(size for size, _n in self.sizes)
        assert len(set(seen)) == len(seen) and self.band == (min(seen), max(seen)) and self.band[0] >= 0, (
            f"the window-gap band {self.band} must be the histogram's own ends, got {seen}")

    def share(self, gap: int) -> float:
        """The model's share of the windows whose two strands sat exactly `gap` semitones apart."""
        total = sum(n for _size, n in self.sizes)
        return dict(self.sizes).get(gap, 0) / total


@dataclass(frozen=True)
class PlanTop:
    """The model's own upper strand: per chord member, how many of its body bars' tops take it; per class
    of the BASS's move at a bar line, how many of its tops then moved by each class; the band between the
    two anchors, inclusive; and the two WINDOW-grain tables the draw actually chains on (S19).

    `window_motion` is the soprano's own line from one figure window to the next, and `window_gap` is how
    far above the bass it sits at that same grain. `by_bass_move` is read at a BAR LINE only -- it is the
    one table that inverts between models, and it is measured at bar lines and nowhere else -- and
    `gap_band` is not read at all: it is the BAR's band, whose top is the max over the bar's windows, so
    it would seat every window at the bar's maximum. Both are kept, promoted and checked here, because
    the check is what makes a stale promotion a red test rather than music drawn on numbers nobody
    measured."""
    members:       tuple[tuple[str, int], ...]
    by_bass_move:  tuple[tuple[str, tuple[tuple[str, int], ...]], ...]
    gap_band:      tuple[int, int]
    window_motion: WindowMotion
    window_gap:    WindowGap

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
    """One FIGURE WINDOW's planned roof (S19): the bar it sits in, which of that bar's windows it is
    (0-based, in time order), its pitch, the member of the bar's chord it sounds, and what decided it."""
    bar:    int
    figure: int
    midi:   int
    member: str
    kind:   str

    def __post_init__(self) -> None:
        assert type(self.bar) is int and self.bar >= 1, f"a top anchor's bar is 1-based, got {self.bar!r}"
        assert type(self.figure) is int and self.figure >= 0, (
            f"bar {self.bar}: a figure window is 0-based, got {self.figure!r}")
        assert FULL_MIDI_RANGE[0] <= self.midi <= FULL_MIDI_RANGE[1], f"bar {self.bar}: MIDI {self.midi!r}"
        assert self.kind in TOP_KINDS, f"bar {self.bar}: top kind {self.kind!r} is not one of {TOP_KINDS}"
        assert self.member in TOP_MEMBERS, (
            f"bar {self.bar}: a top anchor sounds one of {TOP_MEMBERS}, got {self.member!r}")
