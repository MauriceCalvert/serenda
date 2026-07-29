# lawcheck: vendored
from typing import List, Dict, Any, Optional
from vendor.barok.datalayer.db import get_db
import sqlite3

class DotDict:
    """ A simple class to enable dot notation access to dictionary keys. """

    def __init__(self, data: Any):
        if isinstance(data, sqlite3.Row):
            data = dict(data)  # Convert sqlite3.Row to a regular dictionary
        for key, value in data.items():
            setattr(self, key, value)

    def __getitem__(self, key):
        return getattr(self, key)

    def __repr__(self):
        return f"{self.__class__.__name__}({self.__dict__})"
