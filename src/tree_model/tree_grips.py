"""Enumerate same-part chord members while retaining the part's line pitch."""
from itertools import combinations
from typing import Iterator

from .tree_demands import Demand
from .tree_tonality import OCTAVE


def voicings(row: Demand) -> Iterator[tuple[int, ...]]:
    """A grip follows the line pitch in the tuple, with all fingers on distinct tones."""
    for lead in row.pitches:
        if row.grip_size == 1:
            yield (lead,)
            continue
        for members in combinations((pitch for pitch in row.pitches if pitch < lead), row.grip_size - 1):
            pitches = (lead, *members)
            if len({pitch % OCTAVE for pitch in pitches}) == len(pitches):
                yield pitches
