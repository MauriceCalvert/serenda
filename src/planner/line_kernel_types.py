"""The line kernel's plain type: where an onset sits (`Place`). docs/Tier3_Design/figure_memory.md S4.1; split out of
`line_kernel` (the contract and G). L's protection keys, its marks and its speller facts went with L (deleted
2026-10-07, survey_2026-10-07_constraints S4).
"""
from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class Place:
    """Where one second-voice onset sits, pitch-independent: its part, its 1-based bar, its onset and end (whole notes
    from the piece's start) and its chord window (bar, w)."""
    part: int
    bar: int
    onset: Fraction
    end: Fraction
    window: tuple[int, int]

    def __post_init__(self) -> None:
        assert self.bar >= 1 and self.onset < self.end, f"Place: bar {self.bar}, [{self.onset}, {self.end}) is no onset"
