"""The canon's SPANS -- the ground stated over and over, and its invariant set.

A canon's body is its harmonic GROUND, tiled from bar 1 in whole cycles, with NO
cadence stamp anywhere: a stamped cadence is music neither voice derived, so it
would break the strictness the moment it sounded. The body's own close is the
dux's final tonic, which the comes repeats a distance later; the piece is then
landed by a free two-voice cadential coda (canon_line._build_coda) that re-enters
over the comes' trailing bars, so the canon ARRIVES rather than running out. The
coda is not a stamp on this grid -- it is added notes past the body -- so the
no-cadence invariant below still holds (Final cadence = any audible type).

Because the cycle length IS the canon distance (canon_lock), the chord at bar b
equals the chord at bar b - distance, so the comes always replays its model over
the same harmony. `validate_canon_invariants` is that contract as a checker.
"""

from common.domain import CadenceSpec, FigurationSpec, HarmonicGrid
from planner.harmonic_planner import plan_harmonic_grid
from tracer import NULL_TRACER, Tracer

_LEAD_VOICE: int = 0

# The CODA is the last CODA_BARS bars: a free V->I the dux re-enters for, so the
# canon ARRIVES rather than the comes trailing off alone. It is NOT a ground cycle
# (its progression is the cadence, not the repeated ground), so it lives outside the
# whole-cycle body and the grid plans it as its own figuration. The voicing of these
# two bars is canon_line's business; the harmonic frame is here.
CODA_BARS: int = 2
_CODA_PROGRESSION: tuple[int, ...] = (5, 1)   # V then I, in home-key root degrees


def canon_cycles(
    *, home_key: str, total_bars: int, ground: tuple[int, ...],
) -> list[FigurationSpec]:
    """The body's whole ground cycles (tiled from bar 1), then the coda's V->I. The
    body is total_bars - CODA_BARS bars, a whole number of ground cycles; the coda is
    the final CODA_BARS. Both are returned so the grid plans the whole piece."""
    assert ground, "a canon needs a non-empty ground"
    body_bars: int = total_bars - CODA_BARS  # lawcheck: L028 both are plain bar counts
    assert body_bars >= len(ground) and body_bars % len(ground) == 0, (  # lawcheck: L028 bar counts
        f"the canon body is {body_bars} bars ({total_bars} - {CODA_BARS} coda) but "
        f"must be a whole number of {len(ground)}-bar ground cycles"
    )
    cycles: list[FigurationSpec] = [
        FigurationSpec(
            start_bar=bar, bars=len(ground), from_key=home_key,
            lead_voice=_LEAD_VOICE, progression=ground,
        )
        for bar in range(1, body_bars + 1, len(ground))
    ]
    coda: FigurationSpec = FigurationSpec(
        start_bar=body_bars + 1, bars=CODA_BARS, from_key=home_key,
        lead_voice=_LEAD_VOICE, progression=_CODA_PROGRESSION,
    )
    return cycles + [coda]


def validate_canon_invariants(
    *, cycles: list[FigurationSpec], cadences: list[CadenceSpec],
    total_bars: int, ground_len: int,
) -> None:
    """The canon model's invariant subset: no cadence STAMP anywhere (the coda is
    added notes, not a stamp on this grid), a body that is exactly a whole number of
    ground cycles tiled contiguously from bar 1, and the coda as the final span."""
    assert not cadences, (
        f"a strict canon takes no cadence stamp -- a stamped cadence is music "
        f"neither voice derived, so it breaks the dux/comes lock. Got "
        f"{len(cadences)} cadence(s); plan_spine must return none."
    )
    assert len(cycles) >= 2, "a canon has no ground cycle before its coda"
    *body_cycles, coda = cycles
    body_bars: int = total_bars - CODA_BARS  # lawcheck: L028 both are plain bar counts
    expected: int = 1
    for cycle in body_cycles:
        assert cycle.start_bar == expected and cycle.bars == ground_len, (
            f"ground cycle at bar {cycle.start_bar} spans {cycle.bars} bars; the "
            f"body must tile bar {expected} with a whole {ground_len}-bar cycle, "
            f"or the comes replays its model over a different chord"
        )
        expected += cycle.bars
    assert expected == body_bars + 1, (
        f"the ground cycles cover bars 1..{expected - 1} but the canon body is "
        f"{body_bars} bars: its length must be a whole number of ground cycles"
    )
    assert coda.start_bar == body_bars + 1 and coda.bars == CODA_BARS, (
        f"the coda must be the final {CODA_BARS} bars "
        f"({body_bars + 1}..{total_bars}); got a span at bar {coda.start_bar} of "
        f"{coda.bars} bar(s)"
    )


def canon_grid(
    *, key_journey: list[tuple[int, str]], cycles: list[FigurationSpec],
    total_bars: int, metre: tuple[int, int], tracer: Tracer = NULL_TRACER,
) -> HarmonicGrid:
    """The ground's grid: one chord per bar, no cadence, so the harmony is exactly
    periodic in the canon distance."""
    return plan_harmonic_grid(
        key_journey=key_journey, cadences=[], entries=[], episodes=[],
        total_bars=total_bars, metre=metre, figurations=cycles, tracer=tracer,
    )
