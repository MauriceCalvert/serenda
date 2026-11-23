"""Try ranked automatic prize keys and frames at the composition planning boundary."""

import logging
from collections.abc import Callable, Iterable
from typing import NoReturn, TypeVar

from brief.brief_prize_frames import PrizeOption

_Result = TypeVar("_Result")
_logger = logging.getLogger(__name__)


class SubjectFrameRefused(AssertionError):
    """A frame exhausted its planner's subject attempts before executing the plan."""


def refuse_frame(message: str) -> NoReturn:
    raise SubjectFrameRefused(message)


def first_plannable_prize_plan(*, options: Iterable[PrizeOption], brief: dict,
                          compose_frame: Callable[[dict], _Result]) -> _Result:
    refusals: list[str] = []
    for option in options:
        key, bars = option.home_key, option.bars
        _logger.info("Auto subject: planning %s in a %d-bar frame", key, bars)
        try:  # lawcheck: L001 a frame planning refusal advances only the automatic ranked length palette
            return compose_frame({**brief, "home_key": key, "subject_length_bars": bars})
        except SubjectFrameRefused as error:
            _logger.info("Auto subject %s, %d-bar frame: %s", key, bars, error)
            refusals.append(f"{key}, {bars}-bar frame: {error}")
    assert False, "No automatic prize key or frame yielded a plan. " + " ".join(refusals)
