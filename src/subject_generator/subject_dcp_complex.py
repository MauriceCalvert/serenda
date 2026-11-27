"""Fill countersubjects against one frozen subject at a time."""
from collections.abc import Callable, Iterator
from dataclasses import dataclass, replace
from functools import partial

from common.domain import GeneratedSubjectPair, HarmonicSlot, ResolvedBrief, Subject
from common.hashdraw import stream_rng
from counterpoint.cs_build_pairs import constructed_pairs
from counterpoint.cs_build_table import cs_figure_table
from counterpoint.frame import INVERTIBILITY_MODES, VOICE_SUBJECT, SolveFrame
from counterpoint.library import fill_library
from counterpoint.rhythm_draw import close_cap_cells
from counterpoint.subject_search_meterless import search_subjects
from counterpoint.subject_search_rhythm import frozen_window
from subject_generator.subject_dcp_mapping import mapped_subjects

COMPLEX_SUBJECTS_PER_UNIT: int = 12
_COMPLEX_CS_DRAWS_PER_MODE: int = 4
PairDraw = Callable[[], list[GeneratedSubjectPair]]


@dataclass(frozen=True)
class _Fill:
    brief: ResolvedBrief
    slots: tuple[HarmonicSlot, ...]
    ranges: dict[int, tuple[int, int]]
    modes: tuple[str, ...]
    arrival_degrees: frozenset[int]
    restrike_max: int | None
    develop_phrasing: bool
    clean_counterpoint: bool
    clean_exchanges: tuple[int, ...]


def iter_complex_pair_draws(
    *, brief: ResolvedBrief, seed: int, slots: tuple[HarmonicSlot, ...],
    ranges: dict[int, tuple[int, int]], modes: tuple[str, ...], arrival_degrees: frozenset[int],
    restrike_max: int | None, subjects: list[Subject] | None, develop_phrasing: bool = False,
    clean_counterpoint: bool = False, clean_exchanges: tuple[int, ...] = (),
) -> Iterator[tuple[Subject, PairDraw]]:
    """Expose each candidate and its deferred solve so a resume can skip it."""
    if subjects is None:
        pool = search_subjects(key=brief.home_key, opening_degree=brief.opening_degree, seed=seed)
        subjects = mapped_subjects(pool, metre=brief.metre, bars=brief.subject_length_bars,
                                   limit=COMPLEX_SUBJECTS_PER_UNIT, develop_phrasing=develop_phrasing)
    fill = _Fill(brief, slots, ranges, modes, arrival_degrees, restrike_max, develop_phrasing, clean_counterpoint, clean_exchanges)
    for subject in subjects:
        yield subject, partial(_fill_subject, subject=subject, fill=fill)


def _fill_subject(*, subject: Subject, fill: _Fill) -> list[GeneratedSubjectPair]:
    frame = _frozen_frame(subject=subject, fill=fill)
    rng = stream_rng(subject.home_key, subject.degrees[0], repr(subject.pitch_levels),
                     repr(subject.durations), repr(subject.alteration), "cs")
    if not fill.brief.invertible:
        return constructed_pairs(
            subject=subject, frame=frame, draws=_COMPLEX_CS_DRAWS_PER_MODE * len(INVERTIBILITY_MODES),
            arrival_degrees=fill.arrival_degrees, table=cs_figure_table(), rng=rng, restrike_max=fill.restrike_max)
    return fill_library(
        frame_for_mode=lambda mode: replace(frame, invertibility=mode),
        per_mode_limit=_COMPLEX_CS_DRAWS_PER_MODE, rng=rng, modes=fill.modes,
        subject=subject, restrike_max=fill.restrike_max, price_class=True)


def collect_complex_pairs(
    *, brief: ResolvedBrief, seed: int, slots: tuple[HarmonicSlot, ...],
    ranges: dict[int, tuple[int, int]], modes: tuple[str, ...], arrival_degrees: frozenset[int],
    restrike_max: int | None, subjects: list[Subject] | None = None,
) -> list[GeneratedSubjectPair]:
    return [pair for _, draw in iter_complex_pair_draws(
        brief=brief, seed=seed, slots=slots, ranges=ranges, modes=modes,
        arrival_degrees=arrival_degrees, restrike_max=restrike_max, subjects=subjects) for pair in draw()]


def _frozen_frame(*, subject: Subject, fill: _Fill) -> SolveFrame:
    window = frozen_window(subject.durations, metre=fill.brief.metre)
    return SolveFrame(
        metre=fill.brief.metre, window=window, slots=fill.slots, voice_ranges=fill.ranges,
        n_bars=fill.brief.subject_length_bars, develop_countersubject=fill.develop_phrasing,
        clean_counterpoint=fill.clean_counterpoint, clean_exchanges=fill.clean_exchanges,
        voice_max_cells={VOICE_SUBJECT: close_cap_cells(window=window, close=max(subject.durations))})
