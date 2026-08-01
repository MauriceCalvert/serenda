"""The canon's SPANS -- the ground stated over and over, and its invariant set.

A canon's body is its harmonic GROUND, tiled from bar 1 in whole cycles, with NO
cadence stamp anywhere: a stamped cadence is music neither voice derived, so it
would break the strictness the moment it sounded. The close is the dux's own
final tonic, which the comes repeats a distance later -- the canon runs out
rather than being closed from outside (Final cadence = any audible type).

Because the cycle length IS the canon distance (canon_lock), the chord at bar b
equals the chord at bar b - distance, so the comes always replays its model over
the same harmony. `validate_canon_invariants` is that contract as a checker.
"""

from common.domain import CadenceSpec, FigurationSpec, HarmonicGrid
from planner.harmonic_planner import plan_harmonic_grid
from tracer import NULL_TRACER, Tracer

_LEAD_VOICE: int = 0


def canon_cycles(
    *, home_key: str, total_bars: int, ground: tuple[int, ...],
) -> list[FigurationSpec]:
    """Tile every bar with whole ground cycles from bar 1 (no cadence reserved)."""
    assert ground, "a canon needs a non-empty ground"
    return [
        FigurationSpec(
            start_bar=bar, bars=len(ground), from_key=home_key,
            lead_voice=_LEAD_VOICE, progression=ground,
        )
        for bar in range(1, total_bars + 1, len(ground))
    ]


def validate_canon_invariants(
    *, cycles: list[FigurationSpec], cadences: list[CadenceSpec],
    total_bars: int, ground_len: int,
) -> None:
    """The canon model's invariant subset: no cadence stamp, and a body that is
    exactly a whole number of ground cycles tiled contiguously from bar 1."""
    assert not cadences, (
        f"a strict canon takes no cadence stamp -- a stamped cadence is music "
        f"neither voice derived, so it breaks the dux/comes lock. Got "
        f"{len(cadences)} cadence(s); plan_spine must return none."
    )
    assert cycles, "a canon has no ground cycle"
    expected: int = 1
    for cycle in cycles:
        assert cycle.start_bar == expected and cycle.bars == ground_len, (
            f"ground cycle at bar {cycle.start_bar} spans {cycle.bars} bars; the "
            f"body must tile bar {expected} with a whole {ground_len}-bar cycle, "
            f"or the comes replays its model over a different chord"
        )
        expected += cycle.bars
    assert expected == total_bars + 1, (
        f"the ground cycles cover bars 1..{expected - 1} but the canon is "
        f"{total_bars} bars: its length must be a whole number of ground cycles"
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
