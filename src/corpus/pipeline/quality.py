"""Junk gate for mined figures (gesture_design.md sec.1.5, sec.7 step 3).

"Favourite" is not the same as "good head": a frequent figure may be a
connective cliche. The clearest junk is the repeated note -- a held or
restruck pitch carries no melodic identity. We reject pure/excessive
repeated-note figures, mirroring vocabulary.py's max_repeated_proportion.
We deliberately do NOT reject monotonic scales here: a plain scale run is a
real (if generic) head, and the distinctiveness term already ranks it low.
"""
from typing import Tuple

from corpus.pipeline.constants import MAX_REPEATED_PROPORTION


def repeated_proportion(intervals: Tuple[int, ...]) -> float:
    """Fraction of intervals that are zero (a held / restruck pitch)."""
    assert len(intervals) > 0, "intervals cannot be empty"
    zeros = sum(1 for interval in intervals if interval == 0)
    return zeros / len(intervals)


def is_head_candidate(intervals: Tuple[int, ...]) -> bool:
    """True if the figure has enough melodic motion to be a head gesture."""
    if all(interval == 0 for interval in intervals):
        return False
    return repeated_proportion(intervals) <= MAX_REPEATED_PROPORTION
