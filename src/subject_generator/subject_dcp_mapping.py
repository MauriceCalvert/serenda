"""Stage 2 projects frozen subject candidates onto whole-bar DCP frames."""
from fractions import Fraction
from itertools import accumulate

from common.domain import Subject
from counterpoint.pair_export import subject_zones
from counterpoint.subject_search_meterless import UNMETERED_GESTURE, UnmeteredSubject
from counterpoint.subject_search_rhythm import NOTE_COUNTS, QUARTER, QUARTER_COUNTS
from theory.metre import has_half_bar, is_strong_beat_onset, strong_beat_onsets_in_range

CANDIDATE_METRES: tuple[tuple[int, int], ...] = ((2, 8), (4, 16), (2, 4), (3, 4), (4, 4), (6, 8))
MAX_SUBJECT_BARS: int = 2
_ALLOWED_SPANS: frozenset[Fraction] = frozenset(q * QUARTER for q in QUARTER_COUNTS)


def eligible_frames(*, metre: tuple[int, int] | None, bars: int | None,
                    harmonic_rhythm: str, invertible: bool) -> list[tuple[tuple[int, int], int]]:
    """The output frames, optionally narrowed by the operator's metre or bar count."""
    return [(m, b) for m in (CANDIDATE_METRES if metre is None else (metre,))
            for b in (range(1, MAX_SUBJECT_BARS + 1) if bars is None else (bars,))
            if 1 <= b <= MAX_SUBJECT_BARS
            and Fraction(*m) * b in _ALLOWED_SPANS
            and (invertible or m[1] == QUARTER.denominator)
            and (harmonic_rhythm != "half_bar" or has_half_bar(m))
            and strong_beat_onsets_in_range(Fraction(1, m[1]), Fraction(*m) * b, m)]


def fits_frame(durations: tuple[Fraction, ...], *, metre: tuple[int, int], bars: int) -> bool:
    """Require full bars, a strong final attack and no note straddling a barline."""
    if bars not in range(1, MAX_SUBJECT_BARS + 1) or len(durations) not in NOTE_COUNTS:
        return False
    bar = Fraction(*metre)
    ends = tuple(accumulate(durations))
    return (ends[-1] in _ALLOWED_SPANS and ends[-1] == bars * bar
            and is_strong_beat_onset(ends[-2], metre)
            and all(b * bar in ends for b in range(1, bars)))


def mapped_subjects(pool: tuple[UnmeteredSubject, ...], *, metre: tuple[int, int], bars: int,
                    limit: int, seen: set[UnmeteredSubject] | None = None) -> list[Subject]:
    """Freeze compatible candidates in a frame, round-robin over note counts."""
    previous = set() if seen is None else seen
    groups: dict[int, list[UnmeteredSubject]] = {}
    for candidate in pool:
        values = candidate.durations
        if candidate not in previous and fits_frame(values, metre=metre, bars=bars):
            groups.setdefault(len(values), []).append(candidate)
    chosen = [group[i] for i in range(max(map(len, groups.values()), default=0))
              for group in groups.values() if i < len(group)][:limit]
    previous.update(chosen)
    return [_freeze(candidate, metre=metre) for candidate in chosen]


def _freeze(candidate: UnmeteredSubject, *, metre: tuple[int, int]) -> Subject:
    melody = candidate.melody
    return Subject(
        degrees=melody.degrees, pitch_levels=melody.levels, durations=candidate.durations,
        alteration=melody.alterations if any(melody.alterations) else None,
        zones=subject_zones(len(candidate.durations), head_notes=None),
        gesture=UNMETERED_GESTURE, home_key=candidate.key, metre=metre)
