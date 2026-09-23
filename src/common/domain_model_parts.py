# Degree convention: 1-based (tonic=1, leading tone=7)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""The PARTS of a model piece's architecture (see common.domain facade; the aggregate is `ModelPlan`).

Split from `domain_model_plan` (M008): every piece of the architecture a Form that follows a model reads
-- an arch span, a phase, a key region, a pedal run, the apex, the close and a harmonic device -- each
checking its own shape at construction. The BASS CLOCK moved out to `common.domain_clock` when this
module reached the M008 cap, joining `domain_bass` and `domain_top` as a strand of the plan in its own
file. Bars are 1-based and inclusive, as the model files state them.
A pitch is carried twice: the model's own MIDI and its pitch class in the drawn key; its SEAT is not a
plan fact (`docs/Tier3_Design/cello_prelude.md` S8.3, S8.10).
"""
from dataclasses import dataclass

PITCH_CLASSES = 12
_DEVICE_KINDS = {"chain": 1, "sequence": 2}     # a kind -> how many link classes it alternates
# How a hand chain's bass moves (the chains mine's `_bass_class`): on its roots, held as a pedal (wholly or
# mostly), stepping through inversions, or none of these.
_CHAIN_BASS = ("root", "held_pedal", "mostly_pedal", "inversion_stepwise", "mixed")


def assert_span(*, first_bar: int, last_bar: int, what: str) -> None:
    assert type(first_bar) is int and type(last_bar) is int and 1 <= first_bar <= last_bar, (
        f"{what}: bars {first_bar!r}-{last_bar!r} are not a 1-based inclusive range")


def assert_tiles(*, spans: tuple, bars: int, what: str) -> None:
    """The spans cover bars 1..bars exactly: each a 1-based range, in order, no gap, no overlap."""
    ends = [(s.first_bar, s.last_bar) for s in spans]
    assert ends and ends[0][0] == 1 and ends[-1][1] == bars and all(
        type(a) is int and type(b) is int and 1 <= a <= b for a, b in ends) and all(
        nxt[0] == cur[1] + 1 for cur, nxt in zip(ends, ends[1:])), (
        f"the model's {what} must tile bars 1-{bars} exactly, got {ends}")


@dataclass(frozen=True)
class PlanBars:
    """A named bar range of the model: one coarse arch span (`opening`, `pedal_block`, ...). Its
    range is checked where the arch is tiled (`ModelPlan`)."""
    name:      str
    first_bar: int
    last_bar:  int


@dataclass(frozen=True)
class PlanPhase:
    """One phase of the model, in order; `arch` names the coarse types it covers."""
    name:      str
    first_bar: int
    last_bar:  int
    arch:      tuple[str, ...]

    def __post_init__(self) -> None:
        assert_span(first_bar=self.first_bar, last_bar=self.last_bar, what=f"phase {self.name!r}")
        assert self.arch, f"phase {self.name!r} covers no arch type"


@dataclass(frozen=True)
class PlanRegion:
    """One key region: its degree of the home key, the concrete key it names in the drawn home key,
    its bars, and how Bach entered it (`applied_dominant`, `pivot`, `sequence`). Its range is checked
    where the regions are tiled (`ModelPlan`)."""
    degree:    str
    key:       str
    first_bar: int
    last_bar:  int
    entry:     tuple[str, ...]


@dataclass(frozen=True)
class PlanPedal:
    """One bass pedal run: re-struck, never held (S2.6). `changes_harmony` is the mined `pedal`
    (the chord changes above it) against `static` (it does not); `block` marks a pedal block."""
    degree:          str
    pitch_class:     int
    model_midi:      int
    first_bar:       int
    last_bar:        int
    changes_harmony: bool
    block:           bool
    holds_apex:      bool

    def __post_init__(self) -> None:
        assert_span(first_bar=self.first_bar, last_bar=self.last_bar, what=f"pedal {self.degree!r}")
        assert 0 <= self.pitch_class < PITCH_CLASSES, f"pedal pitch class {self.pitch_class!r}"


@dataclass(frozen=True)
class PlanApex:
    """WHERE the piece's highest note sounds and how the line climbs to it (S2.4) -- never WHICH pitch.

    The pitch is the apex bar's own chord's highest member inside the slice's mined top band
    (`solo_line_windows.apex_seat`), so it follows the key and the harmony. A pitch carried here is
    what made every G- and D-major piece refuse: the three spec preludes all top out on G4, that was
    promoted as a key-free law, and a V chord in G or D has no G to hold it (rules_layer S12.7)."""
    bars:            tuple[int, ...]
    climb:           str
    climb_start_bar: int
    climb_semitones: int
    climb_bars:      int

    def __post_init__(self) -> None:
        assert self.bars and all(type(b) is int and b >= 1 for b in self.bars), f"apex bars {self.bars!r}"


@dataclass(frozen=True)
class PlanClose:
    """The close window as mined (the last bars) and the final sonority: its bar, and the intervals
    of its upper notes above the lowest one, which is the tonic (S2.5)."""
    first_bar:       int
    last_bar:        int
    final_bar:       int
    final_intervals: tuple[int, ...]

    def __post_init__(self) -> None:
        assert_span(first_bar=self.first_bar, last_bar=self.last_bar, what="close window")
        assert self.final_intervals and all(type(i) is int and i > 0 for i in self.final_intervals), (
            f"the final chord's intervals above its bass must be positive, got {self.final_intervals}")


@dataclass(frozen=True)
class PlanDevice:
    """One harmonic device of the model at its own bars (S8.11): a `chain` (four or more chords moving by
    one link class) or a `sequence` (a period-2 run: two classes alternating, the first link's class
    first). `positions` are the bars its chords fall on, in order; a bar of the device that is not a
    position holds the chord before it. The walk holds the CLASSES here, never Bach's roots. A chain may
    name how its BASS moves (`_CHAIN_BASS`); the bass anchors stand on a `root` chain's roots (S8.13)."""
    kind:      str
    classes:   tuple[str, ...]
    first_bar: int
    last_bar:  int
    positions: tuple[int, ...]
    bass:      str | None = None

    def __post_init__(self) -> None:
        assert_span(first_bar=self.first_bar, last_bar=self.last_bar, what=f"{self.kind} device")
        assert _DEVICE_KINDS.get(self.kind) == len(self.classes), (
            f"a {self.kind!r} device alternates {_DEVICE_KINDS.get(self.kind)} link class(es), got {self.classes}")
        assert len(self.positions) >= 2 and self.positions[0] == self.first_bar and (
            self.positions[-1] == self.last_bar) and all(a < b for a, b in zip(self.positions, self.positions[1:])), (
            f"a device's chords must rise from its first bar to its last, got {self.positions} in "
            f"{self.first_bar}-{self.last_bar}")
        assert self.bass is None or (self.kind == "chain" and self.bass in _CHAIN_BASS), (
            f"a {self.kind}'s bass class {self.bass!r}: only a chain names one, among {_CHAIN_BASS}")

    def link_class(self, link: int) -> str:
        """The class of the move from position `link` to position `link + 1`."""
        assert 0 <= link < len(self.positions) - 1, f"link {link} outside a device of {len(self.positions)} chords"
        return self.classes[link % len(self.classes)]  # lawcheck: L028 a period-2 run alternates by definition
