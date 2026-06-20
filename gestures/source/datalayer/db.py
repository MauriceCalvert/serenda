import os
import sqlite3
import sys
import threading
import time
from typing import List, Tuple, Optional, Union, Any, Dict
from source.utility.getprojectpath import get_project_path
__all__ = [
    'DatabaseManager',
    'open_database',
    'get_db',
]
# Global variable for the singleton DatabaseManager instance
_db_instance: Optional['DatabaseManager'] = None

def open_database(platform: str, db_name: str) -> 'DatabaseManager':
    """
    Initialize the global DatabaseManager instance with the given database name.
    Args:
        platform (str): The platform type (e.g., 'pc').
        db_name (str): The name of the database file.
    Returns:
        DatabaseManager: The initialized DatabaseManager instance.
    """
    if id(sys.modules['source.datalayer.db']) != id(sys.modules[__name__]):
        expected = sys.modules.get('datalayer.db')
        actual = sys.modules.get(__name__)
        print(f"[debug] module mismatch:")
        print(f"  expected: {expected.__name__} from {getattr(expected, '__file__', '?')}")
        print(f"  actual:   {actual.__name__} from {getattr(actual, '__file__', '?')}")
    # forward slash for colab
    db_path: str
    if platform == 'pc':
        db_path = get_project_path(platform, rf'db\{db_name}.db')
    else:
        db_path = get_project_path(platform, rf'db/{db_name}.db')
    if not os.path.exists(db_path):
        raise FileNotFoundError(f"Database file not found at path: {db_path}")
    global _db_instance
    _db_instance = DatabaseManager(db_path)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    # SQLite performance optimizations
    cursor.execute('PRAGMA journal_mode = WAL;')
    cursor.execute('PRAGMA synchronous = NORMAL;')
    cursor.execute('PRAGMA temp_store = MEMORY;')
    cursor.execute('PRAGMA mmap_size = 30000000000;')  # 30GB
    cursor.execute('PRAGMA cache_size = -8000000;')  # 8MB
    cursor.execute('PRAGMA wal_checkpoint(FULL);')
    cursor.execute('PRAGMA wal_checkpoint(TRUNCATE);')
    cursor.close()
    conn.close()
    return _db_instance

def get_db() -> 'DatabaseManager':
    """
    Get the global DatabaseManager instance.
    Returns:
        DatabaseManager: The global DatabaseManager instance.
    Raises:
        RuntimeError: If the database has not been initialized.
    """
    if id(sys.modules['source.datalayer.db']) != id(sys.modules[__name__]):
        expected = sys.modules.get('datalayer.db')
        actual = sys.modules.get(__name__)
        print(f"[debug] module mismatch:")
        print(f"  expected: {expected.__name__} from {getattr(expected, '__file__', '?')}")
        print(f"  actual:   {actual.__name__} from {getattr(actual, '__file__', '?')}")
    global _db_instance
    if _db_instance is None:
        raise RuntimeError("DatabaseManager has not been initialized. Call `open_database` first.")
    return _db_instance

class DatabaseManager:

    def __init__(self, db_path: str, commit_interval: float=60.0) -> None:
        """
        Initialize the DatabaseManager.
        Args:
            db_path (str): The file path to the SQLite database.
        """
        self.db_path: str = db_path
        self.commit_interval: float = commit_interval
        self.last_commit: float = time.time()
        self.conn: sqlite3.Connection
        self.cursor: sqlite3.Cursor
        self.memory_conn: Optional[sqlite3.Connection] = None
        size: int = os.path.getsize(db_path)
        self.in_memory = False
        if size > 50 * 1e6: # and size < 2e9: # >2Gb=MemoryError
            self.in_memory = True
            print(f'{db_path} is {int(size // 1e6)}MB, loading to memory')
            self.load_db_into_memory()
            self.memory_conn.row_factory = sqlite3.Row
            self.conn = self.memory_conn
            self.conn.row_factory = sqlite3.Row
            self.memory_cursor = self.conn.cursor()
            self.cursor = self.conn.cursor()
        else:
            self.conn = sqlite3.Connection = sqlite3.connect(self.db_path)
            self.conn.row_factory = sqlite3.Row
            self.cursor = self.conn.cursor()

    def load_db_into_memory(self):
        """
        Load the disk database into an in-memory SQLite database.
        """
        disk_conn: sqlite3.Connection = sqlite3.connect(self.db_path)
        # !! debugging disk_conn.execute("PRAGMA journal_mode=DELETE;")  # Switch to rollback journal, reduce memory usage
        self.memory_conn = sqlite3.connect(":memory:")
        disk_conn.backup(self.memory_conn)  # Copy the entire database into memory
        disk_conn.close()

    def save_memory_to_disk(self) -> None:
        """
        Sync the in-memory database back to the on-disk database.
        """
        disk_conn: sqlite3.Connection = sqlite3.connect(self.db_path)
        disk_cursor = disk_conn.cursor()
        self.memory_conn.backup(disk_conn)
        disk_conn.commit()
        disk_cursor.execute('PRAGMA wal_checkpoint(FULL);')
        disk_cursor.execute('PRAGMA wal_checkpoint(TRUNCATE);')
        disk_cursor.close()
        disk_conn.commit()
        disk_conn.close()
        print("Database committed back to disk")

    def commit(self, final: bool=False) -> None:
        """
        Commit the current transaction.
        """
        if self.conn:
            self.conn.commit()
            if self.in_memory:
                now: float = time.time()
                if final:
                    print('Final commit...')
                if final or (now - self.last_commit >= self.commit_interval):
                    self.save_memory_to_disk()
                    self.last_commit = now
        else:
            raise ValueError("Can't commit, no connection")

    def execute(self, query: str, params: Optional[Tuple[Any, ...]]=None) -> int:
        if params is None:
            self.cursor.execute(query)
        else:
            self.cursor.execute(query, params)
        return self.cursor.rowcount

    def execute_insert(self, query: str, params: Optional[Tuple[Any, ...]]=None) -> Dict[str, Any]:
        """
        Execute an INSERT query and return the inserted row.
        Args:
            query (str): The SQL INSERT query.
            params (Tuple[Any, ...]): Parameters for the query.
        Returns:
            Dict[str, Any]: The inserted row as a dictionary.
        """
        self.cursor.execute(query, params)
        last_row_id: int = self.cursor.lastrowid
        table_name: str = query.split()[2]
        result = self.cursor.execute(f"SELECT * FROM {table_name} WHERE id = ?", (last_row_id,))
        return dict(self.cursor.fetchone())

    def execute_many(self, query: str, params: list[Tuple[Any, ...]]) -> int:
        """
        Execute a query with multiple sets of parameters.
        Args:
            query (str): The SQL query to execute.
            params (list[Tuple[Any, ...]]): A list of parameter tuples.
        Returns:
            int: The number of affected rows.
        """
        self.cursor.executemany(query, params)
        return self.cursor.rowcount
    # Helper functions for common database operations

    def fetch_one(self, query: str, params: Tuple[Any, ...] = ()) -> Optional[Dict[str, Any]]:
        """
        Fetch a single row from the database.
        Args:
            query (str): The SQL query to execute.
            params (Tuple[Any, ...]): Parameters for the query.
        Returns:
            Optional[Dict[str, Any]]: The first row of the result as a dictionary, or None.
        """
        results: list[Dict[str, Any]] = get_db().select(query, params)
        return results[0] if results else None

    def commit_savepoint(self, name: str):
        self.conn.execute(f'RELEASE SAVEPOINT {name}')

    def rollback(self) -> None:
        """
        Commit the current transaction.
        """
        if self.conn:
            self.cursor.execute("ROLLBACK;")

    def savepoint(self, name: str):
        self.conn.execute(f'SAVEPOINT {name}')

    def select(self, query: str, params: Optional[Tuple[Any, ...]]=None) -> list[dict]:
        if params is None:
            self.cursor.execute(query)
        else:
            self.cursor.execute(query, params)
        result = self.cursor.fetchall()
        return result

    def unsavepoint(self, name: str):
        self.conn.execute(f'ROLLBACK TO SAVEPOINT {name}')
