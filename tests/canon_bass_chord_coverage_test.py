"""The indexed canon planner agrees with the score checker on chord coverage."""

from fractions import Fraction
from itertools import product

import pytest

from canon.canon_bass_chord_coverage import chord_coverage_checker
from checker.piece_checker_harmony import check_chord_stated as score_chord_faults
from common.domain import HarmonicGrid, HarmonicSlot, Note

_METRE = (4, 4)
_BEAT = Fraction(1, 4)
_EIGHTH = Fraction(1, 8)
_ONSETS = [_EIGHTH, 3 * _EIGHTH, 5 * _EIGHTH, 7 * _EIGHTH]
_DURATIONS = [_BEAT] * len(_ONSETS)
_GRID = HarmonicGrid(slots=tuple(
    HarmonicSlot(
        start=index * _BEAT, end=(index + 1) * _BEAT, local_key="C",
        function="T", numeral=numeral, root_pc=root, chord_pcs=frozenset(pcs),
        raised_natural_pcs=frozenset(), is_dominant_prep=False,
    )
    for index, (numeral, root, pcs) in enumerate((
        ("I", 0, (0, 4, 7)), ("VII", 11, (11, 2, 5)),
        ("I", 0, (0, 4, 7)), ("I", 0, (0, 4, 7)),
    ))
))


def _note(*, voice: int, pitch: int, onset: Fraction, duration: Fraction) -> Note:
    return Note(voice=voice, pitch=pitch, onset=onset, duration=duration, local_key="C", degree=1)


@pytest.mark.parametrize("upper_voices", (0, 1, 2))
def check_indexed_coverage_matches_finished_window_checker(upper_voices: int) -> None:
    """Exercise sustained overlaps, missing roots, diminished fifths and mono windows."""
    fixed = [
        _note(voice=voice, pitch=pitch, onset=onset, duration=duration)
        for voice, pitch, onset, duration in (
            (0, 64, Fraction(0), 3 * _EIGHTH), (0, 71, 3 * _EIGHTH, 3 * _EIGHTH),
            (1, 67, _EIGHTH, 3 * _EIGHTH), (1, 60, 5 * _EIGHTH, 3 * _EIGHTH),
        ) if voice < upper_voices
    ]
    complete = chord_coverage_checker(grid=_GRID, fixed=fixed, onsets=_ONSETS, durations=_DURATIONS)
    for stop in range(1, len(_ONSETS) + 1):
        start = _ONSETS[0 if stop == len(_ONSETS) else max(0, stop - 3)]
        release = _ONSETS[stop - 1] + _DURATIONS[stop - 1]
        settled = HarmonicGrid(slots=tuple(slot for slot in _GRID.slots if start < slot.end <= release))
        for first in range(stop):
            for pitches in product((48, 53, 59), repeat=stop - first):
                bass = [_note(voice=2, pitch=pitch, onset=onset, duration=duration)
                        for pitch, onset, duration in zip(
                            pitches, _ONSETS[first:stop], _DURATIONS[first:stop], strict=True)]
                assert complete(first, stop, list(pitches)) == (not score_chord_faults(
                    notes=fixed + bass, grid=settled, metre=_METRE,
                ))
