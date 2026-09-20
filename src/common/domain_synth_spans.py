# Degree convention: 1-based (tonic=1, leading tone=7)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""A synthesised architecture TILED into bars (see common.domain; the scale-free half is `SynthPlan`).

R10 stage S2, the second half. `SynthPlan` holds what `(slice, seed, mode)` decides; this holds what
the piece's LENGTH then decides -- the phases, the key regions, the pedal blocks and the close, all
as 1-based inclusive bar ranges, exactly as the model files used to state them.

Still key-free. A region carries its DEGREE of home and not a key, and a pedal block carries no
pitch at all: putting the architecture in a key is a separate step, the one `model_plan` does today,
and keeping it separate is what lets the resolver and the planner ask the same question twice and
get one answer.
"""
from dataclasses import dataclass

from common.domain_model_parts import assert_span, assert_tiles


@dataclass(frozen=True)
class SynthSpan:
    """A named bar range of the synthesised form: one phase."""
    name:      str
    first_bar: int
    last_bar:  int

    def __post_init__(self) -> None:
        assert_span(first_bar=self.first_bar, last_bar=self.last_bar, what=f"phase {self.name!r}")


@dataclass(frozen=True)
class SynthRegion:
    """One key region as a DEGREE of home and its bars; the key comes when the piece has one."""
    degree:    str
    first_bar: int
    last_bar:  int
    home:      bool

    def __post_init__(self) -> None:
        assert_span(first_bar=self.first_bar, last_bar=self.last_bar, what=f"region {self.degree!r}")


@dataclass(frozen=True)
class SynthBlock:
    """One pedal block at its bars. It carries no degree: the family attests none.

    Its DEGREE is genuinely unmeasured -- across the three preludes the first block stands on I, I
    and III and the third on V, V and I, with nothing separating them at n = 3 -- so the block's
    pitch is a harmonic decision downstream and is not invented here (R10 S8)."""
    first_bar:      int
    last_bar:       int
    home_dominant:  bool

    def __post_init__(self) -> None:
        assert_span(first_bar=self.first_bar, last_bar=self.last_bar, what="pedal block")


@dataclass(frozen=True)
class SynthSpans:
    """The synthesised form in bars: phases, regions, pedal blocks, the close and the apex's window.

    `apex_bars` is the dominant block the apex sounds inside, not a bar drawn for it -- the law
    places the apex and `form.yaml` refuses an apex position (refusals.apex_position)."""
    bars:      int
    phases:    tuple[SynthSpan, ...]
    regions:   tuple[SynthRegion, ...]
    blocks:    tuple[SynthBlock, ...]
    close:     tuple[int, int]
    apex_bars: tuple[int, int]

    def __post_init__(self) -> None:
        assert_tiles(spans=self.phases, bars=self.bars, what="phases")
        assert_tiles(spans=self.regions, bars=self.bars, what="key regions")
        assert all(b.last_bar <= self.bars for b in self.blocks), "a pedal block runs past the piece"
        assert all(a.last_bar < b.first_bar for a, b in zip(self.blocks, self.blocks[1:])), (
            f"the pedal blocks must be in bar order and may not overlap, got "
            f"{[(b.first_bar, b.last_bar) for b in self.blocks]}")
        assert self.close[1] == self.bars and self.close[0] == self.blocks[-1].first_bar, (
            f"the close {self.close} must end the piece and open on the last pedal block")
        held = [b for b in self.blocks if b.first_bar <= self.apex_bars[0]
                and self.apex_bars[1] <= b.last_bar and b.home_dominant]
        assert held, f"the apex window {self.apex_bars} is not inside a home-dominant pedal block"
