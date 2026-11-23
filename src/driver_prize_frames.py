"""Try the ranked automatic prize frames at the composition planning boundary."""

import logging
from collections.abc import Callable
from typing import NoReturn, TypeVar

_Result = TypeVar("_Result")
_logger = logging.getLogger(__name__)


class SubjectFrameRefused(AssertionError):
    """A frame exhausted its planner's subject attempts before executing the plan."""


def refuse_frame(message: str) -> NoReturn:
    raise SubjectFrameRefused(message)


def first_plannable_frame(*, frames: tuple[tuple[int, str], ...], brief: dict,
                          compose_frame: Callable[[dict], _Result]) -> _Result:
    refusals: list[str] = []
    for bars, _first in frames:
        _logger.info("Auto subject length: planning %d bars", bars)
        try:  # lawcheck: L001 a frame planning refusal advances only the automatic ranked length palette
            return compose_frame({**brief, "subject_length_bars": bars})
        except SubjectFrameRefused as error:
            _logger.info("Auto subject frame %d bars: %s", bars, error)
            refusals.append(f"{bars} bars: {error}")
    assert False, "No automatic prize frame yielded a plan. " + " ".join(refusals)
