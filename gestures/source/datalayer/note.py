from dataclasses import dataclass
from math import isclose
from typing import Optional
from source.datalayer.basemodel import BaseModel
from source.utility.constants import MIDI_REST, MIDI_HIGHEST, MIDI_LOWEST, QUANTEPSILON, MIDI_PIECE_CHANGE
from source.utility.midinotename import *

def valid_pitch(pitch: int):
    if MIDI_LOWEST <= pitch <= MIDI_HIGHEST:
        return True
    return False

@dataclass
class Note(BaseModel):
    """
    Represents a note with:
        an offset in the piece, in whole notes
        a midi pitch
        a duration, in whole notes, that the pitch will sound
        a length of time (IOI), in whole notes, before the next pitch sounds
        N.B. if Length<Duration the next pitch sounds before this pitch finishes
             if Length=Duration the next pitch sounds immediately after this pitch
             if Length>Duration there is a rest (Length-Duration) before the next pitch sounds
        Lengths are set by normalise() in Piece.py, which uses chordify() in chord.py
    """
    track: int
    midiNote: int
    rawOffset: float # Whole notes
    rawDuration: float # Whole notes
    Semitones: Optional[int] = None
    Offset: Optional[float] = None # Whole notes
    Duration: Optional[float] = None # Whole notes
    Length:  Optional[float] = None # Whole notes. The time until the onset of the next note (IOI)
    bar: Optional[int] = None
    beat: Optional[float] = None
    reflect: Optional[int] = None
    lyric: Optional[str] = None
    table_name = 'tNote'
    fields = ('track', 'midiNote', 'Offset', 'Duration', 'rawOffset', 'rawDuration',
              'bar', 'beat')

    def __init__(self,
                 midiNote: int,
                 Offset: float,
                 Duration: float,
                 bar: Optional[int] = None,
                 beat: Optional[float] = None,
                 track: int = 0,
                 rawOffset: Optional[float] = None,
                 rawDuration: Optional[float] = None,
                 reflect: Optional[int] = None
    ):
        if midiNote == MIDI_PIECE_CHANGE:
            pass
        elif midiNote != MIDI_REST:
            assert valid_pitch(midiNote),f"Invalid midi note offset {midiNote}"
            assert Offset >= 0,f"Invalid offset {Offset}"
            assert 0 < Duration,f"Invalid duration {Duration}"
            assert Duration >= QUANTEPSILON, f"Duration {Duration} below minimum {QUANTEPSILON}"
        if rawDuration is None:
            rawDuration = Duration
        if rawOffset is None:
            rawOffset = Offset
        super().__init__(track=track,
                         midiNote=midiNote,
                         rawOffset=rawOffset,
                         rawDuration=rawDuration,
                         Offset=Offset,
                         Duration=Duration,
                         bar=bar,
                         beat=beat)
        self.reflect = reflect if reflect is not None else 0
        self.lyric: str = None

    def clone(self) -> 'Note':
        """Creates and returns a copy of the current Note instance."""
        result: Note = self.__class__.__new__(self.__class__)
        result.__dict__ = self.__dict__.copy()
        return result

    def __eq__(self, other):
        if not isinstance(other, Note):
            return NotImplemented
        if self.midiNote != other.midiNote:
            return False
        if self.Offset is None or self.Duration is None:
            this_offset = self.rawOffset
            this_duration = self.rawDuration
        else:
            this_offset = self.Offset
            this_duration = self.Duration
        if other.Offset is None or other.Duration is None:
            other_offset = other.rawOffset
            other_duration = other.rawDuration
        else:
            other_offset = other.Offset
            other_duration = other.Duration
        result: bool =  (isclose(this_offset, other_offset, rel_tol=1e-6) and
                          isclose(this_duration, other_duration, rel_tol=1e-6)
                         )
        return result

    def __lt__(self, other: 'Note'):
        return self.midiNote < other.midiNote

    def __str__(self):
        if self.midiNote == MIDI_REST:
            note_name = 'REST'
        else:
            note_name = midi_to_note_octave(self.midiNote)
        bar = f" Bar {self.bar}" if self.bar and self.bar >= 1 else ""
        beat = f" Beat {self.beat}" if self.beat and self.beat >= 1 else ""
        length: str = f" Length {self.Length}" if self.Length else ""
        lyric: str = f" Lyric {self.lyric}" if self.lyric else ""
        return (f"Note(Track {self.track} {note_name} Midi {self.midiNote} "
                f"Offset {self.Offset} Duration {self.Duration}{length}{bar}{beat}{lyric}")

    def __repr__(self):
        return self.__str__()

    @staticmethod
    def csv_header():
        return "offset,midi,duration,track,length,bar,beat,pitch,lyric"

    @property
    def csv(self):
        if self.midiNote == MIDI_REST:
            note_name = 'REST'
        else:
            note_name = midi_to_note_octave(self.midiNote)
        length: str = f"{self.Length:.6g}" if self.Length else ""
        bar = f"{self.bar}" if self.bar and self.bar >= 1 else ""
        beat = f"{self.beat}" if self.beat and self.beat >= 1 else ""
        lyric: str = f"{self.lyric}" if self.lyric else ""
        return (f"{self.Offset:.6g},{self.midiNote},{self.Duration:.6g},{self.track},"
                f"{length},{bar},{beat},{note_name},{lyric}")

    @property
    def name(self):
        return f'{midi_to_note_octave(self.midiNote)} {self.midiNote} {self.Duration:.5f}'

    @staticmethod
    def rest(offset: float=0.0, duration: float=1.0) -> 'Note':
        result = Note(
            track=0,
            rawOffset=offset,
            rawDuration=duration,
            midiNote=MIDI_REST,
            Duration=duration,
            Offset=offset
        )
        return result

    def same(self, other: "Note"):
        if not isinstance(other, Note):
            return NotImplemented
        if self.midiNote != other.midiNote:
            return False
        if self.Duration != other.Duration:
            return False
        return True

    @property
    def white(self) -> bool:
        """Returns True if the given MIDI note number corresponds to a white key."""
        return self.midiNote % 12 in {0, 2, 4, 5, 7, 9, 11}
