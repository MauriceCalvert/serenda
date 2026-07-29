# lawcheck: vendored
"""Pattern extraction from segmented pieces."""
from dataclasses import dataclass
from typing import List
from vendor.barok.diatonic.analysis.segmentation import KeySegment
from vendor.barok.diatonic.analysis.siatec import SIATEC, DiscoveredPattern
from vendor.barok.diatonic.analysis.sequitur import Sequitur
from vendor.barok.diatonic.core.key import Key
from vendor.barok.diatonic.core.note import DiatonicNote
from vendor.barok.diatonic.data.diatonicpiece import DiatonicPiece


@dataclass
class SegmentPatterns:
    """Patterns extracted from a single key segment."""
    piece_id: int
    segment_id: int
    key: Key
    patterns: List[DiscoveredPattern]


class PatternExtractor:
    """Extract diatonic patterns from segmented pieces.
    
    Workflow:
    1. Segment piece by key
    2. For each segment, convert notes to diatonic representation in segment key
    3. Run SIATEC to find repeated patterns
    4. Optionally run Sequitur to discover hierarchical structure
    5. Return all patterns with occurrence information
    """
    
    def __init__(
        self,
        min_pattern_length: int = 4,
        max_pattern_length: int = 32,
        min_occurrences: int = 2,
        use_sequitur: bool = False
    ) -> None:
        self.min_pattern_length = min_pattern_length
        self.max_pattern_length = max_pattern_length
        self.min_occurrences = min_occurrences
        self.use_sequitur = use_sequitur
        self.siatec = SIATEC(
            min_length=min_pattern_length,
            max_length=max_pattern_length,
            min_occurrences=min_occurrences
        )
        if use_sequitur:
            self.sequitur = Sequitur()
    
    def extract_from_piece(
        self,
        piece: DiatonicPiece,
        segments: List[KeySegment]
    ) -> List[SegmentPatterns]:
        """Extract patterns from all segments of a piece.
        
        Args:
            piece: DiatonicPiece to analyze
            segments: Key segments from segmentation
            
        Returns:
            List of SegmentPatterns, one per segment
        """
        results: List[SegmentPatterns] = []
        for segment_id, segment in enumerate(segments):
            segment_notes = self._get_segment_notes(piece, segment)
            if len(segment_notes) < self.min_pattern_length:
                continue
            diatonic_notes = self._convert_to_diatonic(segment_notes, segment.key)
            patterns = self.siatec.analyze(
                notes=diatonic_notes,
                piece_id=piece.id,
                segment_id=segment_id
            )
            if self.use_sequitur and patterns:
                patterns = self._apply_sequitur(patterns, piece.id, segment_id)
            results.append(SegmentPatterns(
                piece_id=piece.id,
                segment_id=segment_id,
                key=segment.key,
                patterns=patterns
            ))
        return results
    
    def _get_segment_notes(
        self,
        piece: DiatonicPiece,
        segment: KeySegment
    ) -> List:
        """Extract notes within segment bar range.
        
        Args:
            piece: DiatonicPiece containing notes
            segment: KeySegment defining bar range
            
        Returns:
            List of notes within segment boundaries
        """
        all_notes = piece.notes()
        segment_notes: List = []
        for note in all_notes:
            if segment.start_bar <= note.bar < segment.end_bar:
                segment_notes.append(note)
        return segment_notes
    
    def _convert_to_diatonic(
        self,
        notes: List,
        key: Key
    ) -> List[DiatonicNote]:
        """Convert chromatic notes to diatonic representation.
        
        Args:
            notes: List of notes with chromatic pitches
            key: Key context for conversion
            
        Returns:
            List of DiatonicNote with scale degrees and accidentals
        """
        diatonic_notes: List[DiatonicNote] = []
        for note in notes:
            scale_degree, accidental = key.pitch_to_scale_degree(note.midiNote)
            diatonic_note = DiatonicNote(
                scale_degree=scale_degree,
                accidental=accidental,
                duration=note.Duration,
                offset=note.Offset
            )
            diatonic_notes.append(diatonic_note)
        return diatonic_notes
    
    def _apply_sequitur(
        self,
        patterns: List[DiscoveredPattern],
        piece_id: int,
        segment_id: int
    ) -> List[DiscoveredPattern]:
        """Apply Sequitur to discover hierarchical pattern structure.
        
        Args:
            patterns: Flat patterns from SIATEC
            piece_id: Piece identifier
            segment_id: Segment identifier
            
        Returns:
            Hierarchical patterns (may include compound patterns)
        """
        hierarchical = self.sequitur.analyze(patterns, piece_id, segment_id)
        result: List[DiscoveredPattern] = []
        for hp in hierarchical:
            if hp.is_terminal:
                result.append(DiscoveredPattern(
                    pattern=hp.pattern,
                    occurrences=hp.occurrences
                ))
        return result
