# lawcheck: vendored
"""Key segmentation algorithm for monophonic Baroque melodies.

Algorithm:
1. Per-bar KS estimation with small sliding window
2. Singleton smoothing: collapse isolated 1-bar key changes
3. Two-bar island smoothing: collapse symmetric patterns
4. Run-length compression: group consecutive bars with same key
5. Merge short segments: enforce minimum segment length
6. Apply tonic bias to first/last segments
7. Generate coarse-level segmentation by merging structural neighbors
"""
from dataclasses import dataclass
from enum import Enum
from typing import List, Optional, Tuple

from vendor.barok.datalayer.note import Note
from vendor.barok.diatonic.core.key import Key, Mode
from vendor.barok.diatonic.data.diatonicpiece import DiatonicPiece


class SegmentLevel(Enum):
    """Segmentation granularity level."""
    FINE = "fine"
    COARSE = "coarse"


@dataclass
class KeySegment:
    """Non-overlapping region in single key."""
    ID: int
    start_bar: int
    end_bar: int
    key: Key
    confidence: float
    level: SegmentLevel = SegmentLevel.FINE

    def __post_init__(self) -> None:
        assert self.start_bar >= 0, f"start_bar must be >= 0, got {self.start_bar}"
        assert self.end_bar > self.start_bar, \
            f"end_bar must be > start_bar, got {self.end_bar} <= {self.start_bar}"
        assert 0.0 <= self.confidence <= 1.0, \
            f"confidence must be in [0,1], got {self.confidence}"

    def bar_count(self) -> int:
        return self.end_bar - self.start_bar

    def __str__(self) -> str:
        return f"Segment(bars={self.start_bar}-{self.end_bar}, key={self.key}, conf={self.confidence:.2f})"


@dataclass
class SegmentationResult:
    """Two-level segmentation result."""
    fine: List[KeySegment]
    coarse: List[KeySegment]


def segment_by_key(
    piece: DiatonicPiece,
    global_key: Optional[Key] = None,
    window_size: int = 4,
    min_segment_bars: int = 3,
    tonic_bias_threshold: float = 0.15,
    coarse_merge_bars: int = 8,
    coarse_confidence_threshold: float = 0.75
) -> SegmentationResult:
    """Segment piece into local keys using smoothed Krumhansl-Schmuckler.

    Args:
        piece: Piece to segment
        global_key: Known global tonic (e.g. from transposition), or None to infer
        window_size: Window size in bars for KS estimation (default 4)
        min_segment_bars: Minimum bars for valid modulation (default 3)
        tonic_bias_threshold: Confidence difference to override first/last with tonic (default 0.15)
        coarse_merge_bars: Maximum bars to merge in coarse segmentation (default 8)
        coarse_confidence_threshold: Maximum confidence to merge in coarse segmentation (default 0.75)

    Returns:
        SegmentationResult with fine and coarse segmentations
    """
    bars: List[List[Note]] = piece.notes_by_bar()
    if not bars:
        return SegmentationResult(fine=[], coarse=[])
    bar_keys: List[Key]
    bar_confidences: List[float]
    bar_keys, bar_confidences = _estimate_bar_keys(bars, window_size)
    _smooth_singleton_bars(bar_keys, bar_confidences)
    _smooth_two_bar_islands(bar_keys, bar_confidences)
    segments: List[KeySegment] = _compress_to_segments(
        piece.ID,
        bar_keys,
        bar_confidences,
        SegmentLevel.FINE
    )
    segments = _merge_short_segments(segments, min_segment_bars)
    if global_key is None and len(segments) > 0:
        global_key = segments[-1].key
    if global_key is not None and len(segments) > 0:
        segments = _apply_tonic_bias(
            segments,
            global_key,
            tonic_bias_threshold
        )
    coarse_segments: List[KeySegment] = _generate_coarse_segmentation(
        segments,
        coarse_merge_bars,
        coarse_confidence_threshold
    )
    return SegmentationResult(fine=segments, coarse=coarse_segments)


def _estimate_bar_keys(
    bars: List[List[Note]],
    window_size: int
) -> Tuple[List[Key], List[float]]:
    """Estimate key for each bar using sliding window KS."""
    bar_keys: List[Key] = []
    bar_confidences: List[float] = []
    for i in range(len(bars)):
        half_window: int = window_size // 2
        start_bar: int = max(0, i - half_window)
        end_bar: int = min(len(bars), i + half_window + 1)
        window_pitches: List[int] = []
        for bar_idx in range(start_bar, end_bar):
            for note in bars[bar_idx]:
                window_pitches.append(note.midiNote)
        if not window_pitches:
            if i > 0:
                bar_keys.append(bar_keys[-1])
                bar_confidences.append(bar_confidences[-1])
            else:
                bar_keys.append(Key(0, Mode.MAJOR))
                bar_confidences.append(0.0)
        else:
            key: Key
            confidence: float
            key, confidence = Key.krumhansl_schmuckler(window_pitches)
            bar_keys.append(key)
            bar_confidences.append(confidence)
    return bar_keys, bar_confidences


def _smooth_singleton_bars(
    bar_keys: List[Key],
    bar_confidences: List[float]
) -> None:
    """Smooth isolated single-bar key changes (CCCGCCC -> CCCCCCC).

    Modifies bar_keys and bar_confidences in place.
    """
    n: int = len(bar_keys)
    if n < 3:
        return
    for i in range(1, n - 1):
        if (bar_keys[i] != bar_keys[i - 1] and
            bar_keys[i] != bar_keys[i + 1] and
            bar_keys[i - 1] == bar_keys[i + 1]):
            bar_keys[i] = bar_keys[i - 1]
            bar_confidences[i] = bar_confidences[i - 1]


def _smooth_two_bar_islands(
    bar_keys: List[Key],
    bar_confidences: List[float]
) -> None:
    """Smooth symmetric two-bar islands (CCCGGCCC -> CCCCCCC).

    Modifies bar_keys and bar_confidences in place.
    """
    n: int = len(bar_keys)
    if n < 4:
        return
    for i in range(1, n - 2):
        if (bar_keys[i] == bar_keys[i + 1] and
            bar_keys[i] != bar_keys[i - 1] and
            bar_keys[i] != bar_keys[i + 2] and
            bar_keys[i - 1] == bar_keys[i + 2]):
            bar_keys[i] = bar_keys[i - 1]
            bar_keys[i + 1] = bar_keys[i - 1]
            bar_confidences[i] = bar_confidences[i - 1]
            bar_confidences[i + 1] = bar_confidences[i - 1]


def _compress_to_segments(
    piece_id: int,
    bar_keys: List[Key],
    bar_confidences: List[float],
    level: SegmentLevel
) -> List[KeySegment]:
    """Compress consecutive bars with same key into segments."""
    if not bar_keys:
        return []
    segments: List[KeySegment] = []
    current_key: Key = bar_keys[0]
    current_start: int = 0
    current_sum_conf: float = bar_confidences[0]
    current_count: int = 1
    for i in range(1, len(bar_keys)):
        if bar_keys[i] == current_key:
            current_sum_conf += bar_confidences[i]
            current_count += 1
        else:
            mean_conf: float = current_sum_conf / current_count
            segments.append(KeySegment(
                ID=piece_id,
                start_bar=current_start,
                end_bar=i,
                key=current_key,
                confidence=mean_conf,
                level=level
            ))
            current_key = bar_keys[i]
            current_start = i
            current_sum_conf = bar_confidences[i]
            current_count = 1
    mean_conf: float = current_sum_conf / current_count
    segments.append(KeySegment(
        ID=piece_id,
        start_bar=current_start,
        end_bar=len(bar_keys),
        key=current_key,
        confidence=mean_conf,
        level=level
    ))
    return segments


def _merge_short_segments(
    segments: List[KeySegment],
    min_segment_bars: int
) -> List[KeySegment]:
    """Merge segments shorter than minimum into adjacent segments.

    Priority: merge into neighbor with matching key in broader context,
    then by higher confidence.
    """
    if not segments:
        return []
    if len(segments) == 1:
        return segments
    merged: List[KeySegment] = []
    i: int = 0
    while i < len(segments):
        seg: KeySegment = segments[i]
        if seg.bar_count() >= min_segment_bars:
            merged.append(seg)
            i += 1
            continue
        can_merge_left: bool = len(merged) > 0
        can_merge_right: bool = i + 1 < len(segments)
        if not can_merge_left and not can_merge_right:
            merged.append(seg)
            i += 1
            continue
        if can_merge_left and can_merge_right:
            left_seg: KeySegment = merged[-1]
            right_seg: KeySegment = segments[i + 1]
            left_key_match: bool = left_seg.key == seg.key
            right_key_match: bool = right_seg.key == seg.key
            if left_key_match and not right_key_match:
                merged[-1] = _extend_segment_right(left_seg, seg)
            elif right_key_match and not left_key_match:
                segments[i + 1] = _extend_segment_left(seg, right_seg)
            elif left_seg.confidence >= right_seg.confidence:
                merged[-1] = _extend_segment_right(left_seg, seg)
            else:
                segments[i + 1] = _extend_segment_left(seg, right_seg)
        elif can_merge_left:
            merged[-1] = _extend_segment_right(merged[-1], seg)
        elif can_merge_right:
            segments[i + 1] = _extend_segment_left(seg, segments[i + 1])
        i += 1
    return merged


def _apply_tonic_bias(
    segments: List[KeySegment],
    global_key: Key,
    threshold: float
) -> List[KeySegment]:
    """Apply tonic bias to first and last segments.
    
    If first or last segment differs from global tonic but is closely related
    (perfect fifth or parallel mode), and confidence difference is small,
    force it to global tonic.
    
    Args:
        segments: List of segments
        global_key: Known global tonic
        threshold: Maximum confidence difference to apply bias
        
    Returns:
        Modified segment list
    """
    if not segments or len(segments) < 1:
        return segments
    result: List[KeySegment] = segments.copy()
    first_seg: KeySegment = result[0]
    last_seg: KeySegment = result[-1]
    if first_seg.key != global_key:
        if _is_closely_related(first_seg.key, global_key):
            can_bias: bool = True
            if len(result) > 1:
                next_seg: KeySegment = result[1]
                if next_seg.key == global_key and next_seg.confidence > first_seg.confidence:
                    conf_diff: float = next_seg.confidence - first_seg.confidence
                    if conf_diff <= threshold:
                        can_bias = True
                    else:
                        can_bias = False
                else:
                    can_bias = abs(first_seg.confidence - last_seg.confidence) <= threshold
            if can_bias:
                result[0] = KeySegment(
                    ID=first_seg.ID,
                    start_bar=first_seg.start_bar,
                    end_bar=first_seg.end_bar,
                    key=global_key,
                    confidence=first_seg.confidence,
                    level=first_seg.level
                )
    if len(result) > 1 and last_seg.key != global_key:
        if _is_closely_related(last_seg.key, global_key):
            prev_seg: KeySegment = result[-2]
            can_bias: bool = True
            if prev_seg.key == global_key and prev_seg.confidence > last_seg.confidence:
                conf_diff: float = prev_seg.confidence - last_seg.confidence
                if conf_diff <= threshold:
                    can_bias = True
                else:
                    can_bias = False
            else:
                can_bias = abs(last_seg.confidence - first_seg.confidence) <= threshold
            if can_bias:
                result[-1] = KeySegment(
                    ID=last_seg.ID,
                    start_bar=last_seg.start_bar,
                    end_bar=last_seg.end_bar,
                    key=global_key,
                    confidence=last_seg.confidence,
                    level=last_seg.level
                )
    return result


def _is_closely_related(key1: Key, key2: Key) -> bool:
    """Check if two keys are closely related (fifth or parallel mode).
    
    Args:
        key1: First key
        key2: Second key
        
    Returns:
        True if keys are perfect fifth apart or parallel modes
    """
    if key1.tonic == key2.tonic:
        return True
    tonic_diff: int = (key1.tonic - key2.tonic) % 12
    if tonic_diff == 5 or tonic_diff == 7:
        return True
    return False


def _generate_coarse_segmentation(
    fine_segments: List[KeySegment],
    max_merge_bars: int,
    max_merge_confidence: float
) -> List[KeySegment]:
    """Generate coarse-level segmentation by merging structural neighbors.
    
    Merges segments that are:
    1. Same tonic, different mode (C major/minor)
    2. Short (<= max_merge_bars) with low confidence (<= max_merge_confidence)
       between two segments of same key
    3. Brief dominant excursions between tonic segments
    
    Args:
        fine_segments: Fine-level segments
        max_merge_bars: Maximum bars to consider for merging
        max_merge_confidence: Maximum confidence to consider for merging
        
    Returns:
        Coarse-level segment list
    """
    if not fine_segments:
        return []
    if len(fine_segments) == 1:
        seg: KeySegment = fine_segments[0]
        return [KeySegment(
            ID=seg.ID,
            start_bar=seg.start_bar,
            end_bar=seg.end_bar,
            key=seg.key,
            confidence=seg.confidence,
            level=SegmentLevel.COARSE
        )]
    coarse: List[KeySegment] = []
    i: int = 0
    while i < len(fine_segments):
        current: KeySegment = fine_segments[i]
        merged_segments: List[KeySegment] = [current]
        j: int = i + 1
        while j < len(fine_segments):
            next_seg: KeySegment = fine_segments[j]
            should_merge: bool = False
            if _same_tonic_different_mode(current.key, next_seg.key):
                should_merge = True
            elif (j + 1 < len(fine_segments) and
                  next_seg.bar_count() <= max_merge_bars and
                  next_seg.confidence <= max_merge_confidence):
                after_next: KeySegment = fine_segments[j + 1]
                if current.key == after_next.key:
                    should_merge = True
                elif _is_dominant_of(next_seg.key, current.key):
                    should_merge = True
            if should_merge:
                merged_segments.append(next_seg)
                j += 1
            else:
                break
        merged_key: Key = _select_representative_key(merged_segments)
        total_bars: int = sum(s.bar_count() for s in merged_segments)
        weighted_conf: float = sum(
            s.confidence * s.bar_count() for s in merged_segments
        ) / total_bars
        coarse_seg: KeySegment = KeySegment(
            ID=merged_segments[0].ID,
            start_bar=merged_segments[0].start_bar,
            end_bar=merged_segments[-1].end_bar,
            key=merged_key,
            confidence=weighted_conf,
            level=SegmentLevel.COARSE
        )
        coarse.append(coarse_seg)
        i = j
    return coarse


def _same_tonic_different_mode(key1: Key, key2: Key) -> bool:
    """Check if keys share tonic but differ in mode."""
    return key1.tonic == key2.tonic and key1.mode != key2.mode


def _is_dominant_of(key1: Key, key2: Key) -> bool:
    """Check if key1 is the dominant of key2."""
    dominant_tonic: int = (key2.tonic + 7) % 12
    return key1.tonic == dominant_tonic and key1.mode == key2.mode


def _select_representative_key(segments: List[KeySegment]) -> Key:
    """Select representative key from merged segments.
    
    Prefers major over minor, and longest/highest-confidence segment.
    
    Args:
        segments: Segments to merge
        
    Returns:
        Representative key
    """
    if len(segments) == 1:
        return segments[0].key
    by_bars: KeySegment = max(segments, key=lambda s: s.bar_count())
    by_conf: KeySegment = max(segments, key=lambda s: s.confidence)
    if by_bars.key == by_conf.key:
        return by_bars.key
    if by_bars.key.mode == Mode.MAJOR and by_conf.key.mode == Mode.MINOR:
        if by_bars.key.tonic == by_conf.key.tonic:
            return by_bars.key
    return by_bars.key


def _extend_segment_right(
    left: KeySegment,
    right: KeySegment
) -> KeySegment:
    """Extend left segment to absorb right segment."""
    assert left.end_bar == right.start_bar
    left_bars: int = left.bar_count()
    right_bars: int = right.bar_count()
    total_bars: int = left_bars + right_bars
    weighted_conf: float = (
        left.confidence * left_bars +
        right.confidence * right_bars
    ) / total_bars
    return KeySegment(
        ID=left.ID,
        start_bar=left.start_bar,
        end_bar=right.end_bar,
        key=left.key,
        confidence=weighted_conf,
        level=left.level
    )


def _extend_segment_left(
    left: KeySegment,
    right: KeySegment
) -> KeySegment:
    """Extend right segment to absorb left segment."""
    assert left.end_bar == right.start_bar
    left_bars: int = left.bar_count()
    right_bars: int = right.bar_count()
    total_bars: int = left_bars + right_bars
    weighted_conf: float = (
        left.confidence * left_bars +
        right.confidence * right_bars
    ) / total_bars
    return KeySegment(
        ID=right.ID,
        start_bar=left.start_bar,
        end_bar=right.end_bar,
        key=right.key,
        confidence=weighted_conf,
        level=right.level
    )
