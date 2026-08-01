"""Which pedal DRONE bars run a stepwise cascade instead of the arpeggio (#0165).

The mined upper-verb distribution over real pedal points is roughly 60% arpeggio / 40%
scale. The renderer realised the arpeggio family only, so `D.pedal.expands` had to ship as
100% arpeggio to keep the trace honest (D003) and the mined 40% simply never occurred. The
renderer realises both now (`figuration_pedal_scale`), so the draw is real.

It is drawn HERE, in the planner, and carried on the FigurationSpec (A005): the executor
draws no RNG, and two seeds put the cascade on different bars of the same arch. Shared by
both planners that lay pedal spans -- the pedal idiom (`composition_model.figuration`) and
the prelude arch's GATHER/PEDAL phases (`composition_model.prelude_arch`) -- so the mined
weight is named once (A007).
"""

from common.domain import FigurationSpec
from rng import RngSource

# The mined share of pedal-point bars whose upper voice runs a stepwise SCALE rather than a
# broken chord, as a percentage (device_schedule_executor.md S13's `{V.arpeggio ~60,
# V.scale ~40}`). Module-private by reach: this is the only site that draws against it.
_MINED_SCALE_PERCENT: int = 40


def draw_pedal_scale_bars(
    *, spans: list[FigurationSpec], rng: RngSource,
    walk_bars: "frozenset[int] | None" = None,
) -> frozenset[int]:
    """The ABSOLUTE bars of *spans* whose upper figure cascades. Each candidate bar is an
    independent weighted draw at the mined share, so a span is neither all-arpeggio nor
    all-scale and the surface alternates as the corpus does.

    WALK bars are excluded outright, never drawn and rejected: a stepwise run over a moving
    bass is the classic parallel generator, and the cascade's D013 cleanliness rests on the
    drone being oblique (#0165). *walk_bars* None means an all-drone span set (the prelude
    arch's GATHER/PEDAL), so every bar is a candidate.

    A span's FIRST bar is also excluded. It carries the seam guard into the span (the
    opening peak is advanced to an imperfect rung so the join from the previous span cannot
    complete a parallel perfect), and the arpeggio's role wave is what that guard was
    measured against; the cascade enters from the second bar, where the drone is already
    sounding and the seam is behind it."""
    walk: frozenset[int] = walk_bars or frozenset()
    return frozenset(
        bar
        for sp in spans
        for bar in range(sp.start_bar + 1, sp.start_bar + sp.bars)
        if bar not in walk and rng.randrange(100) < _MINED_SCALE_PERCENT
    )
