"""Meter inference from note patterns."""
from typing import Dict, List, Optional, Tuple
CANDIDATE_METERS = [
    (2, 4),
    (3, 4),
    (4, 4),
    (6, 8),
    (3, 8),
    (12, 8),
]
# Note: 2/2 excluded - same bar length as 4/4, choice is notational not audible
ACCENT_PATTERNS: Dict[Tuple[int, int], List[float]] = {
    (2, 2): [1.0, 0.4],
    (2, 4): [1.0, 0.3],
    (3, 4): [1.0, 0.3, 0.3],
    (3, 8): [1.0, 0.3, 0.3],
    (4, 4): [1.0, 0.3, 0.6, 0.3],
    (6, 8): [1.0, 0.2, 0.2, 0.6, 0.2, 0.2],
    (12, 8): [1.0, 0.2, 0.2, 0.5, 0.2, 0.2, 0.7, 0.2, 0.2, 0.5, 0.2, 0.2],
}
MIN_NOTES_FOR_INFERENCE = 16

def bar_length(meter: Tuple[int, int]) -> float:
    """Bar length in whole notes."""
    numerator, denominator = meter
    return numerator / (denominator / 4.0)

def beat_unit(meter: Tuple[int, int]) -> float:
    """Beat unit in whole notes."""
    _, denominator = meter
    return 4.0 / denominator

def is_suspect_time_signature(numerator: int, denominator: int) -> bool:
    """Check if a MIDI time signature is likely corrupt or unusual."""
    return (numerator, denominator) not in CANDIDATE_METERS

def _get_bass_at_offset(notes: list, offset: float, epsilon: float = 0.01) -> Optional[int]:
    """Get the lowest MIDI pitch sounding at an offset."""
    sounding = [
        n.midiNote for n in notes
        if n.Offset <= offset + epsilon and offset < n.Offset + n.Duration - epsilon
    ]
    return min(sounding) if sounding else None

def _get_bass_onsets(notes: list) -> List[Tuple[float, int]]:
    """Extract (offset, pitch_class) for each bass change."""
    if not notes:
        return []
    sorted_notes = sorted(notes, key=lambda n: n.Offset)
    result = []
    prev_bass_pc = None
    checked_offsets = set()
    for note in sorted_notes:
        if note.Offset in checked_offsets:
            continue
        checked_offsets.add(note.Offset)
        bass = _get_bass_at_offset(sorted_notes, note.Offset)
        if bass is not None:
            bass_pc = bass % 12
            if bass_pc != prev_bass_pc:
                result.append((note.Offset, bass_pc))
                prev_bass_pc = bass_pc
    return result

def _get_onset_times(notes: list) -> List[float]:
    """Extract unique onset times."""
    return sorted(set(n.Offset for n in notes))

def _get_long_notes(notes: list, threshold_ratio: float = 0.5) -> List[float]:
    """Extract onsets of notes longer than median * threshold_ratio."""
    if not notes:
        return []
    durations = sorted(n.Duration for n in notes)
    median_dur = durations[len(durations) // 2]
    threshold = median_dur * (1.0 + threshold_ratio)
    return [n.Offset for n in notes if n.Duration >= threshold]

def _get_leap_onsets(notes: list, leap_threshold: int = 5) -> List[float]:
    """Extract onsets where a melodic leap occurs."""
    if len(notes) < 2:
        return []
    sorted_notes = sorted(notes, key=lambda n: (n.Offset, -n.midiNote))
    result = []
    prev_pitch = sorted_notes[0].midiNote
    for note in sorted_notes[1:]:
        interval = abs(note.midiNote - prev_pitch)
        if interval >= leap_threshold:
            result.append(note.Offset)
        prev_pitch = note.midiNote
    return result

def _get_rest_positions(notes: list, gap_threshold: float = 0.125) -> List[float]:
    """Extract positions where gaps occur (potential phrase boundaries)."""
    if len(notes) < 2:
        return []
    sorted_notes = sorted(notes, key=lambda n: n.Offset)
    result = []
    for i in range(len(sorted_notes) - 1):
        end_current = sorted_notes[i].Offset + sorted_notes[i].Duration
        start_next = sorted_notes[i + 1].Offset
        if start_next - end_current >= gap_threshold:
            result.append(end_current)
    return result

def _position_in_bar(offset: float, bar_len: float) -> float:
    """Position within bar as fraction 0.0 to 1.0."""
    return (offset % bar_len) / bar_len

def _beat_index(offset: float, meter: Tuple[int, int]) -> int:
    """Which beat of the bar (0-indexed) does this offset fall on."""
    bar_len = bar_length(meter)
    num_beats = len(ACCENT_PATTERNS[meter])
    pos = _position_in_bar(offset, bar_len)
    return int(pos * num_beats) % num_beats

def _expected_accent(offset: float, meter: Tuple[int, int]) -> float:
    """Expected accent weight at this offset for given meter."""
    pattern = ACCENT_PATTERNS[meter]
    idx = _beat_index(offset, meter)
    return pattern[idx]

def bass_change_score(notes: list, meter: Tuple[int, int]) -> float:
    """Score: do bass changes align with strong beats."""
    bass_onsets = _get_bass_onsets(notes)
    if len(bass_onsets) < 4:
        return 0.5
    total_weight = 0.0
    for offset, _ in bass_onsets:
        total_weight += _expected_accent(offset, meter)
    max_possible = len(bass_onsets) * 1.0
    return total_weight / max_possible

def accent_alignment_score(notes: list, meter: Tuple[int, int]) -> float:
    """Score: do long notes and leaps align with strong beats."""
    long_onsets = _get_long_notes(notes)
    leap_onsets = _get_leap_onsets(notes)
    accent_onsets = list(set(long_onsets + leap_onsets))
    if len(accent_onsets) < 4:
        return 0.5
    total_weight = 0.0
    for offset in accent_onsets:
        total_weight += _expected_accent(offset, meter)
    max_possible = len(accent_onsets) * 1.0
    return total_weight / max_possible

def phrase_boundary_score(notes: list, meter: Tuple[int, int]) -> float:
    """Score: do rests/gaps align with bar boundaries."""
    rest_positions = _get_rest_positions(notes)
    if len(rest_positions) < 2:
        return 0.5
    bar_len = bar_length(meter)
    tolerance = bar_len * 0.15
    aligned_count = 0
    for pos in rest_positions:
        pos_in_bar = pos % bar_len
        near_boundary = pos_in_bar < tolerance or pos_in_bar > bar_len - tolerance
        if near_boundary:
            aligned_count += 1
    return aligned_count / len(rest_positions)

def subdivision_score(notes: list, meter: Tuple[int, int]) -> float:
    """Score: do note durations divide cleanly into beat unit."""
    if not notes:
        return 0.5
    unit = beat_unit(meter)
    clean_count = 0
    for note in notes:
        ratio = note.Duration / unit
        remainder = abs(ratio - round(ratio))
        if remainder < 0.1:
            clean_count += 1
    return clean_count / len(notes)

def periodicity_score(notes: list, meter: Tuple[int, int]) -> float:
    """Score: autocorrelation of onset density at candidate bar length."""
    onsets = _get_onset_times(notes)
    if len(onsets) < 8:
        return 0.5
    bar_len = bar_length(meter)
    bucket_size = bar_len / 8.0
    max_offset = max(onsets)
    num_buckets = int(max_offset / bucket_size) + 1
    if num_buckets < 16:
        return 0.5
    density = [0] * num_buckets
    for onset in onsets:
        bucket = int(onset / bucket_size)
        if bucket < num_buckets:
            density[bucket] += 1
    lag = int(bar_len / bucket_size)
    if lag < 1 or lag >= num_buckets // 2:
        return 0.5
    n = len(density) - lag
    if n < 8:
        return 0.5
    mean_a = sum(density[:n]) / n
    mean_b = sum(density[lag:lag + n]) / n
    var_a = sum((d - mean_a) ** 2 for d in density[:n]) / n
    var_b = sum((d - mean_b) ** 2 for d in density[lag:lag + n]) / n
    if var_a < 0.01 or var_b < 0.01:
        return 0.5
    covar = sum((density[i] - mean_a) * (density[i + lag] - mean_b) for i in range(n)) / n
    correlation = covar / ((var_a ** 0.5) * (var_b ** 0.5))
    return (correlation + 1.0) / 2.0

def infer_meter(notes: list) -> Tuple[int, int]:
    """Infer time signature from note patterns."""
    if not notes or len(notes) < MIN_NOTES_FOR_INFERENCE:
        return (4, 4)
    scores: Dict[Tuple[int, int], float] = {}
    for meter in CANDIDATE_METERS:
        bcs: float = bass_change_score(notes, meter)
        aas: float = accent_alignment_score(notes, meter)
        ps: float = periodicity_score(notes, meter)
        pbs: float = phrase_boundary_score(notes, meter)
        sc: float = subdivision_score(notes, meter)
        score = (
            0.30 * bcs +
            0.25 * aas +
            0.20 * ps +
            0.15 * pbs +
            0.10 * sc
        )
        scores[meter] = score
    # Prefer longer bars when scores are close: 4/4 over 2/4, 6/8 over 3/8
    # If doubling the bar length gives similar periodicity, prefer the longer meter
    DOUBLE_PAIRS = [((2, 4), (4, 4)), ((3, 8), (6, 8))]
    for short, long in DOUBLE_PAIRS:
        if short in scores and long in scores:
            # If long meter has decent periodicity, boost it
            if periodicity_score(notes, long) > 0.45:
                scores[long] += 0.05
    best_meter = max(scores, key=scores.get)
    return best_meter

def infer_meter_with_scores(notes: list) -> Tuple[Tuple[int, int], Dict[Tuple[int, int], float]]:
    """Infer time signature and return all candidate scores for debugging."""
    if not notes or len(notes) < MIN_NOTES_FOR_INFERENCE:
        return ((4, 4), {(4, 4): 1.0})
    scores: Dict[Tuple[int, int], float] = {}
    for meter in CANDIDATE_METERS:
        score = (
            0.30 * bass_change_score(notes, meter) +
            0.25 * accent_alignment_score(notes, meter) +
            0.20 * periodicity_score(notes, meter) +
            0.15 * phrase_boundary_score(notes, meter) +
            0.10 * subdivision_score(notes, meter)
        )
        scores[meter] = score
    best_meter = max(scores, key=scores.get)
    return (best_meter, scores)

def detailed_scores(notes: list, meter: Tuple[int, int]) -> Dict[str, float]:
    """Return individual component scores for a specific meter."""
    return {
        'bass_change': bass_change_score(notes, meter),
        'accent_alignment': accent_alignment_score(notes, meter),
        'periodicity': periodicity_score(notes, meter),
        'phrase_boundary': phrase_boundary_score(notes, meter),
        'subdivision': subdivision_score(notes, meter),
    }
