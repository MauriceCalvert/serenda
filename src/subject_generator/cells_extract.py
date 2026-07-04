"""Cell extraction: scan voices into deduplicated shape cells and build the catalogue."""

import logging
from collections import Counter
from fractions import Fraction

from theory.harmony import degree_distance
from theory.metre import (
    build_onset_list,
    is_strong_beat_onset,
)
from subject_generator.transform import apply_transform
from subject_generator.cells_types import Cell, CellCatalogue


_logger: logging.Logger = logging.getLogger(__name__)

CELL_MIN_DURATION: Fraction = Fraction(3, 4)
CELL_MIN_LAST_NOTE: Fraction = Fraction(1, 8)

EPISODE_CELL_TRANSFORMS: tuple[str, ...] = ("inversion", "pitch_reversal")


def build_cell_catalogue(
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    cs_degrees: list[int] | None,
    cs_durations: list[Fraction] | None,
    answer_degrees: list[int] | None,
    answer_durations: list[Fraction] | None,
    zone_boundaries: dict[str, tuple[int, int]],
    bar_length: Fraction = Fraction(1),
    metre: tuple[int, int] = (4, 4),
) -> CellCatalogue:
    """Build cell catalogue from all available sources and their transforms."""
    assert len(subject_degrees) > 0, "Empty subject degrees"
    assert len(subject_degrees) == len(subject_durations), (
        f"subject degrees ({len(subject_degrees)}) != durations ({len(subject_durations)})"
    )
    seen: set[tuple[tuple[int, ...], tuple[Fraction, ...]]] = set()
    cells: list[Cell] = []
    _extract_cells_from_source(
        degrees=subject_degrees,
        durations=subject_durations,
        source="subject",
        voice_index=0,
        seen=seen,
        cells=cells,
        zone_boundaries=zone_boundaries if zone_boundaries else None,
        bar_length=bar_length,
        metre=metre,
    )
    if cs_degrees is not None and cs_durations is not None:
        assert len(cs_degrees) == len(cs_durations)
        _extract_cells_from_source(
            degrees=cs_degrees,
            durations=cs_durations,
            source="cs",
            voice_index=1,
            seen=seen,
            cells=cells,
            bar_length=bar_length,
            metre=metre,
        )
    if answer_degrees is not None and answer_durations is not None:
        assert len(answer_degrees) == len(answer_durations)
        _extract_cells_from_source(
            degrees=answer_degrees,
            durations=answer_durations,
            source="answer",
            voice_index=0,
            seen=seen,
            cells=cells,
            bar_length=bar_length,
            metre=metre,
        )
    # Log cell statistics
    sources: Counter[str] = Counter(c.source for c in cells)
    transforms: Counter[str] = Counter(c.transform for c in cells)
    zones: Counter[str] = Counter(c.source_zone for c in cells)
    cell_durs: list[Fraction] = [sum(c.durations) for c in cells]
    dur_min: Fraction = min(cell_durs) if cell_durs else Fraction(0)
    dur_max: Fraction = max(cell_durs) if cell_durs else Fraction(0)
    _logger.info(
        "Cell catalogue: %d cells, dur range [%.3f, %.3f]",
        len(cells), float(dur_min), float(dur_max),
    )
    _logger.info("  by source: %s", dict(sorted(sources.items())))
    _logger.info("  by transform: %s", dict(sorted(transforms.items())))
    _logger.info("  by zone: %s", dict(sorted(zones.items())))

    return CellCatalogue(cells=tuple(cells))


def _assign_zone_tag(
    start: int,
    end: int,
    zone_boundaries: dict[str, tuple[int, int]],
) -> str:
    """Determine the dominant zone for note indices [start, end)."""
    best_zone: str = "full"
    best_overlap: int = 0
    for zone_name, (zs, ze) in zone_boundaries.items():
        overlap: int = max(0, min(end, ze) - max(start, zs))
        if overlap > best_overlap:
            best_overlap = overlap
            best_zone = zone_name
    return best_zone


def _zone_for_range(
    start: int,
    end: int,
    zone_boundaries: dict[str, tuple[int, int]] | None,
) -> str:
    """Return the zone tag for a cell spanning [start, end) note indices."""
    if not zone_boundaries:
        return "full"
    return _assign_zone_tag(start=start, end=end, zone_boundaries=zone_boundaries)


def _degrees_to_intervals(
    degrees: tuple[int, ...],
) -> tuple[int, ...]:
    """Convert absolute degrees to signed diatonic interval sequence."""
    return tuple(
        degree_distance(d1=degrees[i], d2=degrees[i + 1])
        for i in range(len(degrees) - 1)
    )


def _extract_cells_from_source(
    degrees: list[int],
    durations: list[Fraction],
    source: str,
    voice_index: int,
    seen: set[tuple[tuple[int, ...], tuple[Fraction, ...]]],
    cells: list[Cell],
    zone_boundaries: dict[str, tuple[int, int]] | None = None,
    bar_length: Fraction = Fraction(1),
    metre: tuple[int, int] = (4, 4),
) -> None:
    """Extract contiguous spans starting after first half bar, on strong beats."""
    n: int = len(degrees)
    onsets: list[Fraction] = build_onset_list(durations=durations)
    half_bar: Fraction = bar_length / 2
    for start in range(n):
        # Rule 1: skip first half bar
        if onsets[start] < half_bar:
            continue
        # Rule 2: must start on a strong beat
        if not is_strong_beat_onset(onset=onsets[start], metre=metre):
            continue
        cumulative: Fraction = Fraction(0)
        for end in range(start + 1, n + 1):
            cumulative += durations[end - 1]
            if cumulative < CELL_MIN_DURATION:
                continue
            # Cell must not end on a note shorter than a quaver
            if durations[end - 1] < CELL_MIN_LAST_NOTE:
                continue
            sub_deg: tuple[int, ...] = tuple(degrees[start:end])
            sub_dur: tuple[Fraction, ...] = tuple(durations[start:end])
            zone: str = _zone_for_range(
                start=start,
                end=end,
                zone_boundaries=zone_boundaries,
            )
            _maybe_add_cell(
                degrees=sub_deg,
                durations=sub_dur,
                source=source,
                transform="original",
                voice_index=voice_index,
                seen=seen,
                cells=cells,
                source_zone=zone,
            )
            for t_name in EPISODE_CELL_TRANSFORMS:
                result = apply_transform(
                    degrees=sub_deg,
                    durations=sub_dur,
                    transform=t_name,
                    pivot_degree=1,
                )
                if result is None:
                    continue
                _maybe_add_cell(
                    degrees=result.degrees,
                    durations=result.durations,
                    source=source,
                    transform=t_name,
                    voice_index=voice_index,
                    seen=seen,
                    cells=cells,
                    source_zone=zone,
                )


def _maybe_add_cell(
    degrees: tuple[int, ...],
    durations: tuple[Fraction, ...],
    source: str,
    transform: str,
    voice_index: int,
    seen: set[tuple[tuple[int, ...], tuple[Fraction, ...]]],
    cells: list[Cell],
    source_zone: str = "full",
) -> None:
    """Add cell to list if not a duplicate.

    Deduplicates by (intervals, durations) -- the melodic shape -- so that
    transpositions of the same pattern are collapsed into one cell.
    """
    intervals: tuple[int, ...] = _degrees_to_intervals(degrees=degrees)
    key: tuple[tuple[int, ...], tuple[Fraction, ...]] = (intervals, durations)
    if key in seen:
        return
    seen.add(key)
    cells.append(Cell(
        intervals=intervals,
        degrees=degrees,
        durations=durations,
        source=source,
        source_zone=source_zone,
        transform=transform,
        original_voice=voice_index,
    ))
