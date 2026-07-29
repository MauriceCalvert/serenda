# lawcheck: vendored
"""Diatonic note representation."""
from dataclasses import dataclass


@dataclass(frozen=True)
class DiatonicNote:
    """Immutable diatonic note."""
    scale_degree: int
    accidental: int
    duration: float
    offset: float
    
    def __post_init__(self) -> None:
        assert 0 <= self.scale_degree <= 6, f"scale_degree must be 0-6, got {self.scale_degree}"
        assert -2 <= self.accidental <= 2, f"accidental must be -2 to 2, got {self.accidental}"
        assert self.duration > 0, f"duration must be > 0, got {self.duration}"
        assert self.offset >= 0, f"offset must be >= 0, got {self.offset}"
    
    def __str__(self) -> str:
        degree_names = ['T', 'S', 'M', 'S', 'D', 'Sm', 'L']
        accidental_symbols = {-2: 'bb', -1: 'b', 0: '', 1: '#', 2: '##'}
        return f"{degree_names[self.scale_degree]}{accidental_symbols[self.accidental]}"
