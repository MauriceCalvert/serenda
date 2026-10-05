"""subject_dcp_in_order.in_order: independent tasks gathered in INDEX order, so the import's parallel solve
(skeletons) and CS2 layering (rows) rank exactly as their serial run did.

The task is functools.partial(pow, 2): a builtin partial pickles into a spawned worker without importing this
module, and task(i) = 2**i makes any reordering visible.
"""
import functools

import pytest

from subject_generator.subject_dcp_in_order import in_order

_TASK = functools.partial(pow, 2)
_SERIAL: list[int] = [1, 2, 4, 8, 16]


def check_one_worker_runs_in_process_in_order() -> None:
    assert list(in_order(task=_TASK, count=5, workers=1)) == _SERIAL


def check_a_pool_yields_index_order() -> None:
    assert list(in_order(task=_TASK, count=5, workers=3)) == _SERIAL


def check_more_workers_than_tasks_is_the_same_result() -> None:
    assert list(in_order(task=_TASK, count=2, workers=16)) == _SERIAL[:2]


def check_no_tasks_yields_nothing() -> None:
    assert list(in_order(task=_TASK, count=0, workers=16)) == []


@pytest.mark.parametrize("workers", [0, -1])
def check_a_non_positive_worker_count_is_refused(workers: int) -> None:
    with pytest.raises(AssertionError, match="positive process count"):
        list(in_order(task=_TASK, count=3, workers=workers))
