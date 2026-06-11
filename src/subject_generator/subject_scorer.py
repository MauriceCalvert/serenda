import logging
from fractions import Fraction

from common.domain import (
    GeneratedSubjectPair,
    IntervalPoint,
    ResolvedBrief,
    SubjectScore,
    VoiceEvent,
)
from subject_generator.subject_checker import (
    CHECKER_CS_REGISTER,
    CHECKER_LEAD_REGISTER,
    build_voice_events,
    compute_interval_sequence,
    detect_parallel_faults,
    find_common_offsets,
)
from subject_generator.sg_constants import CHORD_TONES, tunable_floats


_logger: logging.Logger = logging.getLogger(__name__)


def _km_stretto_offset(pair: GeneratedSubjectPair) -> Fraction:
    """Derive stretto offset from the kopfmotiv zone of a generated subject."""
    return sum(pair.subject_durations[:pair.zones.kopfmotiv_end], Fraction(0))


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# Weight vectors load from data/rules/sg_tunables.yaml (A001).
FUGUE_WEIGHTS: tuple[float, ...] = tunable_floats(name="fugue_weights", count=6)
# Priority: stretto_viability, inversion_consonance, tonal_answer_compat,
#           cell_independence, melodic_quality, cell_sequenceability

INVENTION_WEIGHTS: tuple[float, ...] = tunable_floats(
    name="invention_weights", count=6,
)
# Priority: cell_sequenceability, inversion_consonance, harmonic_clarity,
#           cell_independence, melodic_quality, stretto_viability

MIN_CELL_B_LENGTH: Fraction = Fraction(1, 4)
MIN_INDEPENDENCE_THRESHOLD: float = 0.50

# Melodic quality penalty constants.
MELODIC_PENALTY_PER_FAULT: float = 0.1
MAX_CONSECUTIVE_SAME_DIR_STEPS: int = 4
MIN_RANGE_SEMITONES: int = 4

# Semitone tables for range calculation.
_MAJOR_SEMITONES: dict[int, int] = {1: 0, 2: 2, 3: 4, 4: 5, 5: 7, 6: 9, 7: 11}
_MINOR_SEMITONES: dict[int, int] = {1: 0, 2: 2, 3: 3, 4: 5, 5: 7, 6: 8, 7: 10}

# Consonant interval classes for inversion checking.
_CONSONANT_INTERVAL_CLASSES: frozenset[int] = frozenset({0, 2, 4, 5})

# Sequenceability transposition intervals (diatonic steps).
SEQ_THIRD: int = 2
SEQ_FIFTH: int = 4


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _bar_length(metre: tuple[int, int]) -> Fraction:
    """Return bar duration in whole-note units."""
    return Fraction(metre[0], metre[1])


def _strong_beat_onsets(
    total_duration: Fraction,
    metre: tuple[int, int],
) -> list[Fraction]:
    """Return all strong-beat onsets from 0 up to total_duration.

    In 4/4, beats 1 and 3 of each bar -> offsets 0, 1/2, 1, 3/2, ...
    """
    bl: Fraction = _bar_length(metre=metre)
    beat_unit: Fraction = Fraction(1, metre[1])
    result: list[Fraction] = []
    onset: Fraction = Fraction(0)
    # Guard: iteration count limited by total duration / beat unit.
    max_iterations: int = int(total_duration / beat_unit) + 2
    iteration: int = 0
    while onset < total_duration:
        assert iteration < max_iterations, (
            f"_strong_beat_onsets exceeded max_iterations {max_iterations}"
        )
        iteration += 1
        bar_offset: Fraction = onset % bl
        beat_pos: Fraction = bar_offset / beat_unit
        if beat_pos == int(beat_pos) and int(beat_pos) % 2 == 0:
            result.append(onset)
        onset = onset + beat_unit
    return result


def _safe_intervals_for_distance(dist: int) -> frozenset[int]:
    """Return interval classes safe at inversion distance *dist*."""
    safe: set[int] = set()
    for i in range(7):
        inv: int = (dist - i) % 7
        if i in _CONSONANT_INTERVAL_CLASSES and inv in _CONSONANT_INTERVAL_CLASSES:
            safe.add(i)
    return frozenset(safe)


def _combined_safe_intervals(distances: list[int]) -> frozenset[int]:
    """Intersection of safe sets across all inversion distances."""
    if not distances:
        return _CONSONANT_INTERVAL_CLASSES
    result: frozenset[int] = _safe_intervals_for_distance(dist=distances[0])
    for d in distances[1:]:
        result = result & _safe_intervals_for_distance(dist=d)
    return result


def _derive_genre_type(brief: ResolvedBrief) -> str:
    """Derive genre type from brief.stretto."""
    if brief.stretto in ("required", "expected"):
        return "fugue"
    return "invention"


def _semitone_for_degree(degree: int, mode: str) -> int:
    """Semitone offset from tonic for a diatonic degree."""
    table: dict[int, int] = _MAJOR_SEMITONES if mode == "major" else _MINOR_SEMITONES
    return table[degree]


# ---------------------------------------------------------------------------
# Component scorers
# ---------------------------------------------------------------------------

def score_stretto_viability(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> float:
    """Return 1.0 if Kopfmotiv passes stretto checks, else 0.0."""
    if brief.stretto == "none":
        return 1.0

    kopf_end: int = pair.zones.kopfmotiv_end
    kopf_degrees: list[int] = pair.subject_degrees[:kopf_end]
    kopf_durations: list[Fraction] = pair.subject_durations[:kopf_end]

    # Subject vs subject stretto.
    events_leader: list[VoiceEvent] = build_voice_events(
        degrees=kopf_degrees,
        durations=kopf_durations,
        onset_offset=Fraction(0),
        key=pair.home_key,
        reference_reg=CHECKER_LEAD_REGISTER,
    )
    events_follower: list[VoiceEvent] = build_voice_events(
        degrees=kopf_degrees,
        durations=kopf_durations,
        onset_offset=_km_stretto_offset(pair=pair),
        key=pair.home_key,
        reference_reg=CHECKER_CS_REGISTER,
    )
    common: list[Fraction] = find_common_offsets(
        events_a=events_leader,
        events_b=events_follower,
    )
    if common:
        points: list[IntervalPoint] = compute_interval_sequence(
            events_a=events_leader,
            events_b=events_follower,
            common_offsets=common,
        )
        faults = detect_parallel_faults(
            points=points,
            treatment="stretto",
            key=pair.home_key,
            stretto_offset=_km_stretto_offset(pair=pair),
        )
        if faults:
            return 0.0

    # Subject vs tonal answer stretto.
    answer_kopf_degrees: list[int] = pair.answer_degrees[:kopf_end]
    answer_kopf_durations: list[Fraction] = pair.answer_durations[:kopf_end]
    events_answer: list[VoiceEvent] = build_voice_events(
        degrees=answer_kopf_degrees,
        durations=answer_kopf_durations,
        onset_offset=_km_stretto_offset(pair=pair),
        key=pair.home_key,
        reference_reg=CHECKER_CS_REGISTER,
    )
    common_ans: list[Fraction] = find_common_offsets(
        events_a=events_leader,
        events_b=events_answer,
    )
    if common_ans:
        points_ans: list[IntervalPoint] = compute_interval_sequence(
            events_a=events_leader,
            events_b=events_answer,
            common_offsets=common_ans,
        )
        faults_ans = detect_parallel_faults(
            points=points_ans,
            treatment="stretto",
            key=pair.home_key,
            stretto_offset=_km_stretto_offset(pair=pair),
        )
        if faults_ans:
            return 0.0

    return 1.0


def score_inversion_consonance(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> float:
    """Fraction of strong-beat positions consonant at all inversion distances."""
    total_dur: Fraction = sum(pair.subject_durations, Fraction(0))
    strong_onsets: list[Fraction] = _strong_beat_onsets(
        total_duration=total_dur,
        metre=brief.metre,
    )
    if not strong_onsets:
        return 1.0

    safe_set: frozenset[int] = _combined_safe_intervals(
        distances=brief.inversion_distances,
    )

    # Map onset to degree index.
    consonant_count: int = 0
    total_strong: int = 0
    onset_acc: Fraction = Fraction(0)
    degree_by_onset: dict[Fraction, int] = {}
    for i, dur in enumerate(pair.subject_durations):
        degree_by_onset[onset_acc] = pair.subject_degrees[i]
        onset_acc = onset_acc + dur

    for s_onset in strong_onsets:
        # Find degree sounding at this onset.
        degree: int | None = None
        cum: Fraction = Fraction(0)
        for i, dur in enumerate(pair.subject_durations):
            if cum <= s_onset < cum + dur:
                degree = pair.subject_degrees[i]
                break
            cum = cum + dur
        if degree is None:
            continue
        total_strong += 1
        if ((degree - 1) % 7) in safe_set:
            consonant_count += 1

    if total_strong == 0:
        return 1.0
    return consonant_count / total_strong


def score_tonal_answer_compat(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
    genre_type: str,
) -> float:
    """Score tonal answer compatibility (fugue) or harmonic clarity (invention)."""
    if genre_type == "fugue":
        # Check tonal answer Kopfmotiv vs subject Kopfmotiv stretto.
        kopf_end: int = pair.zones.kopfmotiv_end
        kopf_degrees: list[int] = pair.subject_degrees[:kopf_end]
        kopf_durations: list[Fraction] = pair.subject_durations[:kopf_end]
        answer_kopf: list[int] = pair.answer_degrees[:kopf_end]
        answer_kopf_dur: list[Fraction] = pair.answer_durations[:kopf_end]

        events_subj: list[VoiceEvent] = build_voice_events(
            degrees=kopf_degrees,
            durations=kopf_durations,
            onset_offset=Fraction(0),
            key=pair.home_key,
            reference_reg=CHECKER_LEAD_REGISTER,
        )
        events_ans: list[VoiceEvent] = build_voice_events(
            degrees=answer_kopf,
            durations=answer_kopf_dur,
            onset_offset=_km_stretto_offset(pair=pair),
            key=pair.home_key,
            reference_reg=CHECKER_CS_REGISTER,
        )
        common: list[Fraction] = find_common_offsets(
            events_a=events_subj,
            events_b=events_ans,
        )
        if not common:
            return 1.0
        points: list[IntervalPoint] = compute_interval_sequence(
            events_a=events_subj,
            events_b=events_ans,
            common_offsets=common,
        )
        faults = detect_parallel_faults(
            points=points,
            treatment="stretto",
            key=pair.home_key,
            stretto_offset=_km_stretto_offset(pair=pair),
        )
        return 0.0 if faults else 1.0
    else:
        # Invention: harmonic clarity.
        total_dur: Fraction = sum(pair.subject_durations, Fraction(0))
        strong_onsets: list[Fraction] = _strong_beat_onsets(
            total_duration=total_dur,
            metre=brief.metre,
        )
        if not strong_onsets:
            return 1.0

        # Determine the harmony at each bar.
        bl: Fraction = _bar_length(metre=brief.metre)
        chord_tone_count: int = 0
        total_strong: int = 0

        for s_onset in strong_onsets:
            # Find degree sounding at this onset.
            degree: int | None = None
            cum: Fraction = Fraction(0)
            for i, dur in enumerate(pair.subject_durations):
                if cum <= s_onset < cum + dur:
                    degree = pair.subject_degrees[i]
                    break
                cum = cum + dur
            if degree is None:
                continue

            total_strong += 1
            # Determine bar index for harmonic annotation.
            # Use the GeneratedSubjectPair -- it doesn't have harmonic_annotation.
            # For invention mode, check if degree is a chord tone of I or V
            # based on position in the bar.
            bar_idx: int = int(s_onset / bl)
            # Default to I for first bar, V for subsequent bars.
            if bar_idx == 0:
                chord = "I" if brief.mode == "major" else "i"
            else:
                chord = "V" if brief.mode == "major" else "v"
            if chord in CHORD_TONES and degree in CHORD_TONES[chord]:
                chord_tone_count += 1

        if total_strong == 0:
            return 1.0
        return chord_tone_count / total_strong


def score_cell_independence(
    pair: GeneratedSubjectPair,
) -> float:
    """Measure independence between Kopfmotiv (cell A) and secondary cell (cell B)."""
    kopf_end: int = pair.zones.kopfmotiv_end
    cell_a: list[int] = pair.subject_degrees[:kopf_end]
    cell_a_durs: list[Fraction] = pair.subject_durations[:kopf_end]

    # Extract cell B: from fortspinnung_end backwards to a strong-beat boundary.
    fort_end: int = pair.zones.fortspinnung_end
    kadenz_end: int = pair.zones.kadenz_end

    # Cell B = degrees[boundary:kadenz_end] where boundary is the last note
    # whose onset falls on a strong beat, searching backwards from kadenz_end.
    # For simplicity with GeneratedSubjectPair, we need metre info.
    # Use pair.metre.
    bl: Fraction = _bar_length(metre=pair.metre)
    beat_unit: Fraction = Fraction(1, pair.metre[1])

    cell_b_start: int = -1
    for idx in range(kadenz_end - 1, kopf_end, -1):
        onset: Fraction = sum(pair.subject_durations[:idx], Fraction(0))
        bar_offset: Fraction = onset % bl
        beat_pos: Fraction = bar_offset / beat_unit
        if beat_pos == int(beat_pos) and int(beat_pos) % 2 == 0:
            cell_b_start = idx
            break

    if cell_b_start < 0:
        return 0.0

    cell_b: list[int] = pair.subject_degrees[cell_b_start:kadenz_end]
    cell_b_durs: list[Fraction] = pair.subject_durations[cell_b_start:kadenz_end]

    cell_b_total: Fraction = sum(cell_b_durs, Fraction(0))
    if cell_b_total < MIN_CELL_B_LENGTH:
        return 0.0

    # Interval independence.
    min_len: int = min(len(cell_a), len(cell_b))
    if min_len <= 1:
        return 0.0

    diff_count: int = 0
    compare_len: int = min_len - 1
    for i in range(compare_len):
        interval_a: int = cell_a[i + 1] - cell_a[i] if i + 1 < len(cell_a) else 0
        interval_b: int = cell_b[i + 1] - cell_b[i] if i + 1 < len(cell_b) else 0
        if interval_a != interval_b:
            diff_count += 1

    interval_independence: float = diff_count / compare_len if compare_len > 0 else 0.0

    # Rhythm bonus: check if most common duration differs.
    rhythm_bonus: float = 0.0
    if cell_a_durs and cell_b_durs:
        from collections import Counter
        most_common_a: Fraction = Counter(cell_a_durs).most_common(1)[0][0]
        most_common_b: Fraction = Counter(cell_b_durs).most_common(1)[0][0]
        if most_common_a != most_common_b:
            rhythm_bonus = 0.2

    return min(interval_independence + rhythm_bonus, 1.0)


def score_melodic_quality(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> float:
    """Heuristic melodic quality score. Penalises augmented intervals, consecutive leaps, etc."""
    penalties: int = 0
    degrees: list[int] = pair.subject_degrees
    mode: str = brief.mode

    # Check intervals.
    LEAP_THRESHOLD: int = 3  # diatonic steps; fourth or larger
    consecutive_same_dir: int = 0
    prev_dir: int = 0

    for i in range(1, len(degrees)):
        d_prev: int = degrees[i - 1]
        d_curr: int = degrees[i]
        interval_diatonic: int = d_curr - d_prev

        # Direction.
        if interval_diatonic > 0:
            curr_dir = 1
        elif interval_diatonic < 0:
            curr_dir = -1
        else:
            curr_dir = 0

        # Consecutive same-direction steps (monotony).
        if curr_dir != 0 and curr_dir == prev_dir:
            consecutive_same_dir += 1
        else:
            consecutive_same_dir = 1 if curr_dir != 0 else 0

        if consecutive_same_dir > MAX_CONSECUTIVE_SAME_DIR_STEPS:
            penalties += 1
            consecutive_same_dir = 0

        # Augmented/diminished interval check.
        st_prev: int = _semitone_for_degree(degree=d_prev, mode=mode)
        st_curr: int = _semitone_for_degree(degree=d_curr, mode=mode)
        semitone_interval: int = abs(st_curr - st_prev)
        abs_diatonic: int = abs(interval_diatonic)

        # Augmented second: 3 semitones for 1 diatonic step.
        if abs_diatonic == 1 and semitone_interval == 3:
            # Check if resolved by step.
            if i + 1 < len(degrees):
                next_interval: int = abs(degrees[i + 1] - d_curr)
                if next_interval > 1:
                    penalties += 1
            else:
                penalties += 1

        # Consecutive same-direction leaps of a fourth or larger.
        if abs_diatonic >= LEAP_THRESHOLD and i >= 2:
            prev_interval_diatonic: int = degrees[i - 1] - degrees[i - 2]
            if abs(prev_interval_diatonic) >= LEAP_THRESHOLD:
                prev_leap_dir: int = 1 if prev_interval_diatonic > 0 else -1
                if prev_leap_dir == curr_dir:
                    penalties += 1

        prev_dir = curr_dir

    # Range check.
    semitones_all: list[int] = [
        _semitone_for_degree(degree=d, mode=mode) for d in degrees
    ]
    pitch_range: int = max(semitones_all) - min(semitones_all)
    if pitch_range < MIN_RANGE_SEMITONES:
        penalties += 1

    result: float = max(1.0 - penalties * MELODIC_PENALTY_PER_FAULT, 0.0)
    return result


def score_cell_sequenceability(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> float:
    """Assess whether cell A can be transposed by third and fifth without parallel faults."""
    kopf_end: int = pair.zones.kopfmotiv_end
    cell_degrees: list[int] = pair.subject_degrees[:kopf_end]
    cell_durations: list[Fraction] = pair.subject_durations[:kopf_end]

    clean_count: int = 0
    for t in (SEQ_THIRD, SEQ_FIFTH):
        transposed: list[int] = [((d - 1 + t) % 7) + 1 for d in cell_degrees]
        events_a: list[VoiceEvent] = build_voice_events(
            degrees=cell_degrees,
            durations=cell_durations,
            onset_offset=Fraction(0),
            key=pair.home_key,
            reference_reg=CHECKER_LEAD_REGISTER,
        )
        events_b: list[VoiceEvent] = build_voice_events(
            degrees=transposed,
            durations=cell_durations,
            onset_offset=Fraction(0),
            key=pair.home_key,
            reference_reg=CHECKER_CS_REGISTER,
        )
        common: list[Fraction] = find_common_offsets(
            events_a=events_a,
            events_b=events_b,
        )
        if not common:
            clean_count += 1
            continue
        points: list[IntervalPoint] = compute_interval_sequence(
            events_a=events_a,
            events_b=events_b,
            common_offsets=common,
        )
        faults = detect_parallel_faults(
            points=points,
            treatment="sequence",
            key=pair.home_key,
            stretto_offset=None,
        )
        if not faults:
            clean_count += 1

    if clean_count == 2:
        return 1.0
    if clean_count == 1:
        return 0.5
    return 0.0


# ---------------------------------------------------------------------------
# Main scorer
# ---------------------------------------------------------------------------

def score(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> SubjectScore:
    """Score a GeneratedSubjectPair using per-genre weight tables."""
    genre_type: str = _derive_genre_type(brief=brief)

    sv: float = score_stretto_viability(pair=pair, brief=brief)
    ic: float = score_inversion_consonance(pair=pair, brief=brief)
    ci: float = score_cell_independence(pair=pair)
    mq: float = score_melodic_quality(pair=pair, brief=brief)
    cs: float = score_cell_sequenceability(pair=pair, brief=brief)
    ta: float = score_tonal_answer_compat(
        pair=pair,
        brief=brief,
        genre_type=genre_type,
    )

    if genre_type == "fugue":
        weights: tuple[float, ...] = FUGUE_WEIGHTS
        components: tuple[float, ...] = (sv, ic, ta, ci, mq, cs)
    else:
        weights = INVENTION_WEIGHTS
        components = (cs, ic, ta, ci, mq, sv)

    overall: float = sum(
        w * c for w, c in zip(weights, components)
    )

    return SubjectScore(
        stretto_viability=sv,
        inversion_consonance=ic,
        tonal_answer_compat=ta,
        cell_independence=ci,
        melodic_quality=mq,
        cell_sequenceability=cs,
        overall=overall,
        genre_type=genre_type,
    )
