"""The woven substitute walk on the machine's workers (``driver_weave_walk``; plan_fidelity_spec.md S33): the
answer is the SERIAL walk's whatever the worker count. Must-rejects: a later offset that finishes first never wins; a
subject whose material already refused is skipped even when it weaves; an exception past the winner never surfaces
(the serial walk never ran it) while one before it does; no worker count below one. Scripted attempts, run in a real
worker pool (they are module-level, so a spawned worker imports them)."""
from __future__ import annotations

import sys
import time
from pathlib import Path
from typing import NamedTuple

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

from compose_workers import walk_workers  # noqa: E402
from driver_weave_walk import first_woven  # noqa: E402

_OFFSETS: range = range(1, 12)


class _Out(NamedTuple):
    offset: int
    material: tuple
    wove: bool


def _scripted(offset: int, refused: frozenset[tuple]) -> _Out:
    """Later offsets finish FIRST; offset 6 repeats offset 1's material (which refused) and weaves; 7 weaves; 9 is
    past the winner and raises; 8 weaves too, and finishes before 7."""
    time.sleep(0.02 * (_OFFSETS.stop - offset))
    assert offset != 9, "an attempt past the winner raised"
    return _Out(offset=offset, material=("m", 1) if offset == 6 else ("m", offset), wove=offset in (6, 7, 8))


def _raising_before(offset: int, refused: frozenset[tuple]) -> _Out:
    assert offset != 3, "offset 3 raised"
    return _Out(offset=offset, material=("m", offset), wove=offset == 5)


def _never(offset: int, refused: frozenset[tuple]) -> _Out:
    return _Out(offset=offset, material=("m", offset % 4), wove=False)


@pytest.mark.parametrize("workers", [1, 3])
def check_the_lowest_weaving_offset_plays_and_a_repeated_material_is_skipped(workers: int) -> None:
    tried, winner = first_woven(attempt=_scripted, offsets=_OFFSETS, refused=frozenset(), workers=workers)
    assert winner is not None and winner.offset == 7, (
        f"offset 6 repeats offset 1's refused material, so the serial walk skips it and plays 7; got {winner}")
    assert [t.offset for t in tried] == list(range(1, 8)), "every offset up to the winner, in order, and none past it"


def check_a_refused_material_known_before_the_walk_is_skipped() -> None:
    tried, winner = first_woven(attempt=_scripted, offsets=range(7, 9), refused=frozenset({("m", 7)}), workers=2)
    assert winner is not None and winner.offset == 8 and [t.offset for t in tried] == [7, 8], (
        f"7's material refused before the walk, so 7 is skipped though it weaves and 8 plays; got {winner}")


@pytest.mark.parametrize("workers", [1, 2])
def check_an_exception_before_the_winner_is_raised(workers: int) -> None:
    with pytest.raises(AssertionError, match="offset 3 raised"):
        first_woven(attempt=_raising_before, offsets=_OFFSETS, refused=frozenset(), workers=workers)


@pytest.mark.parametrize("workers", [1, 4])
def check_a_walk_no_subject_weaves_tries_every_offset(workers: int) -> None:
    tried, winner = first_woven(attempt=_never, offsets=_OFFSETS, refused=frozenset(), workers=workers)
    assert winner is None and [t.offset for t in tried] == list(_OFFSETS)


def check_no_worker_count_below_one() -> None:
    with pytest.raises(AssertionError, match="at least one worker"):
        first_woven(attempt=_never, offsets=_OFFSETS, refused=frozenset(), workers=0)


def check_the_machine_is_shared_out_over_the_seed_workers() -> None:
    assert walk_workers(requested=0, seed_workers=1) == 16
    assert walk_workers(requested=0, seed_workers=4) == 4
    assert walk_workers(requested=0, seed_workers=32) == 1, "a wide seed pool walks in process"
    assert walk_workers(requested=3, seed_workers=16) == 3, "an explicit count is the caller's"
    with pytest.raises(AssertionError, match="walk-workers"):
        walk_workers(requested=-1, seed_workers=1)
