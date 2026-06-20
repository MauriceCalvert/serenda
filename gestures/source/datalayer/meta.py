from dataclasses import dataclass
from typing import List, Optional, Any
from source.datalayer.basemodel import BaseModel
from source.datalayer.db import get_db

@dataclass
class Meta(BaseModel):
    piece: int
    type: str
    value: Any
    table_name = 'tMeta'
    fields = ('piece', 'type', 'value')

    def __init__(self, piece: Optional[int] = None, type: Optional[str] = None, value: Optional[Any] = None):
        super().__init__(piece=piece, type=type, value=value)

    def __str__(self):
        return self.__repr__()

    def __repr__(self):
        return f'{self.piece} {self.type} {self.value}'

    @classmethod
    def get_by_type(cls, piece: int, type: str) -> Optional['Meta']:
        data = cls.select(f"select * from {cls.table_name} where piece={piece} and type='{type}'")
        if data:
            return data[0]
        else:
            return None

    @classmethod
    def get_for_piece(cls, piece: int) -> Optional[list['Meta']]:
        data = cls.select(f"select * from {cls.table_name} where piece={piece}")
        if data:
            return data
        else:
            return None
