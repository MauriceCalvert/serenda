# lawcheck: vendored
"""Diatonic pattern representation."""
from dataclasses import dataclass
from typing import List, Tuple
from vendor.barok.diatonic.core.note import DiatonicNote


@dataclass(frozen=True)
class DiatonicPattern:
    """Immutable diatonic pattern."""
    intervals: Tuple[int, ...]
    durations: Tuple[float, ...]
    
    def __post_init__(self) -> None:
        assert len(self.intervals) > 0, "intervals cannot be empty"
        assert len(self.durations) == len(self.intervals) + 1, \
            f"durations length must be intervals length + 1"
        assert all(isinstance(i, int) for i in self.intervals), "intervals must be integers"
        assert all(d > 0 for d in self.durations), "durations must be > 0"
    
    def __len__(self) -> int:
        return len(self.durations)
    
    def __str__(self) -> str:
        return f"Pattern(len={len(self)}, intervals={self.intervals[:5]}...)"
    
    @property
    def total_duration(self) -> float:
        """Total duration of pattern in whole notes."""
        return sum(self.durations)
    
    @staticmethod
    def from_notes(
        notes: List[DiatonicNote]
    ) -> 'DiatonicPattern':
        """Create pattern from vendor.barok.diatonic notes.
        
        Args:
            notes: List of diatonic notes in sequence
            
        Returns:
            DiatonicPattern with scale degree intervals and durations
        """
        assert len(notes) >= 2, f"need at least 2 notes, got {len(notes)}"
        intervals: List[int] = []
        for i in range(len(notes) - 1):
            current_degree: float = notes[i].scale_degree + notes[i].accidental * 0.1
            next_degree: float = notes[i + 1].scale_degree + notes[i + 1].accidental * 0.1
            interval: int = int(round((next_degree - current_degree) * 10))
            intervals.append(interval)
        durations: List[float] = [note.duration for note in notes]
        return DiatonicPattern(
            intervals=tuple(intervals),
            durations=tuple(durations)
        )
    
    def signature(self) -> Tuple[Tuple[int, ...], Tuple[int, ...]]:
        """Compute pattern signature for deduplication.
        
        Returns:
            (intervals, normalized_durations) where durations are normalized
            by GCD and quantized to integers
        """
        from math import gcd
        from functools import reduce
        quantized: List[int] = [int(round(d * 96)) for d in self.durations]
        duration_gcd: int = reduce(gcd, quantized)
        normalized: Tuple[int, ...] = tuple(q // duration_gcd for q in quantized)
        return (self.intervals, normalized)
