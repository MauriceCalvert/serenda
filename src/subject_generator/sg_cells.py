"""Cell catalogue: extraction, deduplication, fragment yield, sequenceability."""

import dataclasses
from fractions import Fraction

from src.subject_generator.sg_harmony import (
    combined_safe_intervals,
    degree_distance,
)
from src.subject_generator.sg_metre import (
    build_onset_list,
    degree_sounding_at,
    is_strong_beat_onset,
)
from src.subject_generator.sg_transform import apply_transform


# ---------------------------------------------------------------------------
# Dataclasses
# ---------------------------------------------------------------------------


@dataclasses.dataclass(frozen=True)
class Cell:
    """A contiguous sub-sequence extracted from a voice."""
    degrees: tuple[int, ...]
    durations: tuple[Fraction, ...]
    source: str
    source_zone: str
    transform: str
    original_voice: int


@dataclasses.dataclass(frozen=True)
class CellCatalogue:
    """The shared cell catalogue built from a subject pair."""
    cells: tuple[Cell, ...]


# ---------------------------------------------------------------------------
# Public API (alphabetical)
# ---------------------------------------------------------------------------


def build_cell_catalogue(
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    cs_degrees: list[int] | None,
    cs_durations: list[Fraction] | None,
    answer_degrees: list[int] | None,
    answer_durations: list[Fraction] | None,
    zone_boundaries: dict[str, tuple[int, int]],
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
        )
    return CellCatalogue(cells=tuple(cells))


def count_fragment_yield(
    catalogue: CellCatalogue,
    subject_degrees: list[int],
    cs_degrees: list[int],
    subject_durations: list[Fraction],
    cs_durations: list[Fraction],
    harmonic_slots: list[str],
    inversion_distances: list[int],
    mode: str,
    metre: tuple[int, int],
) -> int:
    """Count validated two-voice fragment pairs from the catalogue."""
    assert len(catalogue.cells) > 0, "Empty cell catalogue"
    safe_set: frozenset[int] = combined_safe_intervals(
        distances=inversion_distances,
    )
    count: int = 0
    n_cells: int = len(catalogue.cells)
    for i in range(n_cells):
        cell_a: Cell = catalogue.cells[i]
        for j in range(i + 1, n_cells):
            cell_b: Cell = catalogue.cells[j]
            # Both cells need matching total duration for alignment
            dur_a: Fraction = sum(cell_a.durations)
            dur_b: Fraction = sum(cell_b.durations)
            if dur_a != dur_b:
                continue
            if _check_two_voice_consonance(
                upper_degrees=list(cell_a.degrees),
                upper_durations=list(cell_a.durations),
                lower_degrees=list(cell_b.degrees),
                lower_durations=list(cell_b.durations),
                safe_set=safe_set,
                metre=metre,
            ):
                count += 1
    return count


def score_pair_sequenceability(
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    cs_degrees: list[int],
    cs_durations: list[Fraction],
    inversion_distances: list[int],
) -> int:
    """Count diatonic transposition levels (1..5) clean of parallel faults."""
    count: int = 0
    for level in range(1, 6):
        transposed_subj: list[int] = [
            ((d - 1 + level) % 7) + 1 for d in subject_degrees
        ]
        transposed_cs: list[int] = [
            ((d - 1 + level) % 7) + 1 for d in cs_degrees
        ]
        if _check_no_parallel_fifths_octaves(
            voice_a=transposed_subj,
            voice_a_durations=subject_durations,
            voice_b=transposed_cs,
            voice_b_durations=cs_durations,
        ):
            count += 1
    return count


# ---------------------------------------------------------------------------
# Private helpers (alphabetical)
# ---------------------------------------------------------------------------


def _check_no_parallel_fifths_octaves(
    voice_a: list[int],
    voice_a_durations: list[Fraction],
    voice_b: list[int],
    voice_b_durations: list[Fraction],
) -> bool:
    """Check that no consecutive strong-beat intervals form parallel 5ths/8ves."""
    onsets_a: list[Fraction] = build_onset_list(durations=voice_a_durations)
    onsets_b: list[Fraction] = build_onset_list(durations=voice_b_durations)
    # Find common offsets
    all_onsets: set[Fraction] = set(onsets_a) | set(onsets_b)
    sorted_onsets: list[Fraction] = sorted(all_onsets)
    prev_interval: int | None = None
    for onset in sorted_onsets:
        deg_a: int = degree_sounding_at(
            position=onset,
            onsets=onsets_a,
            degrees=voice_a,
        )
        deg_b: int = degree_sounding_at(
            position=onset,
            onsets=onsets_b,
            degrees=voice_b,
        )
        interval: int = (deg_a - deg_b) % 7
        if prev_interval is not None:
            if interval == prev_interval and interval in (0, 4):
                return False
        prev_interval = interval
    return True


def _check_two_voice_consonance(
    upper_degrees: list[int],
    upper_durations: list[Fraction],
    lower_degrees: list[int],
    lower_durations: list[Fraction],
    safe_set: frozenset[int],
    metre: tuple[int, int],
) -> bool:
    """Check strong-beat consonance between two cell voices at offset 0."""
    upper_onsets: list[Fraction] = build_onset_list(durations=upper_durations)
    lower_onsets: list[Fraction] = build_onset_list(durations=lower_durations)
    # Check at each upper onset that falls on a strong beat
    for i, onset in enumerate(upper_onsets):
        if not is_strong_beat_onset(onset=onset, metre=metre):
            continue
        lower_deg: int = degree_sounding_at(
            position=onset,
            onsets=lower_onsets,
            degrees=lower_degrees,
        )
        interval: int = (upper_degrees[i] - lower_deg) % 7
        if interval not in safe_set:
            return False
    return True


def _extract_cells_from_source(
    degrees: list[int],
    durations: list[Fraction],
    source: str,
    voice_index: int,
    seen: set[tuple[tuple[int, ...], tuple[Fraction, ...]]],
    cells: list[Cell],
) -> None:
    """Extract all contiguous 2+ note subsequences and their transforms."""
    n: int = len(degrees)
    transform_names: list[str] = [
        "inversion", "augmentation", "diminution", "retrograde", "retrograde_inversion",
    ]
    for start in range(n):
        for end in range(start + 2, n + 1):
            sub_deg: tuple[int, ...] = tuple(degrees[start:end])
            sub_dur: tuple[Fraction, ...] = tuple(durations[start:end])
            _maybe_add_cell(
                degrees=sub_deg,
                durations=sub_dur,
                source=source,
                transform="original",
                voice_index=voice_index,
                seen=seen,
                cells=cells,
            )
            for t_name in transform_names:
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
                )


def _maybe_add_cell(
    degrees: tuple[int, ...],
    durations: tuple[Fraction, ...],
    source: str,
    transform: str,
    voice_index: int,
    seen: set[tuple[tuple[int, ...], tuple[Fraction, ...]]],
    cells: list[Cell],
) -> None:
    """Add cell to list if not a duplicate."""
    key: tuple[tuple[int, ...], tuple[Fraction, ...]] = (degrees, durations)
    if key in seen:
        return
    seen.add(key)
    cells.append(Cell(
        degrees=degrees,
        durations=durations,
        source=source,
        source_zone="full",
        transform=transform,
        original_voice=voice_index,
    ))
