# Degree convention: 1-based (tonic=1, leading tone=7)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""The architecture of ONE model piece, instantiated in the piece's own key (see common.domain facade).

A Form that follows a model (`docs/Tier3_Design/cello_prelude.md` S8.2, ruling R4) draws one Bach piece
per composition and keeps its architecture: bar count, metre, phases, key itinerary, pedal runs, the
dominant block, the apex and its climb, the close. `ModelPlan` is that architecture after the draw, in
the drawn key -- the plan layer (S8.10) -- carried on `FormalPlan.model_plan` so the walk, the line and
the close read it instead of drawing it again (A005).

Bars are 1-based and inclusive, as the model files state them. A pitch is carried twice: the model's
own MIDI (its register in Bach's key) and its pitch class in the drawn key. The SEAT of a transposed
pitch is not a plan fact -- it is decided where the bass and the line are built (S8.3, S8.4).

Every aggregate checks its own shape at construction, so a model file that parses into a malformed
architecture fails here, naming the part, rather than as a wrong bar deep in a later layer.
"""
from dataclasses import dataclass

_PITCH_CLASSES = 12
_TILE_ENDS = ("start", "end")


def _assert_span(*, first_bar: int, last_bar: int, what: str) -> None:
    assert type(first_bar) is int and type(last_bar) is int and 1 <= first_bar <= last_bar, (
        f"{what}: bars {first_bar!r}-{last_bar!r} are not a 1-based inclusive range")


def _assert_tiles(*, spans: tuple, bars: int, what: str) -> None:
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
        _assert_span(first_bar=self.first_bar, last_bar=self.last_bar, what=f"phase {self.name!r}")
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
        _assert_span(first_bar=self.first_bar, last_bar=self.last_bar, what=f"pedal {self.degree!r}")
        assert 0 <= self.pitch_class < _PITCH_CLASSES, f"pedal pitch class {self.pitch_class!r}"


@dataclass(frozen=True)
class PlanApex:
    """The piece's highest note, where it sounds, and how the line climbs to it (S2.4)."""
    pitch_class:     int
    model_midi:      int
    bars:            tuple[int, ...]
    climb:           str
    climb_start_bar: int
    climb_semitones: int
    climb_bars:      int

    def __post_init__(self) -> None:
        assert self.bars and all(type(b) is int and b >= 1 for b in self.bars), f"apex bars {self.bars!r}"
        assert 0 <= self.pitch_class < _PITCH_CLASSES, f"apex pitch class {self.pitch_class!r}"


@dataclass(frozen=True)
class PlanClose:
    """The close window as mined (the last bars) and the final sonority: its bar, and the intervals
    of its upper notes above the lowest one, which is the tonic (S2.5)."""
    first_bar:       int
    last_bar:        int
    final_bar:       int
    final_intervals: tuple[int, ...]

    def __post_init__(self) -> None:
        _assert_span(first_bar=self.first_bar, last_bar=self.last_bar, what="close window")
        assert self.final_intervals and all(type(i) is int and i > 0 for i in self.final_intervals), (
            f"the final chord's intervals above its bass must be positive, got {self.final_intervals}")


@dataclass(frozen=True)
class ModelPlan:
    """The drawn model's architecture in the drawn key. `transpose` is the rise in semitones (0-11)
    from the model's own tonic to the drawn one; `block` indexes the dominant block in `pedals`, and
    `block_tile_end` says which end of the figure tile its pedal occupies (S2.10)."""
    model:          str
    metre:          tuple[int, int]
    bars:           int
    home_key:       str
    transpose:      int
    arch:           tuple[PlanBars, ...]
    phases:         tuple[PlanPhase, ...]
    regions:        tuple[PlanRegion, ...]
    pedals:         tuple[PlanPedal, ...]
    block:          int
    block_tile_end: str
    apex:           PlanApex
    close:          PlanClose

    def __post_init__(self) -> None:
        for spans, what in ((self.arch, "arch"), (self.phases, "phases"), (self.regions, "key regions")):
            _assert_tiles(spans=spans, bars=self.bars, what=what)
        assert all(p.last_bar <= self.bars for p in self.pedals), f"{self.model}: a pedal runs past the piece"
        assert 0 <= self.block < len(self.pedals) and self.pedals[self.block].block, (
            f"{self.model}: the dominant block must index a pedal BLOCK, got {self.block}")
        assert self.block_tile_end in _TILE_ENDS, f"block_tile_end {self.block_tile_end!r}"
        assert max(self.apex.bars) <= self.bars, f"{self.model}: the apex falls past the piece"
        assert self.close.last_bar == self.close.final_bar == self.bars, (
            f"{self.model}: the close must end the piece with its final chord, got {self.close}")
        assert 0 <= self.transpose < _PITCH_CLASSES, f"transpose {self.transpose!r}"
