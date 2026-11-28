"""Generate and certify the requested capabilities of a frozen subject."""
from collections.abc import Iterator
from dataclasses import dataclass, replace
from fractions import Fraction
from functools import partial
from itertools import product
from pathlib import Path

from common.domain import GeneratedSubjectPair, ResolvedBrief, Subject
from counterpoint.solve_layered import FrozenVoice
from counterpoint.subject_bar_density import rhythm_has_no_single_note_bars
from subject_generator.subject_dcp_clean_audition import prepare_clean_pair
from subject_generator.subject_dcp_bridge import layer_cs2_on_survivor, sweep_pair_draws
from subject_generator.subject_dcp_complex import PairDraw
from subject_generator.subject_dcp_filter_report import COUNTERSUBJECT_NOTE_COUNT, CS2_PITCH_VARIETY, PAIR_BAR_DENSITY, PAIR_CERTIFICATION, PAIR_DIATONIC
from subject_generator.subject_dcp_filters import CLEAN_COUNTERPOINT, DEVICES, layer_distances, matches, needs_cs, pair_filter_results, required_clean_exchanges, required_intervals
from subject_generator.subject_dcp_strict_result import strict_result
from subject_generator.subject_dcp_pitch_variety import MIN_COUNTERSUBJECT_NOTES, varied_pitches
from subject_generator.subject_dcp_search import DcpSubjectResult, evaluate_pair
from subject_generator.subject_dcp_subject_progress import run_subject_draws
from theory.metre import bar_length

_LAYER_DRAWS: int = 4


@dataclass(frozen=True)
class _Search:
    brief: ResolvedBrief
    seed: int
    restrike_max: int | None
    skeleton: list[str]
    filters: dict[str, int]
    develop_phrasing: bool


def _layer(pair: GeneratedSubjectPair, search: _Search) -> Iterator[GeneratedSubjectPair]:
    subject = FrozenVoice(list(pair.subject_degrees), list(pair.subject_durations),
                          list(pair.subject_pitch_levels), pair.subject_alteration)
    cs1 = FrozenVoice(list(pair.cs1_degrees), list(pair.cs1_durations),
                      list(pair.cs1_pitch_levels), pair.cs1_alteration)
    brief = replace(search.brief, voice_count=3, thematic_voices=3)
    for distances in product(layer_distances(search.filters), repeat=2):
        yield from layer_cs2_on_survivor(
            brief=brief, subject=subject, cs1=cs1, skeleton=search.skeleton,
            distances=distances, seed=search.seed, limit=_LAYER_DRAWS,
            restrike_max=search.restrike_max, price_shadow=True, develop_phrasing=search.develop_phrasing)


def _can_layer(pair: GeneratedSubjectPair, search: _Search, required: set[int]) -> bool:
    intervals = set(pair.invertible_at)
    if not required <= intervals:
        return False
    result = evaluate_pair(pair=pair, brief=search.brief, seed=search.seed,
                           restrike_max=search.restrike_max, fresh=True)
    return result is not None and matches(
        pair=result.pair, filters={k: v for k, v in search.filters.items() if k != "nooctave"},
        intervals=intervals)


def _qualifying_pairs(draw: PairDraw, search: _Search) -> list[GeneratedSubjectPair]:
    pairs = [pair for pair in draw() if varied_pitches(degrees=pair.cs1_degrees,
                                             key=pair.home_key, alterations=pair.cs1_alteration)]
    if not search.filters.get("cs2"):
        return pairs
    required = required_intervals(search.filters)
    return [triple for pair in pairs if _can_layer(pair, search, required)
            for triple in _layer(pair, search)]


def _screened(pair: GeneratedSubjectPair, *, search: _Search, bar: Fraction, checks: dict[str, bool]) -> bool:
    """The cheap checks made before certification, each recorded in *checks*: no single-note bar, no accidental,
    and the second countersubject's pitch variety. False stops at the first one that fails."""
    checks[COUNTERSUBJECT_NOTE_COUNT] = all(len(line) >= MIN_COUNTERSUBJECT_NOTES for line in
                                          (pair.cs1_durations, pair.cs2_durations) if line is not None)
    if not checks[COUNTERSUBJECT_NOTE_COUNT]:
        return False
    checks[PAIR_BAR_DENSITY] = all(rhythm_has_no_single_note_bars(line, bar=bar) for line in
                                   (pair.subject_durations, pair.cs1_durations, pair.cs2_durations or ()))
    if not checks[PAIR_BAR_DENSITY]:
        return False
    checks[PAIR_DIATONIC] = not any(any(line or ()) for line in (
        pair.subject_alteration, pair.cs1_alteration, pair.cs2_alteration))
    if not checks[PAIR_DIATONIC] or not search.filters.get("cs2"):
        return checks[PAIR_DIATONIC]
    checks[CS2_PITCH_VARIETY] = pair.cs2_degrees is not None and varied_pitches(
        degrees=pair.cs2_degrees, key=pair.home_key, alterations=pair.cs2_alteration)
    return checks[CS2_PITCH_VARIETY]


def _device_count(pair: GeneratedSubjectPair, search: _Search) -> int:
    """The DISTINCT devices the pair certifies: its clean device sections, judged by the same audition that
    renders them (subject_dcp_clean_audition), so a counted device is one that sounds."""
    audition = prepare_clean_pair(pair=pair, brief=search.brief, device=None)
    return 0 if audition is None else len(audition.devices)


def _accept(pairs: list[GeneratedSubjectPair], *, start: int, search: _Search,
            diagnostics: list[dict[str, bool]]) -> list[DcpSubjectResult]:
    accepted: list[DcpSubjectResult] = []
    bar = bar_length(metre=search.brief.metre)
    for ordinal, pair in enumerate(pairs, start=start):
        checks: dict[str, bool] = {}
        diagnostics.append(checks)
        if not _screened(pair, search=search, bar=bar, checks=checks):
            continue
        result = evaluate_pair(pair=pair, brief=search.brief, seed=search.seed,
                               restrike_max=search.restrike_max, fresh=True)
        checks[PAIR_CERTIFICATION] = result is not None
        if result is None:
            continue
        if search.filters.get(CLEAN_COUNTERPOINT):
            result = strict_result(result)
            checks[CLEAN_COUNTERPOINT] = result is not None
            if result is None:
                continue
        intervals = set(result.pair.invertible_at)
        for profile in (result.triple_profiles or {}).values():
            intervals.intersection_update(profile.distances)
        checks.update(pair_filter_results(pair=result.pair, filters=search.filters, intervals=intervals,
                                          double_intervals=set(result.pair.invertible_at)))
        devices = _device_count(result.pair, search) if all(checks.values()) else 0
        if search.filters.get(DEVICES) and all(checks.values()):
            checks[DEVICES] = devices >= search.filters[DEVICES]
        if all(checks.values()):
            accepted.append(replace(result, ordinal=ordinal, skeleton=tuple(search.skeleton), devices=devices))
    return accepted


def _solo() -> list[GeneratedSubjectPair]:
    return []


def search_filtered(*, brief: ResolvedBrief, seed: int, restrike_max: int | None,
                    skeleton: list[str] | None, subjects: list[Subject], path: Path, tempo: int,
                    develop_phrasing: bool, filters: dict[str, int]) -> tuple[int, list[DcpSubjectResult]]:
    if not needs_cs(filters):
        pairs, _ = run_subject_draws(draws=((subject, _solo) for subject in subjects), path=path,
                                     brief=brief, seed=seed, tempo=tempo, accept=_solo_accept, solo=True)
        return pairs, []
    draws, harmonies = sweep_pair_draws(brief=brief, seed=seed, restrike_max=restrike_max,
        harmonic_slots=skeleton, subjects=subjects, develop_phrasing=develop_phrasing,
        clean_counterpoint=bool(filters.get(CLEAN_COUNTERPOINT)), clean_exchanges=required_clean_exchanges(filters))
    search = _Search(brief, seed, restrike_max, harmonies, filters, develop_phrasing)
    pairs, _ = run_subject_draws(draws=((s, partial(_qualifying_pairs, d, search)) for s, d in draws),
        path=path, brief=brief, seed=seed, tempo=tempo, accept=partial(_accept, search=search), diagnose=True)
    return pairs, []


def _solo_accept(pairs: list[GeneratedSubjectPair], *, start: int) -> list[DcpSubjectResult]:
    return []
