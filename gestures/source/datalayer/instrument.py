from dataclasses import dataclass
from typing import Optional
from source.datalayer.basemodel import BaseModel
from source.datalayer.db import get_db

@dataclass
class Instrument(BaseModel):
    name: str
    polyphonic: bool
    midiNumber: Optional[int] = None
    stringed: Optional[int] = None
    keyboard: Optional[int] = None
    table_name = 'tInstrument'
    fields = ('name', 'polyphonic', 'midiNumber', 'stringed', 'keyboard')

    def __init__(self, name: str, polyphonic: bool, midiNumber: Optional[int] = None,
                 stringed: Optional[int] = None, keyboard: Optional[int] = None):
        super().__init__(name=name, polyphonic=polyphonic, midiNumber=midiNumber,
                         stringed=stringed,keyboard=keyboard)

    def __str__(self):
        return self.__repr__()

    def __repr__(self):
        return f'{self.ID} {self.name}'

    @classmethod
    def get_by_name(cls, name: str) -> Optional['Instrument']:
        nm: str = name.replace("'", "''")
        query: str = f"SELECT * FROM {cls.table_name} WHERE name = '{nm}'"
        result = cls.select(query)
        if len(result) == 0:
            return None
        return result[0]
