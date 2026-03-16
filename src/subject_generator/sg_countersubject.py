"""CS1 and CS2 generators: countersubject degree and duration sequences."""

import logging
import random
from fractions import Fraction

from src.domain import ResolvedBrief
from src.subject_generator.sg_constants import (
    CHORD_TONES,
    CS_MIN_NOTE_DURATION,
    VALID_DURATIONS,
)
from src.subject_generator.sg_harmony import (
    combined_safe_intervals,
    least_faulty_chord_tones,
)
from src.subject_generator.sg_layer4_fill import fill_cs_degrees
from src.subject_generator.sg_metre import (
    build_onset_list,
    degree_sounding_at,
    is_strong_beat_onset,
    nearest_valid_duration,
    split_to_valid,
)

_logger: logging.Logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# CS rhythm helpers
# ---------------------------------------------------------------------------


def _cs_note_count(
    subj_count: int,
    subject_durs_in_slot: list[Fraction],
    slot_duration: Fraction,
) -> int:
    """Compute CS note count for one slot (complementary density)."""
    if subj_count <= 1:
        return 1

    all_equal: bool = len(set(subject_durs_in_slot)) == 1
    short_threshold: Fraction = Fraction(1, 8)
    if all_equal and subject_durs_in_slot[0] <= short_threshold:
        cs_count: int = max(1, subj_count // 2)
    else:
        cs_count = subj_count * 2

    max_notes: int = max(1, int(slot_duration / CS_MIN_NOTE_DURATION))
    return min(cs_count, max_notes)


def _cs_slot_durations(
    cs_count: int,
    slot_duration: Fraction,
) -> list[Fraction]:
    """Generate CS durations for one slot using long-short pairs for interlock."""
    if cs_count == 1:
        return [nearest_valid_duration(dur=slot_duration)]

    if cs_count % 2 == 0:
        pair_dur: Fraction = slot_duration / (cs_count // 2)
        long_val: Fraction = nearest_valid_duration(
            dur=pair_dur * Fraction(3, 4),
        )
        short_val: Fraction = nearest_valid_duration(
            dur=pair_dur * Fraction(1, 4),
        )
        durations: list[Fraction] = []
        for _ in range(cs_count // 2):
            durations.append(long_val)
            durations.append(short_val)
        return durations

    equal_dur: Fraction = nearest_valid_duration(
        dur=slot_duration / cs_count,
    )
    return [equal_dur] * cs_count


def _enforce_cs_interlock(
    cs_durations: list[Fraction],
    subject_onsets: list[Fraction],
    metre: tuple[int, int],
) -> list[Fraction]:
    """Break consecutive simultaneous strong-beat attacks by swapping durations."""
    result: list[Fraction] = list(cs_durations)
    subj_strong: set[Fraction] = {
        o for o in subject_onsets
        if is_strong_beat_onset(onset=o, metre=metre)
    }

    beat_unit: Fraction = Fraction(1, metre[1])
    strong_beat_step: Fraction = beat_unit * 2

    prev_simultaneous_onset: Fraction | None = None
    fix_indices: list[int] = []

    cs_onsets: list[Fraction] = build_onset_list(durations=result)
    for i, cs_onset in enumerate(cs_onsets):
        if not is_strong_beat_onset(onset=cs_onset, metre=metre):
            continue
        if cs_onset not in subj_strong:
            prev_simultaneous_onset = None
            continue

        if (
            prev_simultaneous_onset is not None
            and cs_onset - prev_simultaneous_onset == strong_beat_step
        ):
            fix_indices.append(i)
            prev_simultaneous_onset = None
        else:
            prev_simultaneous_onset = cs_onset

    for idx in reversed(fix_indices):
        assert idx > 0, (
            f"Cannot fix CS note at index 0 (onset {cs_onsets[idx]})"
        )
        if result[idx - 1] != result[idx]:
            result[idx - 1], result[idx] = result[idx], result[idx - 1]
            new_onsets: list[Fraction] = build_onset_list(durations=result)
            new_onset: Fraction = new_onsets[idx]
            if (
                is_strong_beat_onset(onset=new_onset, metre=metre)
                and new_onset in subj_strong
            ):
                result[idx - 1], result[idx] = result[idx], result[idx - 1]
                result[idx - 1] = result[idx - 1] + result[idx]
                result[idx - 1:idx + 1] = split_to_valid(
                    dur=result[idx - 1],
                )
        else:
            result[idx - 1] = result[idx - 1] + result[idx]
            result[idx - 1:idx + 1] = split_to_valid(dur=result[idx - 1])

    return result


def _fix_cs_total_duration(
    cs_durations: list[Fraction],
    target: Fraction,
) -> list[Fraction]:
    """Adjust last CS duration so the total matches *target*."""
    result: list[Fraction] = list(cs_durations)
    if sum(result) == target:
        return result

    remainder: Fraction = target - sum(result[:-1])
    assert remainder > Fraction(0), (
        f"CS durations before last note already exceed target: "
        f"{sum(result[:-1])} > {target}"
    )
    if remainder in VALID_DURATIONS:
        result[-1] = remainder
    else:
        above: list[Fraction] = sorted(
            v for v in VALID_DURATIONS if v >= remainder
        )
        result[-1] = above[0] if above else nearest_valid_duration(
            dur=remainder,
        )
    return result


def has_leap_crossing(degrees: list[int]) -> bool:
    """True if any consecutive pair leaps across the tonic-dominant boundary."""
    for k in range(len(degrees) - 1):
        d_k: int = degrees[k]
        d_next: int = degrees[k + 1]
        lo: int = min(d_k, d_next)
        hi: int = max(d_k, d_next)
        if lo <= 3 and hi >= 6 and d_k not in (4, 5) and d_next not in (4, 5):
            return True
    return False


# ---------------------------------------------------------------------------
# CS1
# ---------------------------------------------------------------------------


def generate_cs1(
    brief: ResolvedBrief,
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    harmonic_slots: list[str],
    rng: random.Random,
) -> tuple[list[int], list[Fraction]]:
    """Generate CS1 degree and duration sequence against the subject."""
    assert len(subject_degrees) == len(subject_durations)
    assert len(brief.inversion_distances) >= 1

    safe_set: frozenset[int] = combined_safe_intervals(
        distances=brief.inversion_distances,
    )
    total_duration: Fraction = sum(subject_durations)
    n_slots: int = len(harmonic_slots)
    slot_duration: Fraction = total_duration / n_slots

    subject_onsets: list[Fraction] = build_onset_list(
        durations=subject_durations,
    )

    cs_durations: list[Fraction] = []
    for slot_idx in range(n_slots):
        slot_start: Fraction = slot_idx * slot_duration
        subj_durs_in_slot: list[Fraction] = [
            d for o, d in zip(subject_onsets, subject_durations)
            if slot_start <= o < slot_start + slot_duration
        ]
        subj_count: int = len(subj_durs_in_slot)
        cs_count: int = _cs_note_count(
            subj_count=subj_count,
            subject_durs_in_slot=subj_durs_in_slot,
            slot_duration=slot_duration,
        )
        slot_durs: list[Fraction] = _cs_slot_durations(
            cs_count=cs_count,
            slot_duration=slot_duration,
        )
        cs_durations.extend(slot_durs)

    cs_durations = _enforce_cs_interlock(
        cs_durations=cs_durations,
        subject_onsets=subject_onsets,
        metre=brief.metre,
    )

    cs_durations = _fix_cs_total_duration(
        cs_durations=cs_durations,
        target=total_duration,
    )

    for i, d in enumerate(cs_durations):
        assert d in VALID_DURATIONS, (
            f"CS1 duration[{i}] = {d} not in VALID_DURATIONS"
        )
    assert sum(cs_durations) == total_duration, (
        f"CS1 total duration {sum(cs_durations)} != subject total "
        f"{total_duration}"
    )

    cs_onsets: list[Fraction] = build_onset_list(durations=cs_durations)
    strong_indices: list[int] = []
    strong_degrees: list[int] = []

    for i, cs_onset in enumerate(cs_onsets):
        if not is_strong_beat_onset(onset=cs_onset, metre=brief.metre):
            continue
        strong_indices.append(i)
        slot_idx: int = min(
            int(cs_onset / slot_duration), n_slots - 1,
        )
        chord: str = harmonic_slots[slot_idx]
        chord_tones: frozenset[int] = CHORD_TONES[chord]

        subj_deg: int = degree_sounding_at(
            position=cs_onset,
            onsets=subject_onsets,
            degrees=subject_degrees,
        )

        candidates: list[int] = [
            d for d in chord_tones
            if (subj_deg - d) % 7 in safe_set
        ]
        if not candidates:
            _logger.warning(
                "No consonant CS1 degree at onset %s; "
                "closest chord tone used",
                cs_onset,
            )
            candidates = sorted(chord_tones)

        strong_degrees.append(rng.choice(candidates))

    assert len(strong_indices) >= 1, (
        "CS1 must have at least one strong-beat position"
    )

    cs_degrees: list[int] = fill_cs_degrees(
        strong_indices=strong_indices,
        strong_degrees=strong_degrees,
        total_notes=len(cs_durations),
        is_minor=(brief.mode == "minor"),
        rng=rng,
    )

    assert len(cs_degrees) == len(cs_durations), (
        f"CS1 produced {len(cs_degrees)} degrees but "
        f"{len(cs_durations)} durations"
    )
    return (cs_degrees, cs_durations)


# ---------------------------------------------------------------------------
# CS2
# ---------------------------------------------------------------------------


def generate_cs2(
    brief: ResolvedBrief,
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    cs1_degrees: list[int],
    cs1_durations: list[Fraction],
    harmonic_slots: list[str],
    rng: random.Random,
) -> tuple[list[int], list[Fraction]]:
    """Generate CS2 degree and duration sequence against subject and CS1."""
    assert len(brief.inversion_distances) == 2
    assert len(cs1_degrees) == len(cs1_durations)
    assert sum(cs1_durations) == sum(subject_durations), (
        f"CS1 total duration {sum(cs1_durations)} != subject total "
        f"{sum(subject_durations)}; CS1 was not generated against this subject"
    )

    d1: int = brief.inversion_distances[0]
    d2: int = brief.inversion_distances[1]
    d3: int = d2 - d1

    safe_subj_cs2: frozenset[int] = combined_safe_intervals(distances=[d2])
    safe_cs1_cs2: frozenset[int] = combined_safe_intervals(distances=[d3])

    total_duration: Fraction = sum(subject_durations)
    n_slots: int = len(harmonic_slots)
    slot_duration: Fraction = total_duration / n_slots

    subject_onsets: list[Fraction] = build_onset_list(
        durations=subject_durations,
    )
    cs1_onsets: list[Fraction] = build_onset_list(
        durations=cs1_durations,
    )

    cs2_durations: list[Fraction] = []
    for slot_idx in range(n_slots):
        slot_start: Fraction = slot_idx * slot_duration
        cs1_durs_in_slot: list[Fraction] = [
            d for o, d in zip(cs1_onsets, cs1_durations)
            if slot_start <= o < slot_start + slot_duration
        ]
        cs1_count: int = len(cs1_durs_in_slot)
        cs2_count: int = _cs_note_count(
            subj_count=cs1_count,
            subject_durs_in_slot=cs1_durs_in_slot,
            slot_duration=slot_duration,
        )
        slot_durs: list[Fraction] = _cs_slot_durations(
            cs_count=cs2_count,
            slot_duration=slot_duration,
        )
        cs2_durations.extend(slot_durs)

    all_other_onsets: list[Fraction] = sorted(
        set(subject_onsets) | set(cs1_onsets),
    )
    cs2_durations = _enforce_cs_interlock(
        cs_durations=cs2_durations,
        subject_onsets=all_other_onsets,
        metre=brief.metre,
    )

    cs2_durations = _fix_cs_total_duration(
        cs_durations=cs2_durations,
        target=total_duration,
    )

    for i, d in enumerate(cs2_durations):
        assert d in VALID_DURATIONS, (
            f"CS2 duration[{i}] = {d} not in VALID_DURATIONS"
        )
    assert sum(cs2_durations) == total_duration, (
        f"CS2 total duration {sum(cs2_durations)} != subject total "
        f"{total_duration}"
    )

    cs2_onsets: list[Fraction] = build_onset_list(durations=cs2_durations)
    strong_indices: list[int] = []
    strong_degrees: list[int] = []

    for i, cs2_onset in enumerate(cs2_onsets):
        if not is_strong_beat_onset(onset=cs2_onset, metre=brief.metre):
            continue
        strong_indices.append(i)
        slot_idx: int = min(
            int(cs2_onset / slot_duration), n_slots - 1,
        )
        chord: str = harmonic_slots[slot_idx]
        chord_tones: frozenset[int] = CHORD_TONES[chord]

        subj_deg: int = degree_sounding_at(
            position=cs2_onset,
            onsets=subject_onsets,
            degrees=subject_degrees,
        )
        cs1_deg: int = degree_sounding_at(
            position=cs2_onset,
            onsets=cs1_onsets,
            degrees=cs1_degrees,
        )

        candidates: list[int] = [
            c for c in chord_tones
            if (
                (subj_deg - c) % 7 in safe_subj_cs2
                and (cs1_deg - c) % 7 in safe_cs1_cs2
            )
        ]

        if not candidates:
            _logger.warning(
                "No fully consonant CS2 degree at onset %s; "
                "using least-faulty chord tone",
                cs2_onset,
            )
            candidates = least_faulty_chord_tones(
                chord_tones=chord_tones,
                subj_deg=subj_deg,
                cs1_deg=cs1_deg,
                safe_subj_cs2=safe_subj_cs2,
                safe_cs1_cs2=safe_cs1_cs2,
            )

        strong_degrees.append(rng.choice(candidates))

    assert len(strong_indices) >= 1, (
        "CS2 must have at least one strong-beat position"
    )

    cs2_degrees: list[int] = fill_cs_degrees(
        strong_indices=strong_indices,
        strong_degrees=strong_degrees,
        total_notes=len(cs2_durations),
        is_minor=(brief.mode == "minor"),
        rng=rng,
    )

    assert len(cs2_degrees) == len(cs2_durations), (
        f"CS2 produced {len(cs2_degrees)} degrees but "
        f"{len(cs2_durations)} durations"
    )
    return (cs2_degrees, cs2_durations)
