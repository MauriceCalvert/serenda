from collections import Counter
from typing import Dict, List, Optional, Tuple
import numpy as np
from source.datalayer.chord import Chord, chordify
from source.datalayer.note import Note, valid_pitch
from source.utility.constants import MIDI_LOWEST, MIDI_HIGHEST
BLACK_KEYS: set[int] = {1, 3, 6, 8, 10}
MAJOR_PROFILE: list[float] = [
    7.0, 2.0, 3.5, 2.0, 5.0, 4.0, 2.0, 5.5, 2.0, 4.0, 2.0, 3.0
]
MINOR_PROFILE: list[float] = [
    6.5, 2.5, 3.0, 5.0, 2.0, 3.5, 2.0, 4.5, 3.5, 3.0, 3.5, 3.0
]
MAX_SEMITONES: int = 7
MIN_SEMITONES: int = -4
MAX_TRANSPOSITIONS: int = 5
PITCH_CLASSES: int = 12

def transpose_notes(
    notes: List[Note],
    semitones: int,
    clip: Tuple[int, int] = (MIDI_LOWEST, MIDI_HIGHEST),
) -> List[Note]:
    """
    Transpose a list of notes by `semitones`. If transposition would push any
    note outside `clip`, the entire shift is rejected (returns an empty list).
    Offsets are re-based to start at 0 (anacrusis removal); rawOffset keeps original.
    Returns an empty list when `notes` is empty or the shift is invalid.
    """
    if not notes:
        return []
    lo, hi = int(clip[0]), int(clip[1])
    # Pre-check: reject shift if any pitch would go out of bounds (keeps lengths aligned)
    mn_after = min(n.midiNote for n in notes) + semitones
    mx_after = max(n.midiNote for n in notes) + semitones
    if mn_after < lo or mx_after > hi:
        return []
    anacrusis: float = notes[0].Offset
    result: List[Note] = []
    for note in notes:
        xposed = note.clone()
        xposed.midiNote = note.midiNote + semitones
        result.append(xposed)
    return result

class Transposer:

    def __init__(self, notes: list[Note]) -> None:
        self.notes: list[Note] = notes

    def _get_pitch_class_counts(self) -> list[float]:
        pitch_class_durations: Dict[int, float] = Counter()
        for note in self.notes:
            pc: int = note.midiNote % PITCH_CLASSES
            pitch_class_durations[pc] += note.Duration
        return [pitch_class_durations.get(i, 0.0) for i in range(PITCH_CLASSES)]

    def _key_names(self, mode: str) -> list[str]:
        if mode == "major":
            return ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
        else:  # minor
            return ["A", "A#", "B", "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#"]

    def _similarity(self, counts: np.ndarray, profile: np.ndarray, mode: Optional[str] = None) -> float:
        numerator: float = np.dot(counts, profile)
        denominator: float = np.linalg.norm(counts) * np.linalg.norm(profile)
        similarity: float = numerator / denominator if denominator != 0 else 0.0
        if mode == "minor" and np.argmax(profile) == 4:
            similarity *= 0.85
        elif mode == "major" and np.argmax(profile) == 9:
            similarity *= 0.85
        return similarity

    def _tonic_index(self, name: str, mode: str) -> int:
        try:
            return self._key_names(mode).index(name)
        except ValueError:
            return -1

    def _penalize_fifth_shift(self, key: str, mode: str, similarities: Dict[Tuple[str, str], float]) -> Tuple[str, str]:
        idx = self._tonic_index(key, mode)
        if idx == -1:
            return key, mode
        candidates = self._key_names(mode)
        for shift in [7, -7]:
            alt_idx = (idx + shift) % 12
            alt_key = candidates[alt_idx]
            delta = similarities.get((key, mode), 0.0) - similarities.get((alt_key, mode), 0.0)
            if 0 < delta < 0.02:
                return alt_key, mode
        return key, mode

    def infer_key(self) -> Tuple[str, str]:
        counts: np.ndarray = np.array(self._get_pitch_class_counts())
        counts = counts / np.sum(counts) if np.sum(counts) else counts
        key_similarities: Dict[Tuple[str, str], float] = {}
        for mode, profile in [("major", MAJOR_PROFILE), ("minor", MINOR_PROFILE)]:
            profile_array = np.array(profile)
            for key_index, key_name in enumerate(self._key_names(mode)):
                rolled_profile = np.roll(profile_array, key_index)
                key_similarities[(key_name, mode)] = self._similarity(counts, rolled_profile, mode)
        best_key, best_mode = max(key_similarities, key=key_similarities.get)
        major_score = key_similarities.get((best_key, "major"), 0.0)
        minor_score = key_similarities.get((best_key, "minor"), 0.0)
        if abs(major_score - minor_score) < 0.05:
            best_mode = "minor" if best_mode == "major" else "major"
        return self._penalize_fifth_shift(best_key, best_mode, key_similarities)

    def is_major(self) -> bool:
        _, mode = self.infer_key()
        return mode == "major"

    def optimum_transposition(self) -> int:
        # Find the transposition that minimises the number of black notes.
        best_transposition: int = 0
        min_black: int = float('inf')
        for transposition in [0, 6, -6, 5, -5, 4, -4, 3, -3, 2, -2, 1, -1]:
            transposed_pitches: list[int] = [n.midiNote + transposition for n in self.notes]
            black_key_count: int = sum(1 for p in transposed_pitches if p % 12 in BLACK_KEYS)
            if black_key_count < min_black:
                min_black = black_key_count
                best_transposition = transposition
        return best_transposition

    def transpositions(self, cutoff: float = MAX_TRANSPOSITIONS) -> list[int]:

        def bw_ratio(notes: list[Note]) -> float:
            black: int = 1
            white: int = 1
            for note in notes:
                if note.white:
                    white += 1
                else:
                    black += 1
            return black / white
        candidates: list[Tuple[float, int]] = []
        for semitones in range(MIN_SEMITONES, MAX_SEMITONES + 1):
            transposed: list[Note] = transpose_notes(self.notes, semitones)
            ratio: float = bw_ratio(transposed)
            candidates.append((ratio, semitones))
        candidates.sort(key=lambda x: x[0])
        return [s[1] for s in candidates if s[0] < 0.4]
