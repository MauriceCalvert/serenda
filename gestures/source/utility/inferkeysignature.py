from typing import List, Tuple
import numpy as np
from collections import Counter

from source.datalayer.db import DatabaseManager, open_database
from source.datalayer.meta import Meta
from source.datalayer.note import Note
from source.datalayer.piece import Piece

db: DatabaseManager

class InferKeySignature:
    """
    Improved key signature inference with cadence analysis and harmonic weighting.
    """

    def __init__(self):
        # Classical profiles emphasizing tonic/dominant harmony
        self.major_profile = [7.0, 2.0, 3.5, 2.0, 5.0, 4.0, 2.0, 5.5, 2.0, 4.0, 2.0, 3.0]
        self.minor_profile = [6.5, 2.5, 3.0, 5.0, 2.0, 3.5, 2.0, 4.5, 3.5, 3.0, 3.5, 3.0]

        # Key normalization map for enharmonic equivalents
        self.enharmonic_map = {
            'C#': 'Db', 'D#': 'Eb', 'F#': 'Gb', 'G#': 'Ab', 'A#': 'Bb',
            'Db': 'C#', 'Eb': 'D#', 'Gb': 'F#', 'Ab': 'G#', 'Bb': 'A#'
        }
        self.key_names = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']

    def _segment_notes(self, notes: List[Note], segment_length: int = 16, overlap: int = 4) -> List[List[Note]]:
        """
        Splits the notes into overlapping segments of approximately equal duration.

        Args:
            notes (List[Note]): The list of notes to segment.
            segment_length (int): Target duration (in beats) for each segment.
            overlap (int): Overlap duration (in beats) between consecutive segments.

        Returns:
            List[List[Note]]: A list of note segments.
        """
        if not notes:
            return []

        segments = []
        current_segment = []
        current_duration = 0
        start_index = 0

        for i, note in enumerate(notes):
            current_segment.append(note)
            current_duration += note.Duration

            # When segment duration is reached, finalize the segment
            if current_duration >= segment_length:
                segments.append(current_segment)

                # Start a new segment with overlap
                current_segment = notes[max(0, i - overlap + 1):i + 1]
                current_duration = sum(n.Duration for n in current_segment)

        # Add any remaining notes as the last segment
        if current_segment:
            segments.append(current_segment)

        return segments

    def find_key_signature(self, notes: List[Note]) -> Tuple[str, str]:
        """
        Infers the overall key of a piece using cadence weighting and harmonic profiles.
        """
        sections = self._segment_notes(notes)
        section_keys = [self._analyze_section(section) for section in sections]

        # Weight by cadence importance (e.g., first/last sections)
        final_key = self._aggregate_keys_with_cadence(section_keys, notes)
        return final_key

    def _analyze_section(self, notes: List[Note]) -> Tuple[str, str]:
        """
        Infers the key of a single section using tonal profiles and cadence biasing.
        """
        pitch_class_counts = self._get_pitch_class_counts(notes)
        counts = np.array(pitch_class_counts, dtype=float)

        # Score keys using tonal profiles
        key_similarities = {}
        for mode, profile in [('major', self.major_profile), ('minor', self.minor_profile)]:
            profile = np.array(profile, dtype=float)
            for key_index, key_name in enumerate(self.key_names):
                shifted_profile = np.roll(profile, key_index)
                similarity = self._calculate_similarity(counts, shifted_profile)
                key_similarities[(key_name, mode)] = similarity

        best_key = max(key_similarities, key=key_similarities.get)
        key_name = self.enharmonic_map.get(best_key[0], best_key[0])
        mode = best_key[1]
        return key_name, mode

    def _aggregate_keys_with_cadence(self, keys: List[Tuple[str, str]], notes: List[Note]) -> Tuple[str, str]:
        """
        Aggregates section-level keys with additional cadence weighting.
        """
        section_weights = [1 + (0.5 * i) for i in range(len(keys))]  # Increasing weights
        section_weights[-1] += 1.0  # Boost the weight of the last section

        weighted_counts = Counter()
        for (key, mode), weight in zip(keys, section_weights):
            weighted_counts[(key, mode)] += weight

        most_common_key = weighted_counts.most_common(1)[0][0]
        return most_common_key

    def _detect_cadences(self, notes: List[Note]) -> List[float]:
        """
        Detects cadences with extra weighting for tonic triads in final sections.
        """
        cadence_weights = []
        for i, note in enumerate(notes):
            pc = note.midiNote % 12
            duration = note.Duration

            # Strong tonic triads
            if pc in [0, 4, 9]:  # Example for A minor triad (A-C-E)
                weight = 4.0 * duration  # Boost tonic triad weights
            elif pc in [2, 5, 7]:  # Dominant/subdominant (D-F-A)
                weight = 2.0 * duration
            else:
                weight = 1.0 * duration

            # Further boost final cadence notes
            if i >= len(notes) - 4:  # Last four notes
                weight *= 2.0

            cadence_weights.append(weight)

        return cadence_weights

    def _get_pitch_class_counts(self, notes: List[Note]) -> List[float]:
        """
        Calculates pitch class counts weighted by duration.
        """
        pitch_class_durations = Counter()
        for note in notes:
            pc = note.midiNote % 12
            pitch_class_durations[pc] += note.Duration
        return [pitch_class_durations.get(i, 0.0) for i in range(12)]

    def _calculate_similarity(self, counts: np.ndarray, profile: np.ndarray, mode: str = None) -> float:
        """
        Calculates cosine similarity between pitch class counts and tonal profile,
        with penalties for relative key overlaps.
        """
        numerator = np.dot(counts, profile)
        denominator = np.linalg.norm(counts) * np.linalg.norm(profile)
        similarity = numerator / denominator if denominator != 0 else 0.0

        # Penalize relative key overlap
        if mode == 'minor' and np.argmax(profile) == 4:  # Relative major influence
            similarity *= 0.9
        elif mode == 'major' and np.argmax(profile) == 9:  # Relative minor influence
            similarity *= 0.9

        return similarity

def main() -> None:
    global db
    db = open_database('pc', 'barok')
    pieces = Piece.fetch()
    for piece in pieces:
        pitch_meta = Meta.get_by_type(piece=piece.ID, type='keypitch')
        mode_meta = Meta.get_by_type(piece=piece.ID, type='keymode')
        if pitch_meta.value == 'C' and mode_meta.value=='major':
            continue
        iks1 = InferKeySignature()
        k1 = iks1.find_key_signature(piece.notes)
        print(piece.sourceFile)
        print('declared ',pitch_meta.value,mode_meta.value,' inferred ',k1[0],k1[1])
        pass

if __name__ == "__main__":
    main()
