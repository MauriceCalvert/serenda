"""Metric analysis: derive the Lerdahl & Jackendoff metric weight, downbeat
and syncopation flags, and the beat subdivision for each note from its bar
position.

The per-metre weight tables are loaded once from
`data/humanisation/metric_weights.yaml`. A metre with no row there, and a missing
or empty table, are both REFUSED (#0477): they used to yield an empty row that
matched no beat and no subdivision, so EVERY note -- downbeats included -- took the
off-grid default weight and the performance pass had no metric hierarchy at all.
That is a degrading fallback (L021/L030) in the one sanctioned non-deterministic
pass, and a silent one: a hornpipe performed without a metre just "sounds a bit
flat". The off-grid default itself stays -- a note on no named grid is a real
weight, not a missing one.

Every weight in the table lies on the scale's own [0, 1] (the file's header: "1.0 = strongest beat,
0.0 = weakest"), refused otherwise at the row read: the articulation gate multiplies by
``1 - metric_articulation * (1 - weight)``, so a weight above 1 lengthens a note past its gate and one
below 0 can drive the gate to zero (2026-09-29, the consort render's length shaping reads the weight).

Each note also carries the MEAN weight over its own written grid in the bar (`MetricContext.
grid_mean_weight`): the reference the consort render plays a label's fill at, so the fill keeps its
mean over a bar of such notes (`articulation.gate_shaping`; render_mix.md section 5.1).
"""
import math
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
# The weight scale's ends (the table's header: 1.0 = strongest beat, 0.0 = weakest).
_WEIGHT_MIN: float = 0.0
_WEIGHT_MAX: float = 1.0


# ---------------------------------------------------------------------------
# Metric analysis
# ---------------------------------------------------------------------------


def _load_metric_weights() -> dict[str, Any]:
    assert _METRIC_WEIGHTS_PATH.exists(), (
        f"the metric-weight table {_METRIC_WEIGHTS_PATH} is missing; without it the "
        f"humanisation pass has no metric hierarchy for any metre and would perform "
        f"every piece flat (L021) -- restore the file, never render without it"
    )
    with open(_METRIC_WEIGHTS_PATH, "r", encoding="utf-8") as handle:
        loaded: Any = yaml.safe_load(handle)
    assert isinstance(loaded, dict) and loaded, (
        f"{_METRIC_WEIGHTS_PATH}: expected a non-empty mapping of metre -> weight row, got "
        f"{type(loaded).__name__}"
    )
    return loaded


def _metre_row(*, metre: str, table: dict[str, Any], bar_whole: float) -> dict[str, Any]:
    """This metre's weight row, or a REFUSAL naming the row to author (#0477).

    `bar_duration` is cross-checked against the caller's own bar length: a row authored
    for the wrong bar puts every beat position off its grid, which the old
    `table.get(metre, {})` would have absorbed silently into the default weight."""
    row: Any = table.get(metre)
    assert isinstance(row, dict) and isinstance(row.get("beats"), dict) and row["beats"], (
        f"no metric-weight row for metre {metre!r} in {_METRIC_WEIGHTS_PATH} "
        f"(rows: {sorted(table)}). Author one -- the Lerdahl & Jackendoff beat hierarchy "
        f"for this metre, as the 9/8 row followed 12/8's -- rather than humanising every "
        f"note of it, downbeats included, at the flat off-grid default"
    )
    subdivisions: Any = row.get("subdivisions", {})
    assert isinstance(subdivisions, dict), (
        f"{_METRIC_WEIGHTS_PATH} row {metre!r}: subdivisions must be a mapping of grid -> weight, got "
        f"{subdivisions!r}")
    weights: list[Any] = [*row["beats"].values(), *subdivisions.values()]
    assert all(isinstance(w, (int, float)) and not isinstance(w, bool) and _WEIGHT_MIN <= w <= _WEIGHT_MAX
               for w in weights), (
        f"{_METRIC_WEIGHTS_PATH} row {metre!r}: every weight must be a number in [{_WEIGHT_MIN}, {_WEIGHT_MAX}] "
        f"(1.0 = strongest beat, 0.0 = weakest), got {weights}; a weight off that scale lengthens a note past "
        f"its gate or drives the gate to zero -- fix the row")
    declared: Any = row.get("bar_duration")
    assert isinstance(declared, (int, float)) and not isinstance(declared, bool) and (
        abs(float(declared) - bar_whole) < HUMANISATION_GRID_EPSILON), (
        f"{_METRIC_WEIGHTS_PATH} row {metre!r}: bar_duration {declared!r} is not this "
        f"metre's bar length {bar_whole} in whole notes; every beat position in the row "
        f"would miss its grid and take the default weight"
    )
    return row


def _metric_weight(beat_pos: float, row: dict[str, Any]) -> float:
    beats: dict[Any, Any] = row.get("beats", {})
    subdivisions: dict[Any, Any] = row.get("subdivisions", {})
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


def _grid_mean_weight(beat_pos: float, duration: float, bar_whole: float, row: dict[str, Any]) -> float:
    """The mean weight over the note's own written grid in its bar: the positions beat_pos + k x duration
    (k any integer) that lie inside the bar. A note as long as the bar, or longer, is its own grid."""
    assert duration > 0.0, f"a note of duration {duration} has no grid; the analysis reads written notes"
    phase: float = beat_pos % duration
    count: int = math.ceil((bar_whole - HUMANISATION_GRID_EPSILON - phase) / duration)
    assert count >= 1, f"no grid position inside the bar for a note at {beat_pos} of {bar_whole}"
    return sum(_metric_weight(phase + k * duration, row) for k in range(count)) / count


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
    row: dict[str, Any] = _metre_row(
        metre=metre, table=_load_metric_weights(), bar_whole=bar_whole)
    contexts: list[MetricContext] = []
    for n in notes:
        beat_pos: float = n.onset % bar_whole
        weight: float = _metric_weight(beat_pos, row)
        contexts.append(MetricContext(
            metric_weight=weight,
            is_downbeat=beat_pos < HUMANISATION_CONSECUTIVE_EPSILON_WHOLE,
            is_syncopation=_is_syncopation(
                beat_pos, weight, n.duration, bar_whole),
            beat_subdivision=_beat_subdivision(beat_pos, bar_whole),
            bar_position=beat_pos / bar_whole,
            grid_mean_weight=_grid_mean_weight(beat_pos, n.duration, bar_whole, row),
        ))
    return contexts
