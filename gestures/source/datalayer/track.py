from dataclasses import dataclass
from typing import Optional, List
from source.datalayer.basemodel import BaseModel
from source.datalayer.db import get_db
from source.datalayer.note import Note

@dataclass
class Track(BaseModel):
    piece: int
    number: int
    name: Optional[str] = None
    instrument: Optional[int] = None
    table_name = 'tTrack'
    fields = ('piece', 'number', 'name', 'instrument')

    def __init__(self,
                 piece: Optional[int] = None,
                 number: Optional[int] = None,
                 name: Optional[str] = None,
                 instrument: Optional[int] = None):
        super().__init__(piece=piece, number=number, name=name, instrument=instrument)
        self._notes: list[Note] = []

    def __str__(self):
        return self.__repr__()

    def __repr__(self):
        return f'{self.piece} {self.number} {self.instrument}'

    def clone(self):
        result: Track = Track(self.piece,self.number,self.name,self.instrument)
        result.ID = self.ID
        return result

    @property
    def notes(self) -> list[Note]:
        if self._notes is None:
            self._notes = Note.select(f'select * from tnote where track={self.ID}')
            self._notes = sorted(self._notes, key=lambda x: (x.Offset, -x.midiNote, x.Duration))
        return self._notes

    @notes.setter
    def notes(self, value: list[Note]) -> None:
        if not isinstance(value, list) or not all(isinstance(note, Note) for note in value):
            raise ValueError("Notes must be a list of Note instances.")
        self._notes = sorted(value, key=lambda x: (x.Offset, -x.midiNote, x.Duration))
