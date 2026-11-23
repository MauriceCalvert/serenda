"""Seat the given tune and its accompaniment in the bound players' compasses."""

from common.domain import GeneratedSubjectPair
from register.skeleton import key_pos_midi

# The walking line's band when it plays under a tune on top, and over a tune in the bass.
_UNDER_BAND: tuple[int, int] = (41, 61)
_OVER_BAND: tuple[int, int] = (64, 84)
_OCTAVES: range = range(2, 7)


def tune_pitches(*, key: str, base: int, levels: tuple[int, ...] | list[int], alteration: tuple[int, ...] | list[int] | None,
          ) -> list[int]:
    pm = key_pos_midi(key)
    alts = alteration or (0,) * len(levels)
    return [pm(base + pl - levels[0]) + a for pl, a in zip(levels, alts)]


def tune_bases(*, pair: GeneratedSubjectPair, key: str, mean: int, compass: tuple[int, int]) -> tuple[int, ...]:
    """Playable octave seats for the whole tune in register-preference order."""
    seats = []
    for octave in _OCTAVES:
        base = octave * 7 + pair.subject_degrees[0] - 1
        pitches = tune_pitches(key=key, base=base, levels=pair.subject_pitch_levels, alteration=pair.subject_alteration)
        if all(compass[0] <= pitch <= compass[1] for pitch in pitches):
            seats.append((abs(sum(pitches) / len(pitches) - mean), base))
    assert seats, f"The given tune has no whole-octave seat in {compass} in {key}."
    return tuple(base for _, base in sorted(seats))


def tune_base(*, pair: GeneratedSubjectPair, key: str, mean: int, compass: tuple[int, int]) -> int:
    """Seat a plain tune in its preferred playable octave."""
    return tune_bases(pair=pair, key=key, mean=mean, compass=compass)[0]


def walk_band(*, over: int | None, compass: tuple[int, int]) -> tuple[int, int]:
    preferred = _UNDER_BAND if over is None else _OVER_BAND
    width = min(preferred[1] - preferred[0], compass[1] - compass[0])
    low = max(compass[0], min(preferred[0], compass[1] - width))
    return low, low + width


