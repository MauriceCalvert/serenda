# Duration convention: whole-note units (Fraction(1,4) = crotchet).
"""The copy count of a march chunk the complex can actually march (plan_execute.md S7.3.4).

`weaver_search_steps._next_chunk` sizes a chunk from the gap alone (up to `_MAX_MARCH_COPIES` half-bar copies). A
complex's certified sequence models are a table per copy count (`weaver_episode._models`): a subject whose cells hold
a lawful figure over two or three copies may hold none over four, in either direction, and the chunk then has no
candidate at all -- the executor's refusal 'after march/stamp: empty'. The subject certificate reads the fixed
stations only, so the march must size itself to the table: the largest copy count at most *copies* that has a model
(parity, either direction, or the plan's levels), never leaving a single half-bar copy after it (the remainder rule of
`_next_chunk`). The rest of the gap is the next chunk's.
"""
from fractions import Fraction

from common.domain import HarmonicGrid
from weave.weave_complex import WeaveComplex
from weave.weave_march_plan import planned_levels
from weave.weave_station_key import station_complex
from weave.weaver_episode import ordered_models, sequence_models_at
from weave.weaver_search_steps import _MAX_MARCH_COPIES

_MAX_COPIES: int = _MAX_MARCH_COPIES
_MIN_COPIES: int = 2   # a march needs a half-bar pair (`_next_chunk` returns None below it)


def _marchable(*, cx: WeaveComplex, plan_cx: WeaveComplex, grid: HarmonicGrid | None, onset: Fraction, copies: int) -> bool:
    if ordered_models(cx, copies, 1) or ordered_models(cx, copies, -1):
        return True
    levels = planned_levels(cx=plan_cx, grid=grid, onset=onset, copies=copies)
    return levels is not None and bool(sequence_models_at(cx, levels))


def marchable_copies(*, cx: WeaveComplex, plan_cx: WeaveComplex, grid: HarmonicGrid | None, onset: Fraction, copies: int, total: int) -> int:
    """*copies* lowered to the largest count the complex *cx* (the chunk's station complex; *plan_cx* the plan's own, which holds the sequenced episodes) has a model for, where
    *total* half-bar copies remain in the gap. Returns *copies* unchanged where none is marchable, so the executor's
    refusal still names the station that has no candidate."""
    for count in range(copies, _MIN_COPIES - 1, -1):
        if total - count == 1:
            continue
        if _marchable(cx=cx, plan_cx=plan_cx, grid=grid, onset=onset, copies=count):
            return count
    return copies


def unmarchable_gap(*, cx: WeaveComplex, plan_cx: WeaveComplex, entries: list, grid: HarmonicGrid | None) -> str | None:
    """The first gap between two plan entries that holds a march yet no copy count 2..`_MAX_COPIES` has a model in the
    station complex at its start, named; None where every gap can march. The gap opens where the earlier entry's
    subject ends (rounded up to a half bar), so a gap the entry itself fills asks nothing. The subject certificate's
    reading of the march stations (`weave_certificate.uncovered` reads the fixed ones)."""
    bar: Fraction = Fraction(cx.metre[0], cx.metre[1])
    half: Fraction = bar / 2
    length: Fraction = sum(cx.lines[0].durations, Fraction(0))
    held: Fraction = -(-length // half) * half
    for earlier, later in zip(entries, entries[1:]):
        start: Fraction = (earlier.bar - 1) * bar + held
        total: int = int(((later.bar - 1) * bar - start) / half)
        if total < _MIN_COPIES:
            continue
        station: WeaveComplex = station_complex(cx=plan_cx, grid=grid, onset=start)
        if not any(_marchable(cx=station, plan_cx=plan_cx, grid=grid, onset=start, copies=count)
                   for count in range(_MIN_COPIES, min(_MAX_COPIES, total) + 1)):
            return (f"the gap before the bar-{later.bar} {later.treatment} entry ({later.local_key}) holds a march "
                    f"but the complex has no certified sequence model at 2 to {_MAX_COPIES} copies from bar "
                    f"{int(start / bar) + 1}")
    return None
