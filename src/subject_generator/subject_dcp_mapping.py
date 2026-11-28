"""Stage 2 projects frozen subject candidates onto whole-bar DCP frames."""
from collections.abc import Callable
from fractions import Fraction
from itertools import accumulate

from common.domain import Subject
from counterpoint.pair_export import subject_zones
from counterpoint.subject_bar_density import rhythm_has_no_single_note_bars
from counterpoint.subject_search_meterless import UNMETERED_GESTURE, UnmeteredSubject
from counterpoint.subject_search_rhythm import NOTE_COUNTS, QUARTER, QUARTER_COUNTS, SUBJECT_NOTE_UNIT
from theory.metre import beat_length, has_half_bar, is_strong_beat_onset, strong_beat_onsets_in_range
from theory.metre_beats import is_beat_onset

CANDIDATE_METRES: tuple[tuple[int, int], ...] = ((2, 2), (3, 2), (3, 4), (4, 4), (6, 8), (12, 8))
MAX_SUBJECT_BARS: int = 2
_ALLOWED_SPANS: frozenset[Fraction] = frozenset(q * QUARTER for q in QUARTER_COUNTS)


def eligible_frames(*, metre: tuple[int, int] | None, bars: int | None,
                    harmonic_rhythm: str, invertible: bool,
                    develop_phrasing: bool = True) -> list[tuple[tuple[int, int], int]]:
    """The output frames, optionally narrowed by the operator's metre or bar count."""
    return [(m, b) for m in (CANDIDATE_METRES if metre is None else (metre,))
            for b in (range(1, MAX_SUBJECT_BARS + 1) if bars is None else (bars,))
            if m in CANDIDATE_METRES and 1 <= b <= MAX_SUBJECT_BARS
            and Fraction(*m) * b in _ALLOWED_SPANS
            and (invertible or m[1] == QUARTER.denominator)
            and (harmonic_rhythm != "half_bar" or has_half_bar(m))
            and _has_closing_beat(m, b, develop_phrasing)]


def _has_closing_beat(metre: tuple[int, int], bars: int, develop_phrasing: bool) -> bool:
    end = Fraction(*metre) * bars
    if develop_phrasing:
        return beat_length(metre=metre) < end
    return bool(strong_beat_onsets_in_range(Fraction(1, metre[1]), end, metre))


def _closing_onset(onset: Fraction, metre: tuple[int, int], bars: int, develop_phrasing: bool) -> bool:
    if is_strong_beat_onset(onset, metre):
        return True
    if not develop_phrasing or not is_beat_onset(onset=onset, metre=metre):
        return False
    bar = Fraction(*metre)
    return onset > strong_beat_onsets_in_range((bars - 1) * bar, bars * bar, metre)[-1]


def fits_frame(durations: tuple[Fraction, ...], *, metre: tuple[int, int], bars: int,
               develop_phrasing: bool = True) -> bool:
    """Require an aligned arrival, movement in every bar, and no split note."""
    if (metre not in CANDIDATE_METRES or bars not in range(1, MAX_SUBJECT_BARS + 1)
            or len(durations) < NOTE_COUNTS.start or min(durations) < SUBJECT_NOTE_UNIT):
        return False
    bar = Fraction(*metre)
    ends = tuple(accumulate(durations))
    return (ends[-1] in _ALLOWED_SPANS and ends[-1] == bars * bar
            and _closing_onset(ends[-2], metre, bars, develop_phrasing)
            and all(b * bar in ends for b in range(1, bars))
            and rhythm_has_no_single_note_bars(durations, bar=bar))


def mapped_subjects(pool: tuple[UnmeteredSubject, ...], *, metre: tuple[int, int], bars: int,
                    limit: int, seen: set[UnmeteredSubject] | None = None,
                    develop_phrasing: bool = True,
                    select: Callable[[Subject], bool] | None = None) -> list[Subject]:
    """Freeze compatible candidates in a frame, round-robin over note counts."""
    previous = set() if seen is None else seen
    groups: dict[int, dict[Fraction | None, list[UnmeteredSubject]]] = {}
    for candidate in pool:
        values = candidate.durations
        if candidate not in previous and fits_frame(
                values, metre=metre, bars=bars, develop_phrasing=develop_phrasing):
            if select is not None and not select(_freeze(candidate, metre=metre)):
                continue
            close = values[-1] if develop_phrasing else None
            groups.setdefault(len(values), {}).setdefault(close, []).append(candidate)
    chosen = _across_groups([_across_groups(list(by_close.values()))
                             for by_close in groups.values()])[:limit]
    previous.update(chosen)
    return [_freeze(candidate, metre=metre) for candidate in chosen]


def _across_groups(groups: list[list[UnmeteredSubject]]) -> list[UnmeteredSubject]:
    return [group[i] for i in range(max(map(len, groups), default=0))
            for group in groups if i < len(group)]


def _freeze(candidate: UnmeteredSubject, *, metre: tuple[int, int]) -> Subject:
    melody = candidate.melody
    return Subject(
        degrees=melody.degrees, pitch_levels=melody.levels, durations=candidate.durations,
        alteration=melody.alterations if any(melody.alterations) else None,
        zones=subject_zones(len(candidate.durations), head_notes=candidate.head_notes,
                            spin_notes=candidate.spin_notes),
        gesture=UNMETERED_GESTURE, home_key=candidate.key, metre=metre)
