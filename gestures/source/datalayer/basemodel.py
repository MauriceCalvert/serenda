import sqlite3
from typing import List, Tuple, Any, Optional, Type, TypeVar, Dict, Union
from enum import Enum
from typing import List, Dict, Any, Optional
import inspect
from source.datalayer.db import get_db
# Generic type for BaseModel
T = TypeVar('T', bound='BaseModel')

class BaseModel:
    """
    A base class for models to interact with the database using DatabaseManager.
    """
    table_name: str  # Name of the table associated with the model
    fields: Tuple[str, ...]  # Fields in the table
    _ID: Optional[int] = None  # Primary Key ID of the record

    def __init__(self, **kwargs: Any) -> None:
        """
        Initialize a model instance with the provided fields.
        """
        self._ID = kwargs.pop('ID', None)  # Extract ID if provided
        for field in self.fields:
            setattr(self, field, kwargs.get(field))  # Set other fields as attributes

    @property
    def ID(self) -> int:
        """
        Get the ID of the model instance.
        Returns:
            int: The ID of the instance.
        """
        if self._ID is None:
            raise ValueError("ID is not set.")
        return self._ID

    @ID.setter
    def ID(self, value: int) -> None:
        """
        Set the ID of the model instance.
        Args:
            value (int): The ID value to set.
        """
        self._ID = value

    def add(self):
        """
        Create a new record in the database from self
        """
        fields = ', '.join(self.fields)
        placeholders = ', '.join(['?' for _ in self.fields])
        query = f'INSERT INTO {self.table_name} ({fields}) VALUES ({placeholders})'
        values = tuple(getattr(self, f) for f in self.fields)
        inserted_row = get_db().execute_insert(query, values)
        id_value = inserted_row.pop('ID')
        self._ID = id_value
        pass

    @classmethod
    def bulk_insert(cls: Type[T], data: list[Dict[str, Any]]) -> None:
        """
        Perform a bulk insert into the database.
        Args:
            data (list[Dict[str, Any]]): A list of dictionaries containing the field values to insert.
        """
        if not data:
            return
        fields = tuple(data[0].keys())
        if 'ID' in fields:
            raise ValueError(f'Invalid bulk insert: {cls.table_name} ID cannot be updated')
        placeholders = ', '.join(['?' for _ in fields])
        query = f'INSERT INTO {cls.table_name} ({", ".join(fields)}) VALUES ({placeholders})'
        values = [tuple(cls._process_value(item[field]) for field in fields) for item in data]
        get_db().execute_many(query, values)

    @classmethod
    def bulk_update(cls: Type[T], updates: list[Tuple[str, Any, int]]) -> None:
        """
        Perform a bulk update on the database.
        Args:
            updates (list[Tuple[str, Any, int]]): A list of tuples (field, value, ID) for updating records.
        """
        if not updates:
            return
        update_dict: Dict[str, list[Tuple[Any, int]]] = {}
        for field, value, id_ in updates:
            if field not in cls.fields or field == 'ID':
                raise ValueError(f'Invalid bulk update: {cls.table_name} field "{field}" is invalid')
            update_dict.setdefault(field, []).append((value, id_))
        for field, values in update_dict.items():
            query = f'UPDATE {cls.table_name} SET {field} = ? WHERE ID = ?'
            get_db().execute_many(query, values)

    @classmethod
    def create(cls: Type[T], **kwargs: Any) -> T:
        """
        Create a new record in the database.
        Args:
            **kwargs (Any): Field values for the new record.
        Returns:
            T: The created model instance.
        """
        processed_kwargs = cls._process_input(kwargs)
        fields = ', '.join(processed_kwargs.keys())
        placeholders = ', '.join(['?' for _ in processed_kwargs])
        query = f'INSERT INTO {cls.table_name} ({fields}) VALUES ({placeholders})'
        inserted_row = get_db().execute_insert(query, tuple(processed_kwargs.values()))
        id_value = inserted_row.pop('ID')
        result = cls(**inserted_row)
        result.ID = id_value
        return result

    @classmethod
    def delete(cls, id: int) -> None:
        """
        Delete a record by ID.
        Args:
            id (int): The ID of the record to delete.
        """
        get_db().execute(f'DELETE FROM {cls.table_name} WHERE ID = ?', (id,))

    @classmethod
    def select(cls: Type[T], query: str = None) -> Optional[list[T]]:
        if query is None:
            query = f"SELECT * FROM {cls.table_name} ORDER BY ID"
        data = get_db().select(query)
        if data is None:
            return None
        result = cls._create_objects(data)
        return result

    @classmethod
    def get_by_id(cls: Type[T], id: int) -> Optional[T]:
        """
        Get a record by ID.
        Args:
            id (int): The ID of the record.
        Returns:
            Optional[T]: The model instance or None if not found.
        """
        query = f"SELECT * FROM {cls.table_name} WHERE ID = ?"
        data = get_db().select(query, (id,))
        if data is None:
            return None
        result = cls._create_object(data[0])  # Assuming a single-object creation helper exists
        return result

    @classmethod
    def _create_object(cls, result: Dict[str, Any]) -> T:
        """
        Create a model instance from a dictionary result.
        Args:
            result (Dict[str, Any]): The result dictionary.
        Returns:
            T: A model instance.
        """
        row: dict = dict(result)
        _ID = row.pop('ID', None)  # Extract ID if provided
        instance = cls(**row)
        instance.ID = _ID
        return instance

    @classmethod
    def _create_objects(cls, results: list[Dict[str, Any]]) -> list[T]:
        """
        Create a list of model instances from query results.
        Args:
            results (list[Dict[str, Any]]): A list of result dictionaries.
        Returns:
            list[T]: A list of model instances.
        """
        return [cls._create_object(row) for row in results]

    @staticmethod
    def _process_value(value: Any) -> Union[str, int, float, None]:
        """
        Process a value before inserting/updating it in the database.
        Args:
            value (Any): The value to process.
        Returns:
            Union[str, int, float, None]: The processed value.
        """
        return value.value if isinstance(value, Enum) else value

    @classmethod
    def _process_input(cls, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process input data for insertion/updating.
        Args:
            data (Dict[str, Any]): Input data dictionary.
        Returns:
            Dict[str, Any]: Processed input data.
        """
        return {k: cls._process_value(v) for k, v in data.items()}
    # def update(self) -> None:
    #     """
    #     Update the current record in the database.
    #     """
    #     fields = [f for f in self.fields if f != 'ID']
    #     set_clause = ', '.join([f'{field} = ?' for field in fields])
    #     values = [self._process_value(getattr(self, field)) for field in fields] + [self.ID]
    #     query = f'UPDATE {self.table_name} SET {set_clause} WHERE ID = ?'
    #     get_db().execute(query, tuple(values))

    def update(self, **kwargs: Any) -> None:
        """
        Update a record by ID with specified fields.
        Args:
            **kwargs (Any): The fields to update.
        """
        processed_kwargs = self._process_input(kwargs)
        set_clause = ', '.join([f'{k} = ?' for k in processed_kwargs.keys()])
        values = list(processed_kwargs.values()) + [self._ID]
        query = f'UPDATE {self.table_name} SET {set_clause} WHERE ID = ?'
        get_db().execute(query, tuple(values))
