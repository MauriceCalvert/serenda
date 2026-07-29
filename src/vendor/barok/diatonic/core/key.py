# lawcheck: vendored
"""Key representation with Krumhansl-Schmuckler algorithm."""
from dataclasses import dataclass
from enum import Enum
from typing import List, Tuple
import numpy as np


class Mode(Enum):
    """Musical mode."""
    MAJOR = 0
    MINOR = 1


MAJOR_PROFILE = np.array([
    6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88
])

MINOR_PROFILE = np.array([
    6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17
])


@dataclass(frozen=True)
class Key:
    """Immutable key representation."""
    tonic: int
    mode: Mode
    
    def __post_init__(self) -> None:
        assert 0 <= self.tonic <= 11, f"tonic must be 0-11, got {self.tonic}"
        assert isinstance(self.mode, Mode), f"mode must be Mode enum, got {type(self.mode)}"
    
    def __str__(self) -> str:
        note_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        mode_str = 'major' if self.mode == Mode.MAJOR else 'minor'
        return f"{note_names[self.tonic]} {mode_str}"
    
    def pitch_to_scale_degree(self, pitch: int) -> Tuple[int, int]:
        """Convert chromatic pitch to (scale_degree, accidental).
        
        Args:
            pitch: MIDI pitch number
            
        Returns:
            (scale_degree, accidental) where:
                scale_degree in [0,6] (0=tonic, 1=supertonic, etc.)
                accidental in [-2,-1,0,1,2] (double-flat to double-sharp)
        """
        assert isinstance(pitch, int), f"pitch must be int, got {type(pitch)}"
        pitch_class = pitch % 12
        semitones_from_tonic = (pitch_class - self.tonic) % 12
        if self.mode == Mode.MAJOR:
            scale_map = {
                0: (0, 0),
                1: (0, 1),
                2: (1, 0),
                3: (1, 1),
                4: (2, 0),
                5: (3, 0),
                6: (3, 1),
                7: (4, 0),
                8: (4, 1),
                9: (5, 0),
                10: (5, 1),
                11: (6, 0),
            }
        else:
            scale_map = {
                0: (0, 0),
                1: (0, 1),
                2: (1, 0),
                3: (2, 0),
                4: (2, 1),
                5: (3, 0),
                6: (3, 1),
                7: (4, 0),
                8: (5, 0),
                9: (5, 1),
                10: (6, 0),
                11: (6, 1),
            }
        return scale_map[semitones_from_tonic]
    
    def scale_degree_to_pitch(self, scale_degree: int, accidental: int, octave: int) -> int:
        """Convert scale degree to chromatic pitch.
        
        Args:
            scale_degree: Scale degree [0,6]
            accidental: Accidental [-2,2]
            octave: Octave number
            
        Returns:
            MIDI pitch number
        """
        assert 0 <= scale_degree <= 6, f"scale_degree must be 0-6, got {scale_degree}"
        assert -2 <= accidental <= 2, f"accidental must be -2 to 2, got {accidental}"
        if self.mode == Mode.MAJOR:
            semitones = [0, 2, 4, 5, 7, 9, 11][scale_degree]
        else:
            semitones = [0, 2, 3, 5, 7, 8, 10][scale_degree]
        pitch = octave * 12 + self.tonic + semitones + accidental
        return pitch
    
    @staticmethod
    def krumhansl_schmuckler(pitches: List[int]) -> Tuple['Key', float]:
        """Find best-fitting key using Krumhansl-Schmuckler algorithm.
        
        Args:
            pitches: List of MIDI pitch numbers
            
        Returns:
            (best_key, max_correlation)
        """
        assert len(pitches) > 0, "pitches cannot be empty"
        pitch_classes = [p % 12 for p in pitches]
        histogram = np.zeros(12)
        for pc in pitch_classes:
            histogram[pc] += 1
        histogram = histogram / histogram.sum()
        best_key = None
        max_correlation = -1.0
        for tonic in range(12):
            rotated_histogram = np.roll(histogram, -tonic)
            for mode in [Mode.MAJOR, Mode.MINOR]:
                profile = MAJOR_PROFILE if mode == Mode.MAJOR else MINOR_PROFILE
                profile_normalized = profile / profile.sum()
                correlation = np.corrcoef(rotated_histogram, profile_normalized)[0, 1]
                if correlation > max_correlation:
                    max_correlation = correlation
                    best_key = Key(tonic, mode)
        return best_key, max_correlation
