"""Cell catalogue: extraction, deduplication, fragment yield, sequenceability."""

import dataclasses
from fractions import Fraction

import math

from src.subject_generator.constants import PITCH_ADJUSTMENT_MAX_FRACTION
from src.subject_generator.harmony import (
    combined_safe_intervals,
    degree_distance,
    wrap_degree,
)
from src.subject_generator.metre import (
    build_onset_list,
    degree_sounding_at,
    is_strong_beat_onset,
)
from src.subject_generator.transform import apply_transform


# ---------------------------------------------------------------------------
# Dataclasses
# ---------------------------------------------------------------------------


@dataclasses.dataclass(frozen=True)
class Cell:
    """A contiguous sub-sequence extracted from a voice.

    Identity is (intervals, durations) — two cells with the same melodic
    shape at different pitch levels are the same cell.  Absolute degrees
    are kept for downstream consonance checks but are not part of the
    deduplication key.
    """
    intervals: tuple[int, ...]    # signed diatonic intervals (len = len(degrees) - 1)
    degrees: tuple[int, ...]      # absolute degrees (for consonance/placement)
    durations: tuple[Fraction, ...]
    source: str
    source_zone: str
    transform: str
    original_voice: int


@dataclasses.dataclass(frozen=True)
class CellChain:
    """A chain of cells spanning a zone duration."""
    cells: tuple[Cell, ...]
    total_duration: Fraction
    boundary_smoothness: float
    source_diversity: int


@dataclasses.dataclass(frozen=True)
class CellCatalogue:
    """The shared cell catalogue built from a subject pair."""
    cells: tuple[Cell, ...]
    chains: tuple[CellChain, ...] = ()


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


def adjust_cell_pitches(
    cell_degrees: tuple[int, ...],
    subject_degrees: list[int],
    zone_onset: Fraction,
    cell_durations: tuple[Fraction, ...],
    harmonic_slots: list[str],
    inversion_distances: list[int],
    mode: str,
    metre: tuple[int, int],
) -> tuple[int, ...] | None:
    """Adjust dissonant strong-beat cell degrees by ±1 step (PR-036, PR-037, PR-038).

    Returns adjusted degree tuple or None if too many adjustments or contour breaks.
    """
    safe_set: frozenset[int] = combined_safe_intervals(distances=inversion_distances)
    cs_onsets: list[Fraction] = build_onset_list(durations=list(cell_durations))
    subj_onsets: list[Fraction] = build_onset_list(
        durations=[Fraction(1, 4)] * len(subject_degrees),
    )
    # Use actual subject onsets if available — but caller should pass aligned data.
    # For now, use degree_sounding_at with the zone_onset alignment.
    degrees: list[int] = list(cell_degrees)
    n: int = len(degrees)
    max_adj: int = max(1, math.ceil(n * PITCH_ADJUSTMENT_MAX_FRACTION))
    adj_count: int = 0

    for i in range(n):
        onset: Fraction = cs_onsets[i] + zone_onset
        if not is_strong_beat_onset(onset=onset, metre=metre):
            continue
        subj_deg: int = degree_sounding_at(
            position=onset,
            onsets=subj_onsets,
            degrees=subject_degrees,
        )
        interval: int = (subj_deg - degrees[i]) % 7
        if interval in safe_set:
            continue
        # Try ±1 adjustment
        fixed: bool = False
        for delta in (1, -1):
            candidate: int = wrap_degree(d=degrees[i] + delta)
            new_interval: int = (subj_deg - candidate) % 7
            if new_interval not in safe_set:
                continue
            if _preserves_cell_contour(degrees=degrees, index=i, new_value=candidate):
                degrees[i] = candidate
                adj_count += 1
                fixed = True
                break
        if not fixed:
            return None
        if adj_count > max_adj:
            return None
    if adj_count == 0:
        return cell_degrees
    return tuple(degrees)


def find_cells_for_zone(
    catalogue: CellCatalogue,
    zone_duration: Fraction,
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    zone_onset: Fraction,
    harmonic_slots: list[str],
    inversion_distances: list[int],
    mode: str,
    metre: tuple[int, int],
) -> list[tuple[Cell | CellChain, float]]:
    """Find cells or chains fitting a zone duration with consonance checks (R4).

    Returns list of (cell_or_chain, quality_score) sorted by quality descending.
    """
    safe_set: frozenset[int] = combined_safe_intervals(distances=inversion_distances)
    subj_onsets: list[Fraction] = build_onset_list(durations=subject_durations)
    results: list[tuple[Cell | CellChain, float]] = []

    # Single cells
    for cell in catalogue.cells:
        cell_dur: Fraction = sum(cell.durations)
        if cell_dur != zone_duration:
            continue
        adjusted: tuple[int, ...] | None = adjust_cell_pitches(
            cell_degrees=cell.degrees,
            subject_degrees=subject_degrees,
            zone_onset=zone_onset,
            cell_durations=cell.durations,
            harmonic_slots=harmonic_slots,
            inversion_distances=inversion_distances,
            mode=mode,
            metre=metre,
        )
        if adjusted is None:
            continue
        quality: float = _score_cell_quality(
            cell_degrees=adjusted,
            cell_durations=cell.durations,
            subject_degrees=subject_degrees,
            subject_durations=subject_durations,
            zone_onset=zone_onset,
            safe_set=safe_set,
            metre=metre,
        )
        results.append((cell, quality))

    # Chains of 2 cells
    n_cells: int = len(catalogue.cells)
    for i in range(n_cells):
        cell_a: Cell = catalogue.cells[i]
        dur_a: Fraction = sum(cell_a.durations)
        remainder: Fraction = zone_duration - dur_a
        if remainder <= Fraction(0):
            continue
        for j in range(n_cells):
            cell_b: Cell = catalogue.cells[j]
            dur_b: Fraction = sum(cell_b.durations)
            if dur_b != remainder:
                continue
            # Boundary smoothness (PR-039): step distance at junction
            boundary_dist: int = abs(degree_distance(
                d1=cell_a.degrees[-1],
                d2=cell_b.degrees[0],
            ))
            boundary_smooth: float = max(0.0, 1.0 - boundary_dist / 3.0)
            # Source diversity (PR-041)
            src_div: int = 1 if cell_a.source != cell_b.source else 0
            chain: CellChain = CellChain(
                cells=(cell_a, cell_b),
                total_duration=zone_duration,
                boundary_smoothness=boundary_smooth,
                source_diversity=1 + src_div,
            )
            quality = boundary_smooth * 0.5 + src_div * 0.5
            results.append((chain, quality))

    results.sort(key=lambda x: x[1], reverse=True)
    return results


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


def _preserves_cell_contour(
    degrees: list[int],
    index: int,
    new_value: int,
) -> bool:
    """Check that replacing degrees[index] preserves interval direction signs."""
    if index > 0:
        orig_dir: int = degree_distance(d1=degrees[index - 1], d2=degrees[index])
        new_dir: int = degree_distance(d1=degrees[index - 1], d2=new_value)
        if orig_dir > 0 and new_dir <= 0:
            return False
        if orig_dir < 0 and new_dir >= 0:
            return False
    if index < len(degrees) - 1:
        orig_dir_fwd: int = degree_distance(d1=degrees[index], d2=degrees[index + 1])
        new_dir_fwd: int = degree_distance(d1=new_value, d2=degrees[index + 1])
        if orig_dir_fwd > 0 and new_dir_fwd <= 0:
            return False
        if orig_dir_fwd < 0 and new_dir_fwd >= 0:
            return False
    return True


def _score_cell_quality(
    cell_degrees: tuple[int, ...],
    cell_durations: tuple[Fraction, ...],
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    zone_onset: Fraction,
    safe_set: frozenset[int],
    metre: tuple[int, int],
) -> float:
    """Score a cell by contrary motion count + consonance quality."""
    cs_onsets: list[Fraction] = build_onset_list(durations=list(cell_durations))
    subj_onsets: list[Fraction] = build_onset_list(durations=subject_durations)
    n: int = len(cell_degrees)
    contrary_count: int = 0
    consonant_count: int = 0
    strong_count: int = 0
    for i in range(n):
        onset: Fraction = cs_onsets[i] + zone_onset
        if not is_strong_beat_onset(onset=onset, metre=metre):
            continue
        strong_count += 1
        subj_deg: int = degree_sounding_at(
            position=onset,
            onsets=subj_onsets,
            degrees=subject_degrees,
        )
        interval: int = (subj_deg - cell_degrees[i]) % 7
        if interval in safe_set:
            consonant_count += 1
        if i > 0:
            cell_dir: int = degree_distance(d1=cell_degrees[i - 1], d2=cell_degrees[i])
            subj_dir: int = degree_distance(d1=subject_degrees[max(0, i - 1)], d2=subj_deg)
            if cell_dir != 0 and subj_dir != 0 and (cell_dir > 0) != (subj_dir > 0):
                contrary_count += 1
    cons_ratio: float = consonant_count / max(1, strong_count)
    contrary_ratio: float = contrary_count / max(1, n - 1)
    return cons_ratio * 0.6 + contrary_ratio * 0.4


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
) -> None:
    """Extract contiguous 3-to-5 note subsequences and their transforms."""
    n: int = len(degrees)
    transform_names: list[str] = [
        "inversion", "augmentation", "diminution", "retrograde", "retrograde_inversion",
    ]
    for start in range(n):
        for end in range(start + 3, min(start + 6, n + 1)):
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
    """Add cell to list if not a duplicate.

    Deduplicates by (intervals, durations) — the melodic shape — so that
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
        source_zone="full",
        transform=transform,
        original_voice=voice_index,
    ))
