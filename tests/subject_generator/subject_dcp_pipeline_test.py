"""Stage overlap must preserve candidate ownership under parallel completion and resume."""
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from threading import Event

import pytest

from counterpoint.subject_search_melody import spell_melody
from counterpoint.subject_search_meterless import UnmeteredSubject
from subject_generator import subject_dcp_pipeline
from subject_generator.subject_dcp_pipeline_order import FrameOrder, FrameUnit
from subject_generator.subject_dcp_pool import MappedUnit, UnitResult
from subject_generator.subject_dcp_stage_one import StageOneCache, StageOneFailure


def _subject() -> UnmeteredSubject:
    key = "C"
    return UnmeteredSubject(spell_melody(levels=(0, 2, 1, -1, 0, 2), opening_degree=1, key=key),
                            (Fraction(1, 8),) * 4 + (Fraction(1, 4),) * 2, key)


def _thread_workers(*, workers: int, log_file: object) -> ThreadPoolExecutor:
    return ThreadPoolExecutor(max_workers=workers)


def _ignore_progress(count: int, complete: list[tuple[str, int, int]], failed: list[tuple[str, int, int]]) -> None:
    pass


def check_certification_starts_while_a_later_search_is_running(monkeypatch: pytest.MonkeyPatch) -> None:
    later_started = Event()
    early_certified = Event()
    subject = _subject()
    cache: StageOneCache = {}
    jobs: list[FrameUnit] = [(seed, ("major", 1, None)) for seed in (1, 2)]
    assignments: dict[int, int] = {}

    def search(*, seed: int, **options: object) -> tuple[UnmeteredSubject, ...]:
        if seed == 1:
            assert later_started.wait(5)
        else:
            later_started.set()
            assert early_certified.wait(5)
        return (subject,)

    def certify(seed: int, unit: MappedUnit) -> UnitResult:
        assignments[seed] = len(unit[3])
        if seed == 1:
            early_certified.set()
        return len(unit[3]), []

    monkeypatch.setattr(subject_dcp_pipeline, "new_worker_pool", _thread_workers)
    monkeypatch.setattr(subject_dcp_pipeline, "search_stage_one", search)
    result = subject_dcp_pipeline.run_pipeline(
        jobs=jobs, order=FrameOrder(cache, (4, 4), 1, 2, True, False),
        task=certify, workers=2, log_file=None, on_progress=_ignore_progress, checkpoints=None, min_notes=6)
    assert result == (1, [], [])
    assert assignments == {1: 1, 2: 0}

    assignments.clear()

    def resumed_search(**options: object) -> tuple[UnmeteredSubject, ...]:
        pytest.fail("a resumed unit must reuse its Stage 1 checkpoint")

    monkeypatch.setattr(subject_dcp_pipeline, "search_stage_one", resumed_search)
    result = subject_dcp_pipeline.run_pipeline(
        jobs=jobs, order=FrameOrder(cache, (4, 4), 1, 2, True, False),
        task=certify, workers=2, log_file=None, on_progress=_ignore_progress, checkpoints=None, min_notes=6)
    assert result == (1, [], [])
    assert assignments == {1: 1, 2: 0}


def check_out_of_order_results_cannot_claim_a_duplicate() -> None:
    subject = _subject()
    order = FrameOrder({("C", 1, 2): (subject,)}, (4, 4), 1, 2, True, False)
    order.add_jobs([(1, ("major", 1, None)), (2, ("major", 1, None))])
    order.release_ready()
    assert not order.ready
    order.cache["C", 1, 1] = (subject,)
    order.release_ready()
    assert [(seed, len(unit[3])) for seed, unit in order.ready] == [(1, 1), (2, 0)]


def check_a_failed_predecessor_blocks_only_its_own_deduplication_group() -> None:
    subject = _subject()
    cache: StageOneCache = {("C", 1, 1): StageOneFailure("failed"),
                            ("C", 1, 2): (subject,), ("Am", 1, 3): ()}
    order = FrameOrder(cache, (4, 4), 1, 2, True, False)
    order.add_jobs([(1, ("major", 1, None)), (2, ("major", 1, None)), (3, ("minor", 1, None))])
    order.release_ready()
    assert [seed for seed, _ in order.ready] == [3]
    assert order.blocked() == [("major", 1, 1), ("major", 1, 2)]
