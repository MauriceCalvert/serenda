"""Register and rung geometry for one planned chromatic-gather bar."""

from dataclasses import dataclass


@dataclass(frozen=True)
class GatherBarSeat:
    base: int
    start: int
    count: int
    land: int
