# lawcheck: vendored
"""SIATEC pattern discovery for diatonic sequences."""
from dataclasses import dataclass
from typing import Dict, List, Set, Tuple
from vendor.barok.diatonic.core.note import DiatonicNote
from vendor.barok.diatonic.core.pattern import DiatonicPattern


@dataclass
class PatternOccurrence:
    """Single occurrence of a pattern in a piece."""
    piece_id: int
    segment_id: int
    start_index: int
    end_index: int
    start_offset: float
    end_offset: float


@dataclass
class DiscoveredPattern:
    """Pattern discovered by SIATEC with occurrence information."""
    pattern: DiatonicPattern
    occurrences: List[PatternOccurrence]
    
    @property
    def frequency(self) -> int:
        return len(self.occurrences)


class SIATEC:
    """SIATEC algorithm for diatonic pattern discovery.
    
    Finds all maximal repeated patterns in a diatonic note sequence.
    Works on scale degree intervals (diatonic representation).
    """
    
    def __init__(
        self,
        min_length: int = 4,
        max_length: int = 32,
        min_occurrences: int = 2
    ) -> None:
        assert min_length >= 2
        assert max_length >= min_length
        assert min_occurrences >= 2
        self.min_length = min_length
        self.max_length = max_length
        self.min_occurrences = min_occurrences
    
    def analyze(
        self,
        notes: List[DiatonicNote],
        piece_id: int,
        segment_id: int
    ) -> List[DiscoveredPattern]:
        """Find all maximal patterns in note sequence.
        
        Args:
            notes: Diatonic notes in sequence
            piece_id: Piece identifier
            segment_id: Key segment identifier
            
        Returns:
            List of discovered patterns with occurrence info
        """
        assert len(notes) >= self.min_length
        intervals: List[int] = self._extract_intervals(notes)
        raw_patterns: List[_InternalPattern] = self._find_all_patterns(intervals)
        maximal: List[_InternalPattern] = self._extract_maximal(raw_patterns, intervals)
        selected: List[_InternalPattern] = self._select_patterns(maximal)
        result: List[DiscoveredPattern] = []
        for internal in selected:
            pattern = self._build_diatonic_pattern(internal, notes)
            occurrences = self._build_occurrences(
                internal,
                notes,
                piece_id,
                segment_id
            )
            result.append(DiscoveredPattern(pattern, occurrences))
        return result
    
    def _extract_intervals(
        self,
        notes: List[DiatonicNote]
    ) -> List[int]:
        """Extract scale degree intervals from notes."""
        intervals: List[int] = []
        for i in range(len(notes) - 1):
            current_degree = notes[i].scale_degree + notes[i].accidental * 0.1
            next_degree = notes[i + 1].scale_degree + notes[i + 1].accidental * 0.1
            interval = int(round((next_degree - current_degree) * 10))
            intervals.append(interval)
        return intervals
    
    def _find_all_patterns(
        self,
        intervals: List[int]
    ) -> List['_InternalPattern']:
        """Find all repeated interval patterns."""
        n = len(intervals)
        pattern_dict: Dict[Tuple[int, ...], List[int]] = {}
        for length in range(self.min_length - 1, min(self.max_length, n + 1)):
            for start in range(n - length + 1):
                motif = tuple(intervals[start:start + length])
                if motif not in pattern_dict:
                    pattern_dict[motif] = []
                pattern_dict[motif].append(start)
        patterns: List[_InternalPattern] = []
        for motif, positions in pattern_dict.items():
            if len(positions) >= self.min_occurrences:
                patterns.append(_InternalPattern(list(motif), sorted(positions)))
        return patterns
    
    def _extract_maximal(
        self,
        patterns: List['_InternalPattern'],
        intervals: List[int]
    ) -> List['_InternalPattern']:
        """Extract maximal patterns that cannot be extended."""
        if not patterns:
            return []
        n = len(intervals)
        maximal: List[_InternalPattern] = []
        for pattern in patterns:
            pattern_length = len(pattern.intervals)
            can_extend_left = True
            if any(pos == 0 for pos in pattern.positions):
                can_extend_left = False
            else:
                left_values = [intervals[pos - 1] for pos in pattern.positions]
                if len(set(left_values)) > 1:
                    can_extend_left = False
            can_extend_right = True
            if any(pos + pattern_length >= n for pos in pattern.positions):
                can_extend_right = False
            else:
                right_values = [intervals[pos + pattern_length] for pos in pattern.positions]
                if len(set(right_values)) > 1:
                    can_extend_right = False
            if not can_extend_left and not can_extend_right:
                maximal.append(pattern)
        final: List[_InternalPattern] = []
        for i, p1 in enumerate(maximal):
            is_subsumed = False
            for j, p2 in enumerate(maximal):
                if i != j and self._is_subsumed(p1, p2):
                    is_subsumed = True
                    break
            if not is_subsumed:
                final.append(p1)
        return final
    
    def _is_subsumed(
        self,
        p1: '_InternalPattern',
        p2: '_InternalPattern'
    ) -> bool:
        """Check if p1 is subsumed by p2."""
        if len(p1.intervals) >= len(p2.intervals):
            return False
        if set(p1.positions) != set(p2.positions):
            return False
        for i in range(len(p2.intervals) - len(p1.intervals) + 1):
            if p2.intervals[i:i + len(p1.intervals)] == p1.intervals:
                return True
        return False
    
    def _select_patterns(
        self,
        patterns: List['_InternalPattern']
    ) -> List['_InternalPattern']:
        """Select patterns based on coverage and avoid redundancy."""
        sorted_patterns = sorted(
            patterns,
            key=lambda p: (len(p.positions), len(p.intervals)),
            reverse=True
        )
        covered: Set[int] = set()
        selected: List[_InternalPattern] = []
        for pattern in sorted_patterns:
            pattern_length = len(pattern.intervals)
            new_positions: Set[int] = set()
            for pos in pattern.positions:
                for i in range(pos, pos + pattern_length + 1):
                    if i not in covered:
                        new_positions.add(i)
            if len(new_positions) >= pattern_length:
                for pos in pattern.positions:
                    for i in range(pos, pos + pattern_length + 1):
                        covered.add(i)
                selected.append(pattern)
        return selected
    
    def _build_diatonic_pattern(
        self,
        internal: '_InternalPattern',
        notes: List[DiatonicNote]
    ) -> DiatonicPattern:
        """Build DiatonicPattern from internal pattern."""
        first_pos = internal.positions[0]
        pattern_length = len(internal.intervals) + 1
        pattern_notes = notes[first_pos:first_pos + pattern_length]
        return DiatonicPattern.from_notes(pattern_notes)
    
    def _build_occurrences(
        self,
        internal: '_InternalPattern',
        notes: List[DiatonicNote],
        piece_id: int,
        segment_id: int
    ) -> List[PatternOccurrence]:
        """Build occurrence list from internal pattern."""
        occurrences: List[PatternOccurrence] = []
        pattern_length = len(internal.intervals) + 1
        for pos in internal.positions:
            start_offset = notes[pos].offset
            end_offset = notes[pos + pattern_length - 1].offset + \
                        notes[pos + pattern_length - 1].duration
            occurrences.append(PatternOccurrence(
                piece_id=piece_id,
                segment_id=segment_id,
                start_index=pos,
                end_index=pos + pattern_length,
                start_offset=start_offset,
                end_offset=end_offset
            ))
        return occurrences


@dataclass
class _InternalPattern:
    """Internal pattern representation for SIATEC algorithm."""
    intervals: List[int]
    positions: List[int]
