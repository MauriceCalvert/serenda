from dataclasses import dataclass
from itertools import groupby
from typing import List
from source.datalayer.note import Note
from source.utility.quantise import quantise_duration, quantise_offset, MIN_DURATION, MAX_DURATION
from source.utility.utilities import clamp

@dataclass
class Chord:
    """
    Represents a set of notes to be played at the same instant.
    """
    treble: Note # the highest note
    bass: list[Note] # the lower notes, sorted descending on midi pitch

    def __init__(self, notes: list[Note]):
        assert len(notes) > 0, 'Chord notes cannot be empty'
        self.treble = notes[0]
        self.bass = []
        if len(notes) > 1:
            bass: list[Note] = sorted(notes[1:], key=lambda n: (n.Offset, -n.midiNote, n.Duration))
            seen: dict[int,bool] = {self.treble.midiNote: True}
            for b in bass:
                if b.midiNote in seen:
                    continue
                if b.midiNote >= self.treble.midiNote:
                    continue
                seen[b.midiNote] = True
                self.bass.append(b)
        if len(self.bass) > 0:
            assert all(n.Offset == self.treble.Offset for n in self.bass), \
                "All bass notes in a chord must have offset==treble offset"

    def __str__(self):
        t: str = self.treble.name
        b: str = ('+' + ','.join([note.name for note in self.bass])) if len(self.bass) > 0 else ''
        return t + b

    def __repr__(self):
        return self.__str__()

    @property
    def notes(self) -> list[Note]:
        return [self.treble] + self.bass

def chordify(notes: list[Note], time_num: int = 4, time_den: int = 4) -> list['Chord']:
    """
    Group notes in a piece into chords and set notes' Length property
    """
    result: list[Chord] = []
    ordered: list[Note] = sorted(notes, key=lambda n: (n.Offset, -n.midiNote, n.Duration))
    for offset, group in groupby(ordered, key=lambda x: x.Offset):
        chord: Chord = Chord(list(group))
        if result:
            prev_chord: Chord = result[-1]
            delta: float = chord.treble.Offset - prev_chord.treble.Offset
            length: float = max(prev_chord.treble.Duration, delta)
            prev_chord.treble.Length = length
            for bass_note in prev_chord.bass:
                length_bass: float = max(bass_note.Duration, delta)
                bass_note.Length = clamp(quantise_duration(length_bass), MIN_DURATION, MAX_DURATION)
        result.append(chord)
    if result:
        result[-1].treble.Length = result[-1].treble.Duration
        for bass_note in result[-1].bass:
            bass_note.Length = bass_note.Duration
    return result
