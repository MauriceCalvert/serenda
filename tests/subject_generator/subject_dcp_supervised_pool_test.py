"""The supervised pool must deliver or fail every unit: no result, a dead worker and a silent one each end in a Future.

The tasks are module-level so a spawned worker can import them. Every check that could hang is bounded by the pool's
own timeout, and carries a pytest timeout-free guard: a stall here fails by assertion, never by waiting."""
import os
import time
from concurrent.futures import wait

import pytest

from subject_generator.subject_dcp_supervised_pool import SupervisedPool, WorkerLost

_DEADLINE: float = 120.0


def square(value: int) -> int:
    return value * value


def refuse(value: int) -> int:
    raise ValueError(f"refused {value}")


def die(value: int) -> int:
    os._exit(3)


def hang(value: int) -> int:
    time.sleep(3600)
    return value


def big(size: int) -> bytes:
    return b"x" * size


def unsendable(value: int) -> object:
    return lambda: value


def die_once(marker: str) -> str:
    if os.path.exists(marker):
        return "second attempt"
    open(marker, "w").close()
    os._exit(4)


def _pool(**options: object) -> SupervisedPool:
    return SupervisedPool(workers=2, log_file=None, **options)


def check_every_unit_delivers_its_result_with_more_units_than_workers() -> None:
    with _pool() as pool:
        futures = [pool.submit(square, n) for n in range(7)]
        done, pending = wait(futures, timeout=_DEADLINE)
    assert not pending
    assert [f.result() for f in futures] == [n * n for n in range(7)]


def check_a_tasks_exception_reaches_its_future_and_the_rest_still_run() -> None:
    with _pool() as pool:
        bad, good = pool.submit(refuse, 1), pool.submit(square, 5)
        wait([bad, good], timeout=_DEADLINE)
    with pytest.raises(ValueError, match="refused 1"):
        bad.result()
    assert good.result() == 25


def check_a_result_larger_than_the_pipe_buffer_arrives() -> None:
    with _pool() as pool:
        future = pool.submit(big, 20_000_000)
        wait([future], timeout=_DEADLINE)
    assert len(future.result()) == 20_000_000


def check_a_dead_worker_fails_its_future_after_its_retries() -> None:
    with _pool(lost_retries=1) as pool:
        future = pool.submit(die, 0)
        wait([future], timeout=_DEADLINE)
    with pytest.raises(WorkerLost, match="exited .code 3. without a result.*2 attempts"):
        future.result()


def check_a_dead_worker_is_run_again_and_can_succeed(tmp_path: object) -> None:
    marker = str(tmp_path / "died_once")
    with _pool(lost_retries=2) as pool:
        future = pool.submit(die_once, marker)
        wait([future], timeout=_DEADLINE)
    assert future.result() == "second attempt"


def check_a_silent_worker_is_killed_at_the_timeout_and_the_pool_still_finishes() -> None:
    began = time.monotonic()
    with _pool(unit_timeout=3, lost_retries=0) as pool:
        silent, fine = pool.submit(hang, 0), pool.submit(square, 6)
        wait([silent, fine], timeout=_DEADLINE)
    assert time.monotonic() - began < 60
    with pytest.raises(WorkerLost, match="no result within 3 s"):
        silent.result()
    assert fine.result() == 36


def check_an_unsendable_result_becomes_a_fault_not_a_stall() -> None:
    with _pool() as pool:
        future = pool.submit(unsendable, 1)
        wait([future], timeout=_DEADLINE)
    with pytest.raises(RuntimeError, match="could not cross the process boundary"):
        future.result()


def check_an_unpicklable_task_argument_fails_that_unit_only() -> None:
    with _pool() as pool:
        bad, good = pool.submit(square, lambda: 1), pool.submit(square, 3)
        wait([bad, good], timeout=_DEADLINE)
    assert bad.exception() is not None
    assert good.result() == 9


def check_leaving_the_pool_with_an_error_kills_what_is_running_and_fails_the_rest() -> None:
    futures = []
    with pytest.raises(KeyError):
        with _pool() as pool:
            futures = [pool.submit(hang, n) for n in range(4)]
            time.sleep(1)
            raise KeyError("stop")
    done, pending = wait(futures, timeout=_DEADLINE)
    assert not pending
    assert all(isinstance(f.exception(), WorkerLost) for f in futures)


def check_a_pool_refuses_work_once_closed() -> None:
    with _pool() as pool:
        pass
    with pytest.raises(AssertionError, match="closed"):
        pool.submit(square, 1)


@pytest.mark.parametrize("options", [{"unit_timeout": 0}, {"lost_retries": -1}])
def check_nonsense_limits_are_refused(options: dict[str, float]) -> None:
    with pytest.raises(AssertionError):
        _pool(**options)


_SLOW_START_SCRIPT: str = """import time
time.sleep(2)
from subject_generator.subject_dcp_supervised_pool import SupervisedPool


def square(value):
    return value * value


if __name__ == "__main__":
    with SupervisedPool(workers=2, log_file=None, lost_retries=0) as pool:
        print([future.result() for future in [pool.submit(square, n) for n in range(3)]])
"""


def check_a_worker_that_is_slow_to_start_still_receives_its_pipe(tmp_path: object) -> None:
    """On Windows the spawned child duplicates its pipe handle from the parent while starting; the parent must still
    hold it then. A main module that takes seconds to import (the sweep's) made the child die 'access denied'."""
    import subprocess
    import sys
    script = tmp_path / "slow_start.py"
    script.write_text(_SLOW_START_SCRIPT, encoding="utf-8")
    done = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, timeout=_DEADLINE)
    assert done.stdout.strip() == "[0, 1, 4]", done.stderr[-600:]
