"""Aggregate completed pair evaluations from resumable subject receipts."""
import logging
from collections.abc import Iterable
from pathlib import Path

import yaml

from subject_generator.subject_dcp_filters import CLEAN_COUNTERPOINT, pair_filter_order

_logger: logging.Logger = logging.getLogger("dcp_subject_search")
PAIR_FILTER_RESULTS: str = "pair_filter_results"
PAIR_CERTIFICATION: str = "pair_certification"
PAIR_BAR_DENSITY: str = "pair_bar_density"
PAIR_DIATONIC: str = "pair_diatonic"
CS2_PITCH_VARIETY: str = "cs2_pitch_variety"


def log_rejections(stem: str, rows: Iterable[dict[str, bool]]) -> None:
    for index, checks in enumerate(rows, start=1):
        rejected = [name for name, passed in checks.items() if not passed]
        if rejected:
            _logger.info("Stage 2 rejected %s pair %d: %s", stem, index, ", ".join(rejected))


def filter_counts(
    order: tuple[str, ...], rows: Iterable[dict[str, bool]],
) -> dict[str, dict[str, int]]:
    counts = {name: dict(alone=0, evaluated=0, cumulative=0) for name in order}
    for row in rows:
        survives = True
        for name, count in counts.items():
            passed = row.get(name)
            count["alone"] += int(passed is True)
            count["evaluated"] += int(passed is not None)
            survives = survives and passed is True
            count["cumulative"] += int(survives)
    return counts


def log_filter_counts(*, frames: Iterable[Path], filters: dict[str, int], label: str) -> None:
    order = (PAIR_BAR_DENSITY, PAIR_DIATONIC) + ((CS2_PITCH_VARIETY,) if filters.get("cs2") else ()) + (PAIR_CERTIFICATION,)
    if filters.get(CLEAN_COUNTERPOINT):
        order += (CLEAN_COUNTERPOINT,)
    order += pair_filter_order(filters)
    rows: list[dict[str, bool]] = []
    historical = 0
    receipts = (path for frame in frames for path in sorted(frame.glob("candidate_*.*")))
    for receipt in receipts:
        if receipt.suffix not in (".done", ".yaml"):
            continue
        data = yaml.safe_load(receipt.read_text(encoding="utf-8"))
        current = [row for row in data.get(PAIR_FILTER_RESULTS, []) if PAIR_BAR_DENSITY in row]
        rows.extend(current)
        historical += data["pairs_collected"] - len(current)
    _logger.info("Stage 2 filters in %s: %d diagnosed pairs, %d from older receipts without diagnostics",
                 label, len(rows), historical)
    for name, count in filter_counts(order, rows).items():
        _logger.info("  %s: alone %d/%d evaluated, cumulative %d/%d",
                     name, count["alone"], count["evaluated"], count["cumulative"], len(rows))
