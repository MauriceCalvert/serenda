"""The woven body's SUBSTITUTE WALK on the machine's workers (plan_fidelity_spec.md S33; his standing ruling
2026-10-05: independent search attempts run on the machine's workers from the start).

A substitute at draw offset k is independent of every other: its draw, its own plan (his R17) and its weave are a
function of the brief and k alone (A005). The serial walk tries k = first+1, first+2, ... and plays the first that
weaves, skipping a subject whose MATERIAL already refused (one row is one pair, one deterministic refusal: #0376).
`first_woven` gives that exact answer with `workers` attempts in flight: it submits offsets in order, never past an
offset already known to weave, and RESOLVES them in offset order with the serial walk's own rule -- so the outcomes
it returns, and the trace replayed from them, are the serial walk's. A worker's exception is raised only when the
resolution reaches its offset: an offset past the winner was never the serial walk's to run.

One worker runs the same resolution in process, with no pool (every programmatic caller's default and the tests').
"""
from __future__ import annotations

from collections.abc import Callable
from concurrent.futures import FIRST_COMPLETED, Future, ProcessPoolExecutor, wait
from typing import Protocol, TypeVar


class Tried(Protocol):
    """What the resolution reads off one attempt: the subject's material and whether it wove."""

    @property
    def material(self) -> tuple: ...

    @property
    def wove(self) -> bool: ...


T = TypeVar("T", bound=Tried)
# One attempt: (draw offset, the materials already known to refuse) -> its outcome. Picklable for a worker pool.
Attempt = Callable[[int, frozenset[tuple]], T]


def first_woven(*, attempt: Attempt[T], offsets: range, refused: frozenset[tuple], workers: int,
                ) -> tuple[list[T], T | None]:
    """Every attempt the serial walk over *offsets* makes, in order, and the first that weaves (None: none does).
    *refused* is the materials already known to refuse (the drawn subject's, when it refused)."""
    assert workers >= 1, f"the substitute walk needs at least one worker, got {workers}"
    assert offsets.step == 1, f"the substitute walk tries consecutive draw offsets, got {offsets}"
    if workers == 1:
        return _in_order(attempt=attempt, offsets=offsets, refused=refused)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        return _speculative(pool=pool, attempt=attempt, offsets=offsets, refused=refused, workers=workers)


def _in_order(*, attempt: Attempt[T], offsets: range, refused: frozenset[tuple]) -> tuple[list[T], T | None]:
    """The serial walk itself: each offset tried in turn, knowing every refusal before it."""
    known: set[tuple] = set(refused)
    tried: list[T] = []
    for offset in offsets:
        outcome: T = attempt(offset, frozenset(known))
        tried.append(outcome)
        if _resolve(outcome=outcome, known=known):
            return tried, outcome
    return tried, None


def _resolve(*, outcome: Tried, known: set[tuple]) -> bool:
    """The serial walk's rule for one attempt, in offset order: a material already refused is skipped, the first that
    weaves plays, any other refuses (and its material is known from here on). True when *outcome* plays."""
    if outcome.material in known:
        return False
    if outcome.wove:
        return True
    known.add(outcome.material)
    return False


def _speculative(*, pool: ProcessPoolExecutor, attempt: Attempt[T], offsets: range, refused: frozenset[tuple],
                 workers: int) -> tuple[list[T], T | None]:
    """`_in_order`'s answer with *workers* offsets in flight: submitted in order, never past the lowest offset already
    known to weave, resolved in order. The pool's workers are terminated the moment the answer is known, so an
    attempt past the winner is never waited for."""
    known: set[tuple] = set(refused)
    tried: list[T] = []
    flight: dict[Future[T], int] = {}
    finished: dict[int, Future[T]] = {}
    upcoming: int = offsets.start
    cursor: int = offsets.start
    while cursor < offsets.stop:
        bound: int = min((k for k, f in finished.items() if f.exception() is None and f.result().wove),
                         default=offsets.stop)
        while upcoming < min(bound, offsets.stop) and len(flight) < workers:
            flight[pool.submit(attempt, upcoming, frozenset(known))] = upcoming
            upcoming += 1
        done, _ = wait(flight, return_when=FIRST_COMPLETED)
        for future in done:
            finished[flight.pop(future)] = future
        while cursor in finished:
            future: Future[T] = finished.pop(cursor)
            cursor += 1
            failure: BaseException | None = future.exception()
            if failure is not None:
                pool.terminate_workers()
                raise failure
            outcome: T = future.result()
            tried.append(outcome)
            if _resolve(outcome=outcome, known=known):
                pool.terminate_workers()
                return tried, outcome
    return tried, None
