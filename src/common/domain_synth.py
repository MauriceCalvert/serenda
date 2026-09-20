# Degree convention: 1-based (tonic=1, leading tone=7)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""A SYNTHESISED architecture: the form drawn from the rules rather than taken from a named piece.

Operator ruling **R10** stage S2 (`docs/Tier3_Design/cello_prelude_rules_layer.md` S6.1). What a
Form following a model used to get by drawing one Bach file, it now gets by drawing each quantity
from `FormRules` and recombining them -- which is what R4 forbade and R9/R10 overruled, guarded by
the constraints BETWEEN the quantities rather than by copying one piece whole.

WHY THIS IS SCALE-FREE AND THE SPANS ARE NOT. The architecture is derived five separate times -- twice
above the Form (`pinned_metre`, `journey_labels`) and three times inside it -- and those five agree
only because the draw is a pure function of `(slice, seed, mode)`. The resolve-time hooks see that
triple and nothing else: no home key, no compass, no length. So everything decided here is decided
from the triple alone, and every quantity that needs the piece's LENGTH is left to `synth_spans`,
which tiles the bars once the length is known. Splitting it anywhere else would make the two
resolve-time answers disagree with the three plan-time ones.

`phase_shares` are normalised to 1.0 and are the proportions, never the bars -- the family
constrains proportion and refuses to constrain size (`form.yaml` refusals.total_bars).
"""
from dataclasses import dataclass

_SHARE_TOLERANCE = 1e-9


@dataclass(frozen=True)
class SynthPedal:
    """One pedal block before the piece has a length: where it opens, how long, and its role.

    `at` is a fraction of the piece and `bars` a count, because that is how the family measures each
    of them -- placement scales and length does not. Two of the three fields are conditional and
    each says something:

    * the LAST block carries `at = None`. The close opens on it by law, so its position follows from
      the close's length and is fixed by `synth_spans`, never drawn against it;
    * the one LONG block carries `bars = None` and a `share` instead. Seventeen bars is 0.193 of an
      88-bar prelude and would be 0.40 of a 42-bar one, so the family's single long observation only
      transfers as a fraction. Every other block is a count, which is how the family's eight short
      ones sit at 3 to 5 bars regardless of the piece."""
    at:             float | None
    bars:           int | None
    share:          float | None
    home_dominant:  bool

    def __post_init__(self) -> None:
        assert self.at is None or 0.0 <= self.at < 1.0, f"a pedal block opens at {self.at!r}"
        assert (self.bars is None) != (self.share is None), (
            f"a pedal block is a count OR a fraction, never both and never neither: "
            f"bars={self.bars!r} share={self.share!r}")
        assert self.bars is None or self.bars >= 1, f"a pedal block of {self.bars} bars"
        assert self.share is None or 0.0 < self.share < 1.0, f"a pedal block of {self.share!r}"


@dataclass(frozen=True)
class SynthPlan:
    """What `(slice, seed, mode)` alone decides -- and deliberately no more.

    THE SPLIT IS THE CONTRACT, and it was settled by measurement rather than by taste. Everything
    here is asked for at RESOLVE time, before the piece has a length: `pinned_metre` wants the metre
    and `journey_labels` the itinerary, and each sees only the triple. Everything else was tried
    here first and moved out -- drawing the phase count before the length was known rejected two
    draws in five, because `bars_per_phase` ties the count to the length so tightly that a 42-bar
    prelude admits exactly one count and an 88-bar one admits three. A quantity is drawn where its
    constraint is visible; drawing it earlier only produces a rejection later.

    `where` is the provenance label, standing where a model file's name used to stand, so a trace
    names the draw that produced the piece rather than a Bach piece the music is not."""
    slice_name:      str
    seed:            int
    mode:            str
    metre:           tuple[int, int]
    itinerary:       tuple[str, ...]
    figure_window:   str | None

    def __post_init__(self) -> None:
        assert len(self.itinerary) >= 3 and self.itinerary[0] == self.itinerary[-1], (
            f"{self.where}: the itinerary {self.itinerary} must leave home and return to it")
        assert all(a != b for a, b in zip(self.itinerary, self.itinerary[1:])), (
            f"{self.where}: {self.itinerary} repeats a degree back to back, which is one region")

    @property
    def where(self) -> str:
        """The provenance label a trace prints, in place of a model file's name."""
        return f"synth:{self.slice_name}#seed={self.seed},{self.mode}"


@dataclass(frozen=True)
class SynthForm:
    """The architecture drawn for one plan AT ONE LENGTH: everything the bars make decidable.

    Held apart from `SynthPlan` because every field here needed the length to be drawn honestly, and
    apart from `SynthSpans` because these are still the DRAWS -- the tiling that turns them into bar
    ranges, and the bands that judge the result, are the two steps after this one."""
    bars:            int
    away_shares:     tuple[float, ...]
    first_departure: int
    final_return:    int
    phase_shares:    tuple[float, ...]
    close_bars:      int
    pedals:          tuple[SynthPedal, ...]

    def __post_init__(self) -> None:
        assert abs(sum(self.phase_shares) - 1.0) < _SHARE_TOLERANCE, (
            f"the phase shares are proportions and must sum to 1.0, got {sum(self.phase_shares)}")
        assert self.away_shares, "an itinerary that never leaves home has no away region"
        assert 2 <= self.first_departure < self.final_return <= self.bars, (
            f"a piece of {self.bars} bars departs at {self.first_departure} and returns at "
            f"{self.final_return}, which is not an order")
        assert self.pedals and self.pedals[-1].at is None and all(
            p.at is not None for p in self.pedals[:-1]), (
            "only the last pedal block's placement follows from the close")
        assert sum(1 for p in self.pedals if p.home_dominant) >= 1, (
            "no dominant pedal, so the apex has nowhere the family puts it")
