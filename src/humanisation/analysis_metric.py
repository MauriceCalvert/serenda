"""Metric analysis: derive the Lerdahl & Jackendoff metric weight, downbeat
and syncopation flags, and the beat subdivision for each note from its bar
position.

The per-metre weight tables are loaded once from
`data/humanisation/metric_weights.yaml`; a missing file yields an empty table
and every note falls back to the default weight.
"""
from pathlib import Path
from typing import Any

import yaml

from humanisation.analysis_context_types import MetricContext, PerfNote

from common.constants import (
    HUMANISATION_CONSECUTIVE_EPSILON_WHOLE,
    HUMANISATION_DEFAULT_METRIC_WEIGHT,
    HUMANISATION_FAST_NOTE_WHOLE,
    HUMANISATION_GRID_EPSILON,
    HUMANISATION_TENSION_DISSONANT,
    _ROOT,
)

_METRIC_WEIGHTS_PATH: Path = _ROOT / "data" / "humanisation" / "metric_weights.yaml"
_SUBDIVISION_LEVELS: tuple[int, ...] = (1, 2, 4, 8, 16)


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
