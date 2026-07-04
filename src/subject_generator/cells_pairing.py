"""Cell pairing: two-voice consonance, fragment yield, and sequenceability scoring."""

from fractions import Fraction

from theory.harmony import combined_safe_intervals
from theory.metre import (
    build_onset_list,
    degree_sounding_at,
    is_strong_beat_onset,
)
from subject_generator.cells_types import Cell, CellCatalogue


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
    metre: tuple[int, int],
) -> int:
    """Score strong-beat intervallic variety in the subject+CS pair (0..5).

    Measures how many distinct generic intervals appear on strong beats.
    More variety -> the pair survives sequential transposition better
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
