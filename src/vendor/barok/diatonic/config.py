# lawcheck: vendored
"""Configuration for diatonic project."""
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Config:
    """Configuration for Barok 2.0."""
    name: str = "diatonic"
    db: str = "haydn"
    platform: str = "pc"
    seed: int = 42
    val_fraction: float = 0.1
    min_notes_per_piece: int = 100
    window_size: int = 16
    min_segment_bars: int = 4
    bars_per_measure: int = 4
    min_pattern_length: int = 4
    min_pattern_duration: float = 1.0
    min_pattern_occurrences: int = 20
    min_pieces_per_pattern: int = 3
    max_vocabulary_size: int = 500
    stepwise_threshold: float = 0.5
    quantization_grid: int = 96
    sql: str = """
        select id, sourcefile from vpiece
        where infermode='major'
        and (classical = '1' or baroque = '1')
        order by id
    """
    
    def __str__(self) -> str:
        lines = [f"{self.__class__.__name__}("]
        for key, value in self.__dict__.items():
            lines.append(f"  {key}={value!r},")
        lines.append(")")
        return "".join(lines)


def load_config() -> Config:
    """Load default configuration."""
    return Config()
