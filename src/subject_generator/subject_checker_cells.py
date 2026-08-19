"""Cell-stretch map: safe (transposition, delay) pairs for the Kopfmotiv cell A
and a strong-beat-boundary cell B.

Extracted from subject_checker (M008 size split). The oversized
compute_cell_stretch_map is decomposed here: cell-A extraction (Kopfmotiv note
count) and cell-B extraction (strong-beat walk-back + minimum-duration gate)
move into pure helpers that RETURN their cell, leaving the orchestrator to
assemble. No logic change; _compute_cell_clean and _strong_beat_offsets_in_bar
are byte-identical to their originals.
"""
from fractions import Fraction

from common.domain import CellStretchMap, IntervalPoint, ParallelFault, SubjectPair, VoiceEvent
from subject_generator.subject_checker_voices import (
    CHECKER_CS_REGISTER,
    CHECKER_LEAD_REGISTER,
    build_voice_events,
    compute_interval_sequence,
    detect_parallel_faults,
    find_common_offsets,
)

# Cell B is the subject's SECONDARY cell -- the tail beginning at the last
# interior strong-beat boundary. ``_extract_cell_b`` (below) runs the boundary to
# the end of the subject and maps cell B's safe (transposition, delay) stretto
# pairs. One beat in 4/4: a strong-beat tail shorter than a crotchet is an upbeat
# figure, not a second idea -- too short to state a shape the ear can weigh
# against the Kopfmotiv, and too short to be worth a stretto map. Home of this
# threshold (retirement Phase 2): it was declared in ``subject_cell_b`` alongside
# the OLD scorer's copy, which re-exports it from here until the OLD bucket goes.
MIN_CELL_B_DURATION: Fraction = Fraction(1, 4)

CANDIDATE_DELAYS: tuple[Fraction, ...] = (
    Fraction(1, 4),
    Fraction(1, 2),
    Fraction(3, 4),
    Fraction(1, 1),
)
CANDIDATE_TRANSPOSITIONS: tuple[int, ...] = (-4, -3, -2, -1, 1, 2, 3, 4)

KOPFMOTIV_FALLBACK_NOTES: int = 4


def _strong_beat_offsets_in_bar(bar_length: Fraction) -> list[Fraction]:
    """Return strong-beat offsets within a bar.

    In 4/4 (bar_length=1): beats 1 and 3 -> offsets 0 and 1/2.
    In 3/4 (bar_length=3/4): beat 1 -> offset 0.
    General: offset 0 and, for even-beat metres, offset bar_length/2.
    """
    offsets: list[Fraction] = [Fraction(0)]
    half: Fraction = bar_length / 2
    # Add half-bar offset for even-beat metres (4/4, 2/4, etc.)
    if bar_length / Fraction(1, 4) >= 4:
        offsets.append(half)
    return offsets


def _extract_cell_a(
    pair: SubjectPair,
) -> tuple[list[int], list[Fraction]]:
    """Cell A (Kopfmotiv) degrees and durations: notes up to the Kopfmotiv length."""
    if pair.stretto_offsets:
        kopfmotiv_length: Fraction = pair.stretto_offsets[0][0]
    else:
        # Fallback: sum durations until 4 notes.
        kopfmotiv_length = sum(
            pair.subject_durations[:KOPFMOTIV_FALLBACK_NOTES],
            Fraction(0),
        )

    # Count notes until cumulative duration >= kopfmotiv_length.
    cum: Fraction = Fraction(0)
    kopfmotiv_end: int = len(pair.subject_degrees)
    for n in range(len(pair.subject_durations)):
        cum = cum + pair.subject_durations[n]
        if cum >= kopfmotiv_length:
            kopfmotiv_end = n + 1
            break

    return pair.subject_degrees[:kopfmotiv_end], pair.subject_durations[:kopfmotiv_end]


def _extract_cell_b(
    pair: SubjectPair,
) -> tuple[list[int], list[Fraction]] | None:
    """Cell B degrees and durations from the last strong-beat boundary, or None
    when no interior strong-beat boundary exists or the cell is too short."""
    strong_offsets: list[Fraction] = _strong_beat_offsets_in_bar(
        bar_length=pair.bar_length,
    )
    # Work backwards from end of subject to find a strong-beat boundary.
    n_notes: int = len(pair.subject_degrees)
    boundary_idx: int = -1
    for idx in range(n_notes - 1, 0, -1):
        onset: Fraction = sum(pair.subject_durations[:idx], Fraction(0))
        bar_offset: Fraction = onset % pair.bar_length
        if bar_offset in strong_offsets:
            boundary_idx = idx
            break

    if boundary_idx <= 0:
        return None
    cell_b_degrees: list[int] = pair.subject_degrees[boundary_idx:]
    cell_b_durations: list[Fraction] = pair.subject_durations[boundary_idx:]
    cell_b_total: Fraction = sum(cell_b_durations, Fraction(0))
    if cell_b_total < MIN_CELL_B_DURATION:
        return None
    return cell_b_degrees, cell_b_durations


def compute_cell_stretch_map(
    pair: SubjectPair,
) -> CellStretchMap:
    """Compute the safe (transposition, delay) pairs for cells A and B."""
    cell_a_degrees, cell_a_durations = _extract_cell_a(pair=pair)
    cell_a_clean: set[tuple[int, Fraction]] = _compute_cell_clean(
        cell_degrees=cell_a_degrees,
        cell_durations=cell_a_durations,
    )

    cell_b: tuple[list[int], list[Fraction]] | None = _extract_cell_b(pair=pair)
    cell_b_clean_set: frozenset[tuple[int, Fraction]] | None = None
    if cell_b is not None:
        cell_b_clean_set = frozenset(_compute_cell_clean(
            cell_degrees=cell_b[0],
            cell_durations=cell_b[1],
        ))

    return CellStretchMap(
        cell_a_clean=frozenset(cell_a_clean),
        cell_b_clean=cell_b_clean_set,
    )


def _compute_cell_clean(
    cell_degrees: list[int],
    cell_durations: list[Fraction],
) -> set[tuple[int, Fraction]]:
    """Compute clean (transposition, delay) pairs for a cell."""
    clean: set[tuple[int, Fraction]] = set()
    for t in CANDIDATE_TRANSPOSITIONS:
        for d in CANDIDATE_DELAYS:
            transposed_degrees: list[int] = [
                ((deg - 1 + t) % 7) + 1 for deg in cell_degrees
            ]
            events_a: list[VoiceEvent] = build_voice_events(
                degrees=cell_degrees,
                durations=cell_durations,
                onset_offset=Fraction(0),
                key="C",
                reference_reg=CHECKER_LEAD_REGISTER,
            )
            events_b: list[VoiceEvent] = build_voice_events(
                degrees=transposed_degrees,
                durations=cell_durations,
                onset_offset=d,
                key="C",
                reference_reg=CHECKER_CS_REGISTER,
            )
            common: list[Fraction] = find_common_offsets(
                events_a=events_a,
                events_b=events_b,
            )
            if not common:
                continue
            points: list[IntervalPoint] = compute_interval_sequence(
                events_a=events_a,
                events_b=events_b,
                common_offsets=common,
            )
            faults: list[ParallelFault] = detect_parallel_faults(
                points=points,
                treatment="cell_stretto",
                key="C",
                stretto_offset=d,
            )
            if not faults:
                clean.add((t, d))
    return clean
