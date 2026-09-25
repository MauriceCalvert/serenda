# Degree convention: 1-based (tonic=1, leading tone=7)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""The PARTS of the architecture a solo line's harmonic walk reads (see common.domain facade; the protocol is
`WalkPlan`, and the passage engine's frame, `FrameWalkView`, is the plan that carries them).

An arch span, a phase, a key region and a pedal run, each checking its own shape at construction; bars are
1-based and inclusive. The module keeps its name from the model plans it was split from, because other code
imports its `PITCH_CLASSES` (`theory.harmony_scale`, the N-voice tools; `docs/Tier3_Design/cello_prelude_passage.md`
S10.1 fix 3). The model plans' apex, close and harmonic devices left with the weave (S5.5).
"""
from dataclasses import dataclass

PITCH_CLASSES = 12


def assert_span(*, first_bar: int, last_bar: int, what: str) -> None:
    assert type(first_bar) is int and type(last_bar) is int and 1 <= first_bar <= last_bar, (
        f"{what}: bars {first_bar!r}-{last_bar!r} are not a 1-based inclusive range")


def assert_tiles(*, spans: tuple, bars: int, what: str) -> None:
    """The spans cover bars 1..bars exactly: each a 1-based range, in order, no gap, no overlap."""
    ends = [(s.first_bar, s.last_bar) for s in spans]
    assert ends and ends[0][0] == 1 and ends[-1][1] == bars and all(
        type(a) is int and type(b) is int and 1 <= a <= b for a, b in ends) and all(
        nxt[0] == cur[1] + 1 for cur, nxt in zip(ends, ends[1:])), (
        f"the plan's {what} must tile bars 1-{bars} exactly, got {ends}")


@dataclass(frozen=True)
class PlanBars:
    """A named bar range of the plan: one coarse arch span (a frame section's `arch`). Its range is checked
    where the arch is tiled (`FrameWalkView`)."""
    name:      str
    first_bar: int
    last_bar:  int


@dataclass(frozen=True)
class PlanPhase:
    """One phase of the plan, in order; `arch` names the coarse types it covers."""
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
    its bars, and how it is entered (`entry`). Its range is checked where the regions are tiled
    (`FrameWalkView`)."""
    degree:    str
    key:       str
    first_bar: int
    last_bar:  int
    entry:     tuple[str, ...]


@dataclass(frozen=True)
class PlanPedal:
    """One bass pedal run: re-struck, never held (`docs/Tier3_Design/cello_prelude.md` S2.6).
    `changes_harmony` is a `pedal` (the chord changes above it) against a `static` one (it does not);
    `block` marks the dominant pedal block."""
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
