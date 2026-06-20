from dataclasses import dataclass
from typing import Optional
from source.datalayer.basemodel import BaseModel
from source.datalayer.db import get_db
from source.utility.autorepr import AutoRepr

@dataclass
class Composer(BaseModel, AutoRepr):
    hidden: int
    FullName: str
    Surname: str
    FirstNames: str
    Nationality: str
    Birth: int
    Death: int
    Baroque: int
    Classical: int
    Romantic: int
    Modern: int
    table_name = 'tComposer'
    fields = ('hidden','FullName','Surname','FirstNames','Nationality','Birth','Death',
              'Baroque','Classical','Romantic','Modern')

    def __init__(self,
                hidden: Optional[int] = None,
                FullName: Optional[str] = None,
                Surname: Optional[str] = None,
                FirstNames: Optional[str] = None,
                Nationality: Optional[str] = None,
                Birth: Optional[int] = None,
                Death: Optional[int] = None,
                Baroque: Optional[int] = None,
                Classical: Optional[int] = None,
                Romantic: Optional[int] = None,
                Modern: Optional[int] = None
    ):
        super().__init__(hidden=hidden,
                         FullName=FullName,
                         Surname=Surname,
                         FirstNames=FirstNames,
                         Nationality=Nationality,
                         Birth=Birth,
                         Death=Death,
                         Baroque=Baroque,
                         Classical=Classical,
                         Romantic=Romantic,
                         Modern=Modern)
