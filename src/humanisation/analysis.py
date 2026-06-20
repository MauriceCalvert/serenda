"""Analysis layer: derive per-note context for the timing, dynamics, and
articulation models.

Five independent analyses run over the note stream and are zipped into one
NoteContext per note:

  metric    — Lerdahl & Jackendoff metric weight from the bar position
  melodic   — interval / leap / contour, per voice
  harmonic  — vertical tension, resolution, prepared dissonance
  phrase    — position within a phrase and distance to its peak
  voice     — melody / thematic role and relative activity

The metric, melodic, and harmonic analyses are ports of the andante
engine and read only the notes. The phrase and voice analyses replace
andante's lyric-string heuristics with structure supplied by the caller
(phrase spans and thematic spans derived from the FormalPlan), so the
layer stays independent of Sérenda's domain types (A006).
"""
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from common.constants import (
    HUMANISATION_CONSECUTIVE_EPSILON_WHOLE,
    HUMANISATION_DEFAULT_METRIC_WEIGHT,
    HUMANISATION_FAST_NOTE_WHOLE,
    HUMANISATION_GRID_EPSILON,
    HUMANISATION_INTERVAL_TENSION,
    HUMANISATION_PREPARATION_WINDOW_WHOLE,
    HUMANISATION_STEP_SEMITONES,
    HUMANISATION_TENSION_AUDIBLE,
    HUMANISATION_TENSION_DISSONANT,
    HUMANISATION_UNKNOWN_INTERVAL_TENSION,
    _ROOT,
)

_METRIC_WEIGHTS_PATH: Path = _ROOT / "data" / "humanisation" / "metric_weights.yaml"
_SUBDIVISION_LEVELS: tuple[int, ...] = (1, 2, 4, 8, 16)


# ---------------------------------------------------------------------------
# Internal note representation and structural inputs
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class PerfNote:
    """A note as the performance layer sees it: times in whole-note units
    (float), an explicit velocity, and the thematic flag resolved by the
    caller. Distinct from the immutable composition `Note`."""

    index: int        # position in the original stream (stable identity)
    pitch: int
    onset: float      # whole-note units
    duration: float   # whole-note units
    voice: int
    velocity: int
    is_thematic: bool


@dataclass(frozen=True)
class PhraseSpan:
    """A half-open time span [start, end) in whole-note units that the
    caller designates as one phrase. `is_cadential` marks spans whose end
    is a cadence (a real breath / ritardando point)."""

    start: float
    end: float
    is_cadential: bool


@dataclass(frozen=True)
class PhraseContext:
    phrase_id: int
    position_in_phrase: float  # 0.0 start .. 1.0 end
    distance_to_peak: float    # signed; negative = before the peak
    is_phrase_boundary: bool
    boundary_type: str         # 'cadence' | 'breath' | 'none'


@dataclass(frozen=True)
class MetricContext:
    metric_weight: float
    is_downbeat: bool
    is_syncopation: bool
    beat_subdivision: int      # 1, 2, 4, 8, 16
    bar_position: float        # 0.0 .. 1.0 within the bar


@dataclass(frozen=True)
class HarmonicContext:
    tension: float             # 0.0 consonant .. 1.0 harsh
    is_resolution: bool
    is_prepared_dissonance: bool
    interval_class: int


@dataclass(frozen=True)
class MelodicContext:
    interval_from_previous: int
    is_leap: bool
    is_peak: bool
    is_trough: bool
    contour_direction: int     # -1, 0, +1


@dataclass(frozen=True)
class VoiceContext:
    is_melody: bool
    is_thematic: bool
    activity_ratio: float
    voice_id: int


@dataclass(frozen=True)
class NoteContext:
    phrase: PhraseContext
    metric: MetricContext
    harmonic: HarmonicContext
    melodic: MelodicContext
    voice: VoiceContext


# ---------------------------------------------------------------------------
# Declarative additive flag contributions (A1-style rule application for the
# humanisation models, v1.6 Phase A2). The additive flag models — agogic
# timing, dynamic voice balance, the flag arms of harmonic tension — share
# this one applicator instead of each hand-rolling an `if cond: total += k`
# chain (A001/A007). NOT used for the non-commutative articulation gate
# chain or the continuous curve models (rubato, envelope, motor, contour,
# metric): those are order-dependent or scalar formulas, not flag sums.
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class FlagContribution:
    """One additive contribution to a humanisation offset: when `applies`
    holds for a note's context, `amount` is added. The amount stays
    addressable by the single intensity dial, which scales the summed
    offset once, downstream — the rewrite does not move where intensity
    applies."""
    applies: Callable[["NoteContext"], bool]
    amount: float


def sum_flag_contributions(
    ctx: "NoteContext",
    rules: tuple[FlagContribution, ...],
) -> float:
    """Add every contribution whose predicate holds for `ctx`. Pure
    addition — order-independent — so the rule tuple's order never changes
    the result. Evaluated left-to-right over the firing rules, matching the
    `if`-chain it replaces byte-for-byte."""
    return sum(rule.amount for rule in rules if rule.applies(ctx=ctx))


# ---------------------------------------------------------------------------
# Phrase helpers (callers without a plan can build spans by bar grouping)
# ---------------------------------------------------------------------------


def phrases_by_bar(
    total_whole: float,
    bar_whole: float,
    bars_per_phrase: int,
) -> list[PhraseSpan]:
    """Uniform phrase spans of `bars_per_phrase` bars across the piece, the
    last span absorbing any remainder. The final span is marked cadential.
    Used by callers (the lab, tests) that lack a FormalPlan."""
    assert bar_whole > 0.0 and bars_per_phrase >= 1 and total_whole > 0.0, (
        f"phrases_by_bar needs positive sizes: total={total_whole}, "
        f"bar={bar_whole}, bars_per_phrase={bars_per_phrase}"
    )
    step: float = bar_whole * bars_per_phrase
    spans: list[PhraseSpan] = []
    start: float = 0.0
    while start < total_whole - HUMANISATION_GRID_EPSILON:
        end: float = min(start + step, total_whole)
        spans.append(PhraseSpan(start=start, end=end, is_cadential=False))
        start = end
    if not spans:
        return [PhraseSpan(start=0.0, end=total_whole, is_cadential=True)]
    last: PhraseSpan = spans[-1]
    spans[-1] = PhraseSpan(start=last.start, end=last.end, is_cadential=True)
    return spans


def _phrase_of(onset: float, spans: list[PhraseSpan]) -> int:
    """Index of the span containing `onset`; clamps to the first/last span
    for notes that fall before or after the covered range."""
    for i, span in enumerate(spans):
        if span.start - HUMANISATION_GRID_EPSILON <= onset < span.end:
            return i
    if onset < spans[0].start:
        return 0
    return len(spans) - 1


def analyze_phrases(
    notes: list[PerfNote],
    spans: list[PhraseSpan],
) -> list[PhraseContext]:
    assert spans, "analyze_phrases requires at least one phrase span"

    # Melodic peak (highest melody pitch; any-voice fallback) per phrase,
    # and the latest onset per phrase (its boundary note).
    peak_onset: dict[int, float] = {}
    peak_pitch: dict[int, int] = {}
    last_onset: dict[int, float] = {}
    note_phrase: list[int] = [_phrase_of(n.onset, spans) for n in notes]

    for n, pid in zip(notes, note_phrase):
        prefer_melody: bool = n.voice == 0
        have: bool = pid in peak_pitch
        # Prefer a melody-voice peak; otherwise take the highest of anything.
        better: bool = (not have) or (n.pitch > peak_pitch[pid])
        if prefer_melody and better:
            peak_pitch[pid] = n.pitch
            peak_onset[pid] = n.onset
        elif (not have) and better:
            peak_pitch[pid] = n.pitch
            peak_onset[pid] = n.onset
        last_onset[pid] = max(last_onset.get(pid, n.onset), n.onset)

    contexts: list[PhraseContext] = []
    for n, pid in zip(notes, note_phrase):
        span: PhraseSpan = spans[pid]
        length: float = max(span.end - span.start, HUMANISATION_GRID_EPSILON)
        position: float = min(max((n.onset - span.start) / length, 0.0), 1.0)
        distance: float = (n.onset - peak_onset.get(pid, span.start)) / length
        is_boundary: bool = abs(n.onset - last_onset.get(pid, span.end)) < \
            HUMANISATION_CONSECUTIVE_EPSILON_WHOLE
        boundary_type: str = "none"
        if is_boundary:
            boundary_type = "cadence" if span.is_cadential else "breath"
        contexts.append(PhraseContext(
            phrase_id=pid,
            position_in_phrase=position,
            distance_to_peak=distance,
            is_phrase_boundary=is_boundary,
            boundary_type=boundary_type,
        ))
    return contexts


# ---------------------------------------------------------------------------
# Metric analysis
# ---------------------------------------------------------------------------


def _load_metric_weights() -> dict[str, Any]:
    if not _METRIC_WEIGHTS_PATH.exists():
        return {}
    with open(_METRIC_WEIGHTS_PATH, "r", encoding="utf-8") as handle:
        loaded: Any = yaml.safe_load(handle)
    assert loaded is None or isinstance(loaded, dict), (
        f"{_METRIC_WEIGHTS_PATH}: expected a mapping, got "
        f"{type(loaded).__name__}"
    )
    return loaded or {}


def _metric_weight(beat_pos: float, metre: str, table: dict[str, Any],
                   bar_whole: float) -> float:
    metre_data: dict[str, Any] = table.get(metre, {})
    beats: dict[Any, Any] = metre_data.get("beats", {})
    subdivisions: dict[Any, Any] = metre_data.get("subdivisions", {})
    for pos_key, weight in beats.items():
        if abs(beat_pos - float(pos_key)) < HUMANISATION_GRID_EPSILON:
            return float(weight)
    for subdiv_key, weight in subdivisions.items():
        subdiv: float = float(subdiv_key)
        if subdiv <= 0.0:
            continue
        remainder: float = beat_pos % subdiv
        on_grid: bool = (
            remainder < HUMANISATION_GRID_EPSILON
            or abs(remainder - subdiv) < HUMANISATION_GRID_EPSILON
        )
        if on_grid:
            return float(weight)
    return HUMANISATION_DEFAULT_METRIC_WEIGHT


def _beat_subdivision(beat_pos: float, bar_whole: float) -> int:
    for level in _SUBDIVISION_LEVELS:
        grid: float = bar_whole / level
        remainder: float = beat_pos % grid
        on_grid: bool = (
            remainder < HUMANISATION_GRID_EPSILON
            or abs(remainder - grid) < HUMANISATION_GRID_EPSILON
        )
        if on_grid:
            return level
    return _SUBDIVISION_LEVELS[-1]


def _is_syncopation(beat_pos: float, weight: float, duration: float,
                    bar_whole: float) -> bool:
    # A weak-beat note longer than an eighth, or any off-beat note that
    # sustains across the next downbeat, reads as syncopation.
    if weight < HUMANISATION_TENSION_DISSONANT and \
            duration > HUMANISATION_FAST_NOTE_WHOLE:
        return True
    if beat_pos > HUMANISATION_CONSECUTIVE_EPSILON_WHOLE and \
            duration > (bar_whole - beat_pos):
        return True
    return False


def analyze_metric(notes: list[PerfNote], metre: str,
                   bar_whole: float) -> list[MetricContext]:
    table: dict[str, Any] = _load_metric_weights()
    contexts: list[MetricContext] = []
    for n in notes:
        beat_pos: float = n.onset % bar_whole
        weight: float = _metric_weight(beat_pos, metre, table, bar_whole)
        contexts.append(MetricContext(
            metric_weight=weight,
            is_downbeat=beat_pos < HUMANISATION_CONSECUTIVE_EPSILON_WHOLE,
            is_syncopation=_is_syncopation(
                beat_pos, weight, n.duration, bar_whole),
            beat_subdivision=_beat_subdivision(beat_pos, bar_whole),
            bar_position=beat_pos / bar_whole,
        ))
    return contexts


# ---------------------------------------------------------------------------
# Melodic analysis (per voice)
# ---------------------------------------------------------------------------


def analyze_melodic(notes: list[PerfNote]) -> list[MelodicContext]:
    by_voice: dict[int, list[PerfNote]] = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n)
    for voice_notes in by_voice.values():
        voice_notes.sort(key=lambda n: n.onset)

    contexts: dict[int, MelodicContext] = {}
    for voice_notes in by_voice.values():
        for i, note in enumerate(voice_notes):
            prev: PerfNote | None = voice_notes[i - 1] if i > 0 else None
            nxt: PerfNote | None = (
                voice_notes[i + 1] if i + 1 < len(voice_notes) else None
            )
            interval: int = (note.pitch - prev.pitch) if prev else 0
            is_peak: bool = False
            is_trough: bool = False
            if prev is not None and nxt is not None:
                is_peak = note.pitch > prev.pitch and note.pitch > nxt.pitch
                is_trough = note.pitch < prev.pitch and note.pitch < nxt.pitch
            elif prev is not None:
                is_peak = note.pitch > prev.pitch
                is_trough = note.pitch < prev.pitch
            direction: int = (interval > 0) - (interval < 0)
            contexts[note.index] = MelodicContext(
                interval_from_previous=interval,
                is_leap=abs(interval) > HUMANISATION_STEP_SEMITONES,
                is_peak=is_peak,
                is_trough=is_trough,
                contour_direction=direction,
            )
    return [contexts[n.index] for n in notes]


# ---------------------------------------------------------------------------
# Harmonic analysis (vertical)
# ---------------------------------------------------------------------------


def _slice_tension(slice_notes: list[PerfNote]) -> dict[int, tuple[float, int]]:
    if len(slice_notes) < 2:
        return {n.index: (0.0, 0) for n in slice_notes}
    ordered: list[PerfNote] = sorted(slice_notes, key=lambda n: n.voice)
    result: dict[int, tuple[float, int]] = {}
    for i, note in enumerate(ordered):
        max_tension: float = 0.0
        worst_interval: int = 0
        for j, other in enumerate(ordered):
            if i == j:
                continue
            interval: int = abs(note.pitch - other.pitch) % 12
            tension: float = HUMANISATION_INTERVAL_TENSION.get(
                interval, HUMANISATION_UNKNOWN_INTERVAL_TENSION)
            if tension > max_tension:
                max_tension = tension
                worst_interval = interval
        result[note.index] = (max_tension, worst_interval)
    return result


def _is_resolution(note: PerfNote, tension: float, notes: list[PerfNote],
                   tensions: dict[int, float]) -> bool:
    if tension > HUMANISATION_TENSION_AUDIBLE:
        return False
    prev: PerfNote | None = None
    for other in notes:
        if other.voice != note.voice or other.onset >= note.onset:
            continue
        if prev is None or other.onset > prev.onset:
            prev = other
    if prev is None:
        return False
    return tensions.get(prev.index, 0.0) > HUMANISATION_TENSION_DISSONANT


def _is_prepared(note: PerfNote, tension: float,
                 notes: list[PerfNote]) -> bool:
    if tension < HUMANISATION_TENSION_DISSONANT:
        return False
    for other in notes:
        crosses_voice: bool = other.voice != note.voice
        in_window: bool = (
            other.onset < note.onset
            and note.onset - other.onset < HUMANISATION_PREPARATION_WINDOW_WHOLE
        )
        if crosses_voice and in_window and other.pitch % 12 == note.pitch % 12:
            return True
    return False


def analyze_harmonic(notes: list[PerfNote]) -> list[HarmonicContext]:
    slices: dict[int, list[PerfNote]] = {}
    for n in notes:
        key: int = round(n.onset * 1_000_000)
        slices.setdefault(key, []).append(n)

    tensions: dict[int, float] = {}
    intervals: dict[int, int] = {}
    for slice_notes in slices.values():
        for idx, (tension, interval) in _slice_tension(slice_notes).items():
            tensions[idx] = tension
            intervals[idx] = interval

    contexts: list[HarmonicContext] = []
    for n in notes:
        tension: float = tensions.get(n.index, 0.0)
        contexts.append(HarmonicContext(
            tension=tension,
            is_resolution=_is_resolution(n, tension, notes, tensions),
            is_prepared_dissonance=_is_prepared(n, tension, notes),
            interval_class=intervals.get(n.index, 0),
        ))
    return contexts


# ---------------------------------------------------------------------------
# Voice analysis
# ---------------------------------------------------------------------------


def analyze_voice(notes: list[PerfNote]) -> list[VoiceContext]:
    counts: dict[int, int] = {}
    for n in notes:
        counts[n.voice] = counts.get(n.voice, 0) + 1
    busiest: int = max(counts.values()) if counts else 1
    return [
        VoiceContext(
            is_melody=n.voice == 0,
            is_thematic=n.is_thematic,
            activity_ratio=counts.get(n.voice, 0) / busiest,
            voice_id=n.voice,
        )
        for n in notes
    ]


# ---------------------------------------------------------------------------
# Combined build
# ---------------------------------------------------------------------------


def build_contexts(
    notes: list[PerfNote],
    metre: str,
    bar_whole: float,
    spans: list[PhraseSpan],
) -> list[NoteContext]:
    phrase: list[PhraseContext] = analyze_phrases(notes, spans)
    metric: list[MetricContext] = analyze_metric(notes, metre, bar_whole)
    melodic: list[MelodicContext] = analyze_melodic(notes)
    harmonic: list[HarmonicContext] = analyze_harmonic(notes)
    voice: list[VoiceContext] = analyze_voice(notes)
    return [
        NoteContext(
            phrase=phrase[i],
            metric=metric[i],
            harmonic=harmonic[i],
            melodic=melodic[i],
            voice=voice[i],
        )
        for i in range(len(notes))
    ]
