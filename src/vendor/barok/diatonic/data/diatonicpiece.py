# lawcheck: vendored
"""Piece data wrapper."""
from typing import List, Optional
from vendor.barok.datalayer.piece import Piece
from vendor.barok.datalayer.note import Note


class DiatonicPiece(Piece):
    """Wrapper for database piece with diatonic analysis methods."""
    
    def __init__(
        self,
        sourceFile: str = None,
        origin: Optional[str] = None,
        path: Optional[str] = None,
        file: Optional[str] = None,
        composer: Optional[int] = None,
        ID: Optional[int] = None
    ):
        """Initialize DiatonicPiece.
        
        Args:
            sourceFile: Source file path
            origin: Origin identifier
            path: File path
            file: Filename
            composer: Composer ID
            ID: Piece ID
        """
        super().__init__(sourceFile, origin, path, file, composer, ID)
    
    @classmethod
    def from_piece(cls, piece: Piece) -> 'DiatonicPiece':
        """Create DiatonicPiece from existing Piece.
        
        Args:
            piece: Source Piece object
            
        Returns:
            DiatonicPiece with same data
        """
        dp = cls(
            sourceFile=piece.sourceFile,
            origin=piece.origin,
            path=piece.path,
            file=piece.file,
            composer=piece.composer,
            ID=piece.ID
        )
        dp._notes = piece._notes
        dp._tracks = piece._tracks
        dp._metas = piece._metas
        return dp

    @property
    def id(self) -> int:
        """Get piece ID."""
        return self.ID
    
    @property
    def filename(self) -> str:
        """Get piece filename."""
        return self.sourceFile

    def notes_by_bar(self) -> List[List[Note]]:
        """Group notes by bar number.
        
        Returns:
            List of note lists, one per bar
        """
        notes: List[Note] = self.notes()
        if not notes:
            return []
        max_bar: int = max(n.bar for n in notes if n.bar is not None)
        bars: List[List[Note]] = [[] for _ in range(max_bar + 1)]
        for note in notes:
            if note.bar is not None:
                bars[note.bar].append(note)
        return bars
    
    def note_to_interval(self) -> List[int]:
        """Convert notes to intervals from first note.
        
        Returns:
            List of intervals (first is always 0)
        """
        if not self._notes:
            return []
        first_pitch: int = self._notes[0].midiNote
        return [n.midiNote - first_pitch for n in self._notes]
    
    def transpose_midi_notes(
        self,
        semitones: int,
        start_offset: Optional[float] = None,
        end_offset: Optional[float] = None
    ) -> List[int]:
        """Transpose MIDI notes by semitones within optional time range.
        
        Args:
            semitones: Number of semitones to transpose
            start_offset: Start offset (inclusive, optional)
            end_offset: End offset (exclusive, optional)
            
        Returns:
            List of transposed pitches
        """
        notes_in_range: List[Note] = self._notes
        if start_offset is not None and end_offset is not None:
            notes_in_range = [
                n for n in self._notes 
                if start_offset <= n.Offset < end_offset
            ]
        return [n.midiNote + semitones for n in notes_in_range]
    
    def extract_durations(
        self,
        start_offset: Optional[float] = None,
        end_offset: Optional[float] = None
    ) -> List[float]:
        """Extract durations within optional time range.
        
        Args:
            start_offset: Start offset (inclusive, optional)
            end_offset: End offset (exclusive, optional)
            
        Returns:
            List of durations
        """
        notes_in_range: List[Note] = self._notes
        if start_offset is not None and end_offset is not None:
            notes_in_range = [
                n for n in self._notes 
                if start_offset <= n.Offset < end_offset
            ]
        return [n.Duration for n in notes_in_range]
    
    def extract_offsets(
        self,
        start_offset: Optional[float] = None,
        end_offset: Optional[float] = None
    ) -> List[float]:
        """Extract offsets within optional time range.
        
        Args:
            start_offset: Start offset (inclusive, optional)
            end_offset: End offset (exclusive, optional)
            
        Returns:
            List of offsets
        """
        notes_in_range: List[Note] = self._notes
        if start_offset is not None and end_offset is not None:
            notes_in_range = [
                n for n in self._notes 
                if start_offset <= n.Offset < end_offset
            ]
        return [n.Offset for n in notes_in_range]
    
    def extract_pitches_in_range(
        self,
        start_offset: Optional[float] = None,
        end_offset: Optional[float] = None
    ) -> List[int]:
        """Extract pitches in offset range.
        
        Args:
            start_offset: Start offset (inclusive, optional)
            end_offset: End offset (exclusive, optional)
            
        Returns:
            List of pitches in range
        """
        notes_in_range: List[Note] = self._notes
        if start_offset is not None and end_offset is not None:
            notes_in_range = [
                n for n in self._notes 
                if start_offset <= n.Offset < end_offset
            ]
        return [n.midiNote for n in notes_in_range]
