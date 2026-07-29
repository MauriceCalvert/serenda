# lawcheck: vendored
"""Pattern vocabulary builder with filtering and ranking."""
import hashlib
import math
from dataclasses import dataclass
from typing import Counter, Dict, List, Set, Tuple
from vendor.barok.diatonic.analysis.extractor import SegmentPatterns
from vendor.barok.diatonic.analysis.siatec import DiscoveredPattern, PatternOccurrence
from vendor.barok.diatonic.core.pattern import DiatonicPattern


@dataclass
class VocabularyPattern:
    """Pattern in vocabulary with metadata."""
    pattern_id: int
    pattern: DiatonicPattern
    occurrences: List[PatternOccurrence]
    signature: str
    rank: float
    
    @property
    def frequency(self) -> int:
        return len(self.occurrences)
    
    @property
    def num_pieces(self) -> int:
        piece_ids: Set[int] = set(occ.piece_id for occ in self.occurrences)
        return len(piece_ids)
    
    @property
    def avg_duration(self) -> float:
        return self.pattern.total_duration


class PatternVocabulary:
    """Filtered and ranked pattern vocabulary.
    
    Filters patterns to encourage melodic motion and discourage static patterns.
    """
    
    def __init__(
        self,
        min_pattern_length: int = 4,
        min_total_duration: float = 1.0,
        min_stepwise_proportion: float = 0.3,
        max_repeated_proportion: float = 0.3,
        min_occurrences: int = 20,
        min_pieces: int = 3,
        max_vocabulary_size: int = 500
    ) -> None:
        self.min_pattern_length = min_pattern_length
        self.min_total_duration = min_total_duration
        self.min_stepwise_proportion = min_stepwise_proportion
        self.max_repeated_proportion = max_repeated_proportion
        self.min_occurrences = min_occurrences
        self.min_pieces = min_pieces
        self.max_vocabulary_size = max_vocabulary_size
        self.patterns: List[VocabularyPattern] = []
        self._pattern_by_id: Dict[int, VocabularyPattern] = {}
        self._signature_to_id: Dict[str, int] = {}
    
    def build_from_extractions(
        self,
        all_extractions: List[SegmentPatterns]
    ) -> None:
        """Build vocabulary from extracted patterns.
        
        Args:
            all_extractions: List of SegmentPatterns from all pieces
        """
        merged = self._merge_by_signature(all_extractions)
        filtered = self._filter_patterns(merged)
        ranked = self._rank_patterns(filtered)
        self.patterns = ranked[:self.max_vocabulary_size]
        self._pattern_by_id = {p.pattern_id: p for p in self.patterns}
        self._signature_to_id = {p.signature: p.pattern_id for p in self.patterns}
    
    def get_pattern(self, pattern_id: int) -> VocabularyPattern:
        """Get pattern by ID."""
        assert pattern_id in self._pattern_by_id, f"pattern_id {pattern_id} not in vocabulary"
        return self._pattern_by_id[pattern_id]
    
    def __len__(self) -> int:
        return len(self.patterns)
    
    def _merge_by_signature(
        self,
        all_extractions: List[SegmentPatterns]
    ) -> List[Tuple[DiatonicPattern, List[PatternOccurrence], str]]:
        """Merge patterns with same signature across all segments.
        
        Args:
            all_extractions: All extracted patterns
            
        Returns:
            List of (pattern, all_occurrences, signature)
        """
        signature_map: Dict[str, Tuple[DiatonicPattern, List[PatternOccurrence]]] = {}
        for extraction in all_extractions:
            for discovered in extraction.patterns:
                pattern = discovered.pattern
                sig = self._compute_signature(pattern)
                if sig not in signature_map:
                    signature_map[sig] = (pattern, [])
                signature_map[sig][1].extend(discovered.occurrences)
        result: List[Tuple[DiatonicPattern, List[PatternOccurrence], str]] = []
        for sig, (pattern, occurrences) in signature_map.items():
            result.append((pattern, occurrences, sig))
        return result
    
    def _compute_signature(self, pattern: DiatonicPattern) -> str:
        """Compute signature for pattern deduplication.
        
        Uses pattern.signature() method which returns (intervals, normalized_durations).
        """
        sig_tuple = pattern.signature()
        sig_str = str(sig_tuple)
        return hashlib.sha256(sig_str.encode()).hexdigest()[:16]
    
    def _filter_patterns(
        self,
        merged: List[Tuple[DiatonicPattern, List[PatternOccurrence], str]]
    ) -> List[Tuple[DiatonicPattern, List[PatternOccurrence], str]]:
        """Apply vocabulary filters.
        
        Returns:
            Filtered list of (pattern, occurrences, signature)
        """
        stats = {
            'total': len(merged),
            'too_short': 0,
            'too_brief': 0,
            'chromatic': 0,
            'too_repeated': 0,
            'too_leaping': 0,
            'too_rare': 0,
            'too_few_pieces': 0,
            'passed': 0
        }
        length_dist = {}
        chromatic_examples = []
        filtered: List[Tuple[DiatonicPattern, List[PatternOccurrence], str]] = []
        for pattern, occurrences, sig in merged:
            pattern_len = len(pattern)
            if pattern_len not in length_dist:
                length_dist[pattern_len] = 0
            length_dist[pattern_len] += 1
            if len(pattern) < self.min_pattern_length:
                stats['too_short'] += 1
                continue
            if pattern.total_duration < self.min_total_duration:
                stats['too_brief'] += 1
                continue
            if self._has_chromatic_intervals(pattern):
                stats['chromatic'] += 1
                if len(chromatic_examples) < 5:
                    chromatic_examples.append(pattern.intervals)
                continue
            repeated_prop = self._compute_repeated_proportion(pattern)
            if repeated_prop > self.max_repeated_proportion:
                stats['too_repeated'] += 1
                continue
            stepwise_prop = self._compute_stepwise_proportion(pattern)
            if stepwise_prop < self.min_stepwise_proportion:
                stats['too_leaping'] += 1
                continue
            if len(occurrences) < self.min_occurrences:
                stats['too_rare'] += 1
                continue
            piece_ids: Set[int] = set(occ.piece_id for occ in occurrences)
            if len(piece_ids) < self.min_pieces:
                stats['too_few_pieces'] += 1
                continue
            stats['passed'] += 1
            filtered.append((pattern, occurrences, sig))
        print(f"Filter statistics:")
        print(f"  Total patterns: {stats['total']}")
        print(f"  Length distribution: {sorted(length_dist.items())}")
        print(f"  Too short (<{self.min_pattern_length} notes): {stats['too_short']}")
        print(f"  Too brief (<{self.min_total_duration} ): {stats['too_brief']}")
        print(f"  Chromatic (intervals not multiple of 10): {stats['chromatic']}")
        if chromatic_examples:
            print(f"    Examples: {chromatic_examples[:3]}")
        print(f"  Too repeated (>{self.max_repeated_proportion:.0%} zero intervals): {stats['too_repeated']}")
        print(f"  Too leaping (<{self.min_stepwise_proportion:.0%} stepwise): {stats['too_leaping']}")
        print(f"  Too rare (<{self.min_occurrences} occurrences): {stats['too_rare']}")
        print(f"  Too few pieces (<{self.min_pieces} pieces): {stats['too_few_pieces']}")
        print(f"  Passed all filters: {stats['passed']}")
        return filtered
    
    def _has_chromatic_intervals(self, pattern: DiatonicPattern) -> bool:
        """Check if pattern contains chromatic intervals.
        
        Chromatic intervals are not multiples of 10 (e.g., 1, 2, -3).
        These arise from accidental changes on same scale degree.
        
        Returns:
            True if any interval is not a multiple of 10
        """
        return any(i % 10 != 0 for i in pattern.intervals)
    
    def _compute_repeated_proportion(self, pattern: DiatonicPattern) -> float:
        """Compute proportion of repeated notes (zero intervals).
        
        Definition:
            zero_intervals = [i for i in pattern.intervals if i == 0]
            proportion = len(zero_intervals) / len(pattern.intervals)
        
        Returns:
            Proportion in [0.0, 1.0]
        """
        if len(pattern.intervals) == 0:
            return 0.0
        zero_intervals = [i for i in pattern.intervals if i == 0]
        return len(zero_intervals) / len(pattern.intervals)
    
    def _compute_stepwise_proportion(self, pattern: DiatonicPattern) -> float:
        """Compute proportion of stepwise intervals.
        
        Definition:
            stepwise_intervals = [i for i in pattern.intervals if abs(i) == 10]
            nonzero_intervals = [i for i in pattern.intervals if i != 0]
            proportion = len(stepwise_intervals) / len(nonzero_intervals)
        
        Note: intervals are in tenths (1 scale degree = 10), so stepwise = ±10
        
        Returns:
            Proportion in [0.0, 1.0], or 0.0 if all intervals are 0
        """
        stepwise = [i for i in pattern.intervals if abs(i) == 10]
        nonzero = [i for i in pattern.intervals if i != 0]
        if len(nonzero) == 0:
            return 0.0
        return len(stepwise) / len(nonzero)
    
    def _rank_patterns(
        self,
        filtered: List[Tuple[DiatonicPattern, List[PatternOccurrence], str]]
    ) -> List[VocabularyPattern]:
        """Rank patterns by score and create VocabularyPattern objects.
        
        Score = frequency × num_pieces × log(avg_duration + 1) × stepwise_bonus
        
        stepwise_bonus = 1.0 + stepwise_proportion (ranges 1.0-2.0)
        This gives 2x weight to patterns with 100% stepwise motion.
        
        Returns:
            Sorted list of VocabularyPattern (best first)
        """
        scored: List[Tuple[float, DiatonicPattern, List[PatternOccurrence], str]] = []
        for pattern, occurrences, sig in filtered:
            piece_ids: Set[int] = set(occ.piece_id for occ in occurrences)
            frequency = len(occurrences)
            num_pieces = len(piece_ids)
            avg_duration = pattern.total_duration
            stepwise_prop = self._compute_stepwise_proportion(pattern)
            stepwise_bonus = 1.0 + stepwise_prop
            score = frequency * num_pieces * math.log(avg_duration + 1) * stepwise_bonus
            scored.append((score, pattern, occurrences, sig))
        scored.sort(key=lambda x: x[0], reverse=True)
        result: List[VocabularyPattern] = []
        for pattern_id, (score, pattern, occurrences, sig) in enumerate(scored):
            vocab_pattern = VocabularyPattern(
                pattern_id=pattern_id,
                pattern=pattern,
                occurrences=occurrences,
                signature=sig,
                rank=score
            )
            result.append(vocab_pattern)
        return result
    
    def statistics(self) -> Dict[str, float]:
        """Compute vocabulary statistics.
        
        Returns:
            Dictionary with summary statistics
        """
        if len(self.patterns) == 0:
            return {}
        lengths = [len(p.pattern) for p in self.patterns]
        durations = [p.pattern.total_duration for p in self.patterns]
        frequencies = [p.frequency for p in self.patterns]
        num_pieces_list = [p.num_pieces for p in self.patterns]
        return {
            'vocabulary_size': len(self.patterns),
            'avg_length': sum(lengths) / len(lengths),
            'min_length': min(lengths),
            'max_length': max(lengths),
            'avg_duration': sum(durations) / len(durations),
            'min_duration': min(durations),
            'max_duration': max(durations),
            'avg_frequency': sum(frequencies) / len(frequencies),
            'min_frequency': min(frequencies),
            'max_frequency': max(frequencies),
            'avg_num_pieces': sum(num_pieces_list) / len(num_pieces_list),
            'min_num_pieces': min(num_pieces_list),
            'max_num_pieces': max(num_pieces_list),
        }
