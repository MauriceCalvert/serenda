import logging
from collections import Counter
from fractions import Fraction

from common.domain import GeneratedSubjectPair
from subject_generator.subject_cell_b import MIN_CELL_B_DURATION
from subject_generator.subject_scorer_onsets import bar_length


_logger: logging.Logger = logging.getLogger(__name__)

# Rhythm-bonus awarded when the two cells differ in most-common duration.
_RHYTHM_BONUS: float = 0.2


def _cell_b_start(pair: GeneratedSubjectPair, kopf_end: int, kadenz_end: int) -> int:
    """Index of the last strong-beat onset between kopf_end and kadenz_end, or -1."""
    bl: Fraction = bar_length(metre=pair.metre)
    beat_unit: Fraction = Fraction(1, pair.metre[1])
    for idx in range(kadenz_end - 1, kopf_end, -1):
        onset: Fraction = sum(pair.subject_durations[:idx], Fraction(0))
        bar_offset: Fraction = onset % bl
        beat_pos: Fraction = bar_offset / beat_unit
        if beat_pos == int(beat_pos) and int(beat_pos) % 2 == 0:
            return idx
    return -1


def _interval_independence(cell_a: list[int], cell_b: list[int]) -> float | None:
    """Fraction of adjacent intervals that differ, or None when too short."""
    min_len: int = min(len(cell_a), len(cell_b))
    if min_len <= 1:
        return None
    diff_count: int = 0
    compare_len: int = min_len - 1
    for i in range(compare_len):
        interval_a: int = cell_a[i + 1] - cell_a[i] if i + 1 < len(cell_a) else 0
        interval_b: int = cell_b[i + 1] - cell_b[i] if i + 1 < len(cell_b) else 0
        if interval_a != interval_b:
            diff_count += 1
    return diff_count / compare_len if compare_len > 0 else 0.0


def _rhythm_bonus(cell_a_durs: list[Fraction], cell_b_durs: list[Fraction]) -> float:
    """Bonus when the two cells' most-common durations differ."""
    if not (cell_a_durs and cell_b_durs):
        return 0.0
    most_common_a: Fraction = Counter(cell_a_durs).most_common(1)[0][0]
    most_common_b: Fraction = Counter(cell_b_durs).most_common(1)[0][0]
    if most_common_a != most_common_b:
        return _RHYTHM_BONUS
    return 0.0


def score_cell_independence(
    pair: GeneratedSubjectPair,
) -> float:
    """Measure independence between Kopfmotiv (cell A) and secondary cell (cell B)."""
    kopf_end: int = pair.zones.kopfmotiv_end
    cell_a: list[int] = pair.subject_degrees[:kopf_end]
    cell_a_durs: list[Fraction] = pair.subject_durations[:kopf_end]

    kadenz_end: int = pair.zones.kadenz_end
    cell_b_start: int = _cell_b_start(
        pair=pair, kopf_end=kopf_end, kadenz_end=kadenz_end,
    )
    if cell_b_start < 0:
        return 0.0

    cell_b: list[int] = pair.subject_degrees[cell_b_start:kadenz_end]
    cell_b_durs: list[Fraction] = pair.subject_durations[cell_b_start:kadenz_end]

    cell_b_total: Fraction = sum(cell_b_durs, Fraction(0))
    if cell_b_total < MIN_CELL_B_DURATION:
        return 0.0

    interval_independence: float | None = _interval_independence(
        cell_a=cell_a, cell_b=cell_b,
    )
    if interval_independence is None:
        return 0.0

    rhythm_bonus: float = _rhythm_bonus(
        cell_a_durs=cell_a_durs, cell_b_durs=cell_b_durs,
    )
    return min(interval_independence + rhythm_bonus, 1.0)
