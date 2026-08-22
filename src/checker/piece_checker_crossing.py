"""L004 voice-crossing check for the piece checker.

The lower-index voice sounding below the higher-index voice for ANY duration
(VOICE_CROSSING_MIN_BAR_FRACTION = 0 since the operator ruling 2026-08-22: any
UNPLANNED crossing is illegal), outside crossing_exempt spans and scoped to
shared-body voice pairs (#0103). An ERROR, not a warning. Split out of
piece_checker (M008); re-exported from checker.piece_checker.
"""

from collections.abc import Callable
from fractions import Fraction

from annotation.vocab import voice_full
from common.domain import Note
from theory.metre import bar_length

from checker.piece_checker_applicator import (
    _all_voice_pairs,
    for_simultaneous_pairs,
)
from checker.piece_checker_faults import PieceFault, PieceSpan, VerticalPair
from checker.piece_checker_render import at


def _check_voice_crossing(
    by_voice: dict[int, list[Note]],
    metre: tuple[int, int],
    spans: list[PieceSpan] | None,
    voice_bodies: dict[int, str] | None = None,
) -> list[PieceFault]:
    """L004 (v1_3_plan item 7): crossing -- the lower-index voice sounding
    BELOW the higher-index voice for ANY duration (operator ruling 2026-08-22,
    VOICE_CROSSING_MIN_BAR_FRACTION = 0) -- outside crossing_exempt spans
    (intentional invertible counterpoint). The #0015 interlocked-register class.

    Topology-scoped (#0103, FD-12): crossing is a fault only between two
    voices that ride the SAME physical body (a keyboard's two hands lose
    their hand identity, #0015). Voices on distinct bodies (a consort) each
    ride an independent instrument, where register inversion is idiomatic
    counterpoint, not a fault -- so the rule visits shared-body pairs only.
    `voice_bodies` None keeps the historic all-pairs (keyboard) behaviour."""
    from common.constants import VOICE_CROSSING_MIN_BAR_FRACTION

    bl: Fraction = bar_length(metre=metre)
    min_span: Fraction = bl * VOICE_CROSSING_MIN_BAR_FRACTION
    exempt_windows: list[tuple[Fraction, Fraction]] = [
        (s.start, s.end) for s in (spans or []) if s.crossing_exempt
    ]

    def exempt(t: Fraction) -> bool:
        return any(start <= t < end for start, end in exempt_windows)

    def rule(verticals: list[VerticalPair]) -> list[PieceFault]:
        faults: list[PieceFault] = []
        run_start: Fraction | None = None
        run_end: Fraction | None = None

        def flush() -> None:
            if (
                run_start is not None
                and run_end is not None
                and run_end - run_start >= min_span
            ):
                faults.append(_crossing_fault(
                    va=verticals[-1].va, vb=verticals[-1].vb,
                    start=run_start, end=run_end, metre=metre,
                ))

        for vp in verticals:
            crossed: bool = vp.na.pitch < vp.nb.pitch and not exempt(vp.t)
            if crossed:
                if run_start is None:
                    run_start = vp.t
                run_end = min(
                    vp.na.onset + vp.na.duration,
                    vp.nb.onset + vp.nb.duration,
                )
                continue
            flush()
            run_start = None
            run_end = None
        flush()
        return faults

    return for_simultaneous_pairs(
        by_voice=by_voice, rule=rule,
        pair_selector=_shared_body_pair_selector(voice_bodies=voice_bodies),
    )


def _shared_body_pair_selector(
    voice_bodies: dict[int, str] | None,
) -> Callable[[list[int]], list[tuple[int, int]]]:
    """The pair_selector the crossing check applies its rule over: shared-body
    voice pairs only (#0103). Two voices share a body iff `voice_bodies` maps
    them to the same id (`Scoring.voice_bodies`). When `voice_bodies` is None
    (partial fixtures / no scoring) every pair is shared -- the historic
    all-pairs keyboard behaviour, so the keyboard corpus is byte-identical."""
    if voice_bodies is None:
        return _all_voice_pairs

    def selector(voices: list[int]) -> list[tuple[int, int]]:
        missing: list[int] = [v for v in voices if v not in voice_bodies]
        assert not missing, (
            f"_check_voice_crossing: voice_bodies has no body for voices "
            f"{missing}; the driver must map every voice to its instrument "
            f"body (Scoring.voice_bodies) before scoping the crossing check"
        )
        return [
            (va, vb) for va, vb in _all_voice_pairs(voices)
            if voice_bodies[va] == voice_bodies[vb]
        ]

    return selector


def _crossing_fault(
    va: int,
    vb: int,
    start: Fraction,
    end: Fraction,
    metre: tuple[int, int],
) -> PieceFault:
    return PieceFault(
        kind="voice_crossing",
        onset=start,
        voices=(va, vb),
        detail=(
            f"the {voice_full(va)} sounds below the {voice_full(vb)} from "
            f"{at(onset=start, metre=metre)} to {at(onset=end, metre=metre)} "
            f"(unplanned crossing, L004; hand identity lost, #0015)"
        ),
    )
