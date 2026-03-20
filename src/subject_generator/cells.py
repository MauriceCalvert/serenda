"""Cell catalogue: extraction, deduplication, fragment yield, sequenceability, compatibility."""

import dataclasses
import logging
from fractions import Fraction

import math

from src.domain import CellCompatibilityTable, CompatEntry, EpisodeBlock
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


_logger: logging.Logger = logging.getLogger(__name__)

CELL_MIN_DURATION: Fraction = Fraction(3, 4)
BLOCK_DURATION_BARS: int = 2
EPISODE_BLOCKS_MAX: int = 20
BOUNDARY_SMOOTHNESS_MIN: float = 0.5
EPISODE_CELL_TRANSFORMS: tuple[str, ...] = ("inversion", "pitch_reversal")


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
        zone_boundaries=zone_boundaries if zone_boundaries else None,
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


def assemble_episode_blocks(
    cells: list[Cell],
    bar_length: Fraction,
) -> list[EpisodeBlock]:
    """Assemble 2-bar episode blocks from 1-3 cells summing to target duration."""
    target: Fraction = BLOCK_DURATION_BARS * bar_length
    blocks: list[EpisodeBlock] = []
    n: int = len(cells)
    cell_durs: list[Fraction] = [sum(c.durations) for c in cells]

    # 1-cell blocks
    for i in range(n):
        if cell_durs[i] == target:
            blocks.append(_make_block(cells=(cells[i],)))

    # 2-cell blocks
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            if cell_durs[i] + cell_durs[j] != target:
                continue
            smooth: float = _boundary_smoothness_pair(
                cell_a=cells[i], cell_b=cells[j],
            )
            if smooth < BOUNDARY_SMOOTHNESS_MIN:
                continue
            blocks.append(_make_block(cells=(cells[i], cells[j])))

    # 3-cell blocks
    for i in range(n):
        for j in range(n):
            if j == i:
                continue
            rem: Fraction = target - cell_durs[i] - cell_durs[j]
            if rem <= Fraction(0):
                continue
            for k in range(n):
                if k == i or k == j:
                    continue
                if cell_durs[k] != rem:
                    continue
                s1: float = _boundary_smoothness_pair(
                    cell_a=cells[i], cell_b=cells[j],
                )
                s2: float = _boundary_smoothness_pair(
                    cell_a=cells[j], cell_b=cells[k],
                )
                smooth = min(s1, s2)
                if smooth < BOUNDARY_SMOOTHNESS_MIN:
                    continue
                blocks.append(_make_block(cells=(cells[i], cells[j], cells[k])))

    # Sort by boundary_smoothness desc, then source diversity desc
    blocks.sort(key=lambda b: (b.boundary_smoothness, _source_diversity(b=b)), reverse=True)
    return blocks[:EPISODE_BLOCKS_MAX]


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


def build_compatibility_table(
    blocks: list[EpisodeBlock],
    inversion_distances: list[int],
    metre: tuple[int, int],
    bar_length: Fraction,
) -> CellCompatibilityTable:
    """Build pairwise compatibility matrix for episode blocks."""
    safe_set: frozenset[int] = combined_safe_intervals(distances=inversion_distances)
    beat: Fraction = Fraction(1, metre[1])
    n: int = len(blocks)
    entries: dict[tuple[int, int], list[CompatEntry]] = {}

    for i in range(n):
        for j in range(i + 1, n):
            pair_entries: list[CompatEntry] = []
            for t in range(-5, 6):
                clean_offsets: set[Fraction] = set()
                offset: Fraction = Fraction(0)
                while offset <= bar_length:
                    if _is_block_clean_at(
                        block_a=blocks[i],
                        block_b=blocks[j],
                        transposition=t,
                        offset=offset,
                        safe_set=safe_set,
                        metre=metre,
                    ):
                        clean_offsets.add(offset)
                    offset += beat
                if clean_offsets:
                    pair_entries.append(CompatEntry(
                        transposition=t,
                        clean_offsets=frozenset(clean_offsets),
                    ))
            if pair_entries:
                entries[(i, j)] = pair_entries

    # Derived fields
    fit_blocks: set[int] = set()
    for (ci, cj) in entries:
        fit_blocks.add(ci)
        fit_blocks.add(cj)

    best_pair: tuple[int, int] = (0, 1) if n >= 2 else (0, 0)
    best_count: int = 0
    for (ci, cj), elist in entries.items():
        total: int = sum(len(e.clean_offsets) for e in elist)
        if total > best_count:
            best_count = total
            best_pair = (ci, cj)

    # Max clique size
    max_clique: int = min(1, len(fit_blocks))
    if len(entries) > 0:
        max_clique = 2
    if n >= 3:
        for i in range(n):
            for j in range(i + 1, n):
                if (i, j) not in entries:
                    continue
                t_set_ij: set[int] = {e.transposition for e in entries[(i, j)]}
                for k in range(j + 1, n):
                    if (i, k) not in entries or (j, k) not in entries:
                        continue
                    t_set_ik: set[int] = {e.transposition for e in entries[(i, k)]}
                    t_set_jk: set[int] = {e.transposition for e in entries[(j, k)]}
                    if t_set_ij & t_set_ik & t_set_jk:
                        max_clique = max(max_clique, 3)

    return CellCompatibilityTable(
        blocks=tuple(blocks),
        entries=entries,
        episode_fit_blocks=frozenset(fit_blocks),
        max_clique_size=max_clique,
        best_pair=best_pair,
        best_pair_clean_count=best_count,
    )


def score_pair_sequenceability(
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    cs_degrees: list[int],
    cs_durations: list[Fraction],
    inversion_distances: list[int],
    metre: tuple[int, int],
) -> int:
    """Score strong-beat intervallic variety in the subject+CS pair (0..5).

    Measures how many distinct generic intervals appear on strong beats.
    More variety → the pair survives sequential transposition better
    (consecutive identical perfect intervals are the sequencing hazard).
    Capped at 5 for compatibility with the pair quality weighting.
    """
    onsets_subj: list[Fraction] = build_onset_list(durations=subject_durations)
    onsets_cs: list[Fraction] = build_onset_list(durations=cs_durations)
    all_onsets: set[Fraction] = set(onsets_subj) | set(onsets_cs)
    strong: list[Fraction] = sorted(
        o for o in all_onsets if is_strong_beat_onset(onset=o, metre=metre)
    )
    if len(strong) == 0:
        return 0
    intervals: list[int] = []
    for onset in strong:
        deg_subj: int = degree_sounding_at(
            position=onset, onsets=onsets_subj, degrees=subject_degrees,
        )
        deg_cs: int = degree_sounding_at(
            position=onset, onsets=onsets_cs, degrees=cs_degrees,
        )
        intervals.append((deg_subj - deg_cs) % 7)
    distinct: int = len(set(intervals))
    return min(distinct, 5)


# ---------------------------------------------------------------------------
# Private helpers (alphabetical)
# ---------------------------------------------------------------------------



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


def _is_block_clean_at(
    block_a: EpisodeBlock,
    block_b: EpisodeBlock,
    transposition: int,
    offset: Fraction,
    safe_set: frozenset[int],
    metre: tuple[int, int],
) -> bool:
    """Check if block pair is clean at given transposition and time offset."""
    a_onsets: list[Fraction] = build_onset_list(durations=list(block_a.durations))
    b_onsets_raw: list[Fraction] = build_onset_list(durations=list(block_b.durations))
    b_onsets: list[Fraction] = [o + offset for o in b_onsets_raw]

    a_end: Fraction = a_onsets[-1] + block_a.durations[-1] if a_onsets else Fraction(0)
    b_end: Fraction = b_onsets[-1] + block_b.durations[-1] if b_onsets else Fraction(0)

    b_degrees: list[int] = [wrap_degree(d=d + transposition) for d in block_b.degrees]

    overlap_start: Fraction = max(Fraction(0), offset)
    overlap_end: Fraction = min(a_end, b_end)
    if overlap_start >= overlap_end:
        return False

    all_points: set[Fraction] = set()
    for o in a_onsets:
        if overlap_start <= o < overlap_end:
            all_points.add(o)
    for o in b_onsets:
        if overlap_start <= o < overlap_end:
            all_points.add(o)
    if not all_points:
        return False

    sorted_points: list[Fraction] = sorted(all_points)
    prev_interval: int | None = None

    a_set: set[Fraction] = set(a_onsets)
    b_set: set[Fraction] = set(b_onsets)
    total_attacks: int = len(a_set | b_set)
    non_coincident: int = total_attacks - len(a_set & b_set)

    for idx, pt in enumerate(sorted_points):
        deg_a: int = degree_sounding_at(
            position=pt, onsets=a_onsets, degrees=list(block_a.degrees),
        )
        deg_b: int = degree_sounding_at(
            position=pt, onsets=b_onsets, degrees=b_degrees,
        )
        interval: int = (deg_a - deg_b) % 7

        if is_strong_beat_onset(onset=pt, metre=metre):
            if interval not in safe_set:
                return False

        if prev_interval is not None and interval == prev_interval and interval in (0, 4):
            prev_deg_a: int = degree_sounding_at(
                position=sorted_points[idx - 1], onsets=a_onsets,
                degrees=list(block_a.degrees),
            )
            prev_deg_b: int = degree_sounding_at(
                position=sorted_points[idx - 1], onsets=b_onsets,
                degrees=b_degrees,
            )
            dir_a: int = deg_a - prev_deg_a
            dir_b: int = deg_b - prev_deg_b
            if dir_a != 0 and dir_b != 0 and (dir_a > 0) == (dir_b > 0):
                return False
        prev_interval = interval

    if total_attacks > 0 and non_coincident < total_attacks * 3 // 10:
        return False

    return True


def _make_block(
    cells: tuple[Cell, ...],
) -> EpisodeBlock:
    """Build an EpisodeBlock from a tuple of cells."""
    all_degrees: list[int] = []
    all_durations: list[Fraction] = []
    smoothness: float = 1.0
    for i, cell in enumerate(cells):
        all_degrees.extend(cell.degrees)
        all_durations.extend(cell.durations)
        if i > 0:
            smoothness = min(smoothness, _boundary_smoothness_pair(
                cell_a=cells[i - 1], cell_b=cell,
            ))
    return EpisodeBlock(
        cells=cells,
        total_duration=sum(all_durations, Fraction(0)),
        degrees=tuple(all_degrees),
        durations=tuple(all_durations),
        boundary_smoothness=smoothness,
    )


def _boundary_smoothness_pair(
    cell_a: Cell,
    cell_b: Cell,
) -> float:
    """Score step-connection quality at cell join (1.0 = step, 0.0 = large leap)."""
    dist: int = abs(degree_distance(d1=cell_a.degrees[-1], d2=cell_b.degrees[0]))
    return max(0.0, 1.0 - dist / 3.0)


def _source_diversity(
    b: EpisodeBlock,
) -> int:
    """Count distinct sources among cells in a block."""
    return len({c.source for c in b.cells})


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
) -> None:
    """Extract contiguous spans with duration >= CELL_MIN_DURATION and their inversions."""
    n: int = len(degrees)
    for start in range(n):
        cumulative: Fraction = Fraction(0)
        for end in range(start + 1, n + 1):
            cumulative += durations[end - 1]
            if cumulative < CELL_MIN_DURATION:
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
        source_zone=source_zone,
        transform=transform,
        original_voice=voice_index,
    ))
