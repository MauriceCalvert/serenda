"""WHICH bars the spun figure BREATHES on -- drawn per piece, never a modulus (P1a).

`spun_elaboration` augmented the cell on every bar whose ABSOLUTE index was a multiple of an
authored `_RELIEF_PERIOD = 3`. Two defects in one line. It was L028 family 2 and D018 -- a
modulus on a bar index taking a musical decision from a fixed number -- and the number was
wrong: 33% against the slice's measured 5.14% pooled, median 2.4%
(`planner_authority_measurements.md` S10, which carries the definition of a relief bar, the
full per-movement population and the limits). The figure was asked to breathe about six and a
half times as often as Bach's running preludes do.

It also sat, undetected, in exact phase with `device_isa._bass_led_bars`' role period of 3, so
every bass-led turn of the carrier swap landed on the thinned bar and the bass never received
the running figure. **That lock dissolves here because the drawn RATE is 5% and its spread
period is therefore about 20 -- coprime to 3 and to `CARRIER_SWAP_COPRIME_BARS = 7` -- and NOT
because drawing dissolves locks.** A draw at a rate near 1/3 would have re-phased the lock and
left it standing. The contingency is the measurement; see `vm_implementation.md` S4a P1b.

**Why the population and not its mean.** 26 of the 78 measured movements relieve NEVER and one
carries 44.2%. A single pooled 5/95 asserts "every piece breathes 5%" where the corpus says
"most barely breathe and a few breathe a lot" -- a mean standing in for a distribution nobody
looked at, which is #0293's hazard. The precedent is `data/mined/_corpus/chord_quality.yaml`,
whose header states the same reason for carrying `profiles` beside its pooled `marginal`: the
pooled row alone hands every piece the corpus mean. A piece that never relieves is a legal
outcome here, and it is the commonest one.

Drawn in the PLANNER and carried on the `FigurationSpec` (A005): the executor draws no RNG, and
two seeds breathe on different bars. The shape is `composition_model.pedal_surface`'s verbatim
-- absolute bars, an independent weighted draw per candidate.
"""
from __future__ import annotations

from dataclasses import replace

from common.domain import FigurationSpec
from rng import RngSource

# The measured per-movement relief rates of the preludes slice, as integer percentages,
# ascending: 78 movements, 4,245 bars, pooled 5.14%, median 2.4%
# (planner_authority_measurements.md S10). The POPULATION, not a summary of it -- a piece
# draws one movement's rate as its own, so the corpus's shape (26 zeroes, a 44% tail) is what
# reproduces across seeds. Module-private by reach: this is the only site that draws it.
_MEASURED_RELIEF_PERCENT: tuple[int, ...] = (
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
    1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3, 3, 4, 4, 4, 4, 4,
    4, 4, 4, 5, 5, 5, 5, 5, 5, 6, 6, 6, 6, 6, 7, 7, 7, 9, 10, 11, 11, 12, 14, 23,
    25, 44,
)

_PERCENT: int = 100


def draw_relief_bars(*, spans: list[FigurationSpec], rng: RngSource) -> frozenset[int]:
    """The ABSOLUTE bars of *spans* whose figure breathes -- an augmented statement of the
    cell instead of the running one.

    Two stages. The piece draws ONE movement's measured rate as its own colour, then every bar
    of every elaborate span is an independent weighted draw at that rate, so a span is neither
    all-running nor all-relief and the breath falls where no period puts it. A rate of 0 --
    a third of the population -- yields the empty set, and a piece that never breathes is what
    the corpus most often does.

    Non-elaborate spans are not candidates: they state the base cell every bar by definition
    (`FigurationSpec.elaborate`), so a relief bar drawn on one would be read by nothing.
    """
    assert spans, "draw_relief_bars: no spans to schedule; the model must plan the body first"
    rate: int = rng.choice(_MEASURED_RELIEF_PERCENT)
    # A third of the population never relieves, and that piece must not spend a per-bar draw
    # settling a decision the rate already made: an unconditional walk here would consume the
    # content stream in proportion to the piece's LENGTH, so adding any later draw would shift
    # with it. Early return keeps the stream's shape a property of the plan, not of the bars.
    if rate == 0:
        return frozenset()
    return frozenset(
        bar
        for sp in spans
        if sp.elaborate
        for bar in range(sp.start_bar, sp.start_bar + sp.bars)
        if rng.randrange(_PERCENT) < rate
    )


def stamp_relief_bars(*, spans: list[FigurationSpec],
                      rng: RngSource) -> list[FigurationSpec]:
    """Draw the piece's relief schedule and carry it on every span.

    One schedule per PIECE, stamped on all of them: a span reads only its own bars out of it,
    but the rate is the piece's colour and must not be re-drawn per span, which would hand a
    long piece more colours than a short one.
    """
    relief: frozenset[int] = draw_relief_bars(spans=spans, rng=rng)
    return [replace(sp, relief_bars=relief) for sp in spans]
