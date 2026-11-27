"""Strong-beat vertical preferences from two or more realised lines."""
from collections.abc import Sequence
from fractions import Fraction
from itertools import combinations

from common.domain_model_parts import PITCH_CLASSES
from common.ticks import Ticks
from theory.metre import strong_beat_onsets_in_range

Tone = tuple[Ticks | Fraction, Ticks | Fraction, int]
AccentCost = tuple[int, int]
_BASS_FIFTH: int = 7
_THIRDS: frozenset[int] = frozenset({3, 4})
_SIXTHS: frozenset[int] = frozenset({8, 9})
_FAVOURED: frozenset[int] = _THIRDS | _SIXTHS | {0}


def accent_cost(tones: Sequence[Tone], *, metre: tuple[int, int]) -> AccentCost:
    """Fewer unsupported fifths, then more thirds, sixths and octaves."""
    if not tones:
        return 0, 0
    fifths = preferred = 0
    start, stop = min(t[0] for t in tones), max(t[1] for t in tones)
    for onset in strong_beat_onsets_in_range(start, stop, metre):
        pitches = sorted(p for lo, hi, p in tones if lo <= onset < hi)
        if len(pitches) < 2:
            continue
        above_bass = {(p - pitches[0]) % PITCH_CLASSES for p in pitches[1:]}
        fifths += int(_BASS_FIFTH in above_bass and not above_bass & _THIRDS)
        preferred += sum(lo != hi and (hi - lo) % PITCH_CLASSES in _FAVOURED
                         for lo, hi in combinations(pitches, 2))
    return fifths, -preferred
