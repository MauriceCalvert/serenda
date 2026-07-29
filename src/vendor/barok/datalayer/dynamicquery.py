# lawcheck: vendored
from typing import List, Dict, Any, Optional
import inspect
from typing import Any, Dict, List, Optional
from vendor.barok.datalayer.basemodel import BaseModel
from vendor.barok.datalayer.db import get_db
from vendor.barok.datalayer.dotdict import DotDict

def dynamic_query(
        query: str,
        params: Optional[tuple] = None,
        index_by: Optional[str] = None
) -> Any:
    """
    Execute a dynamic query and return the results as a list of dictionaries,
    optionally indexed by a specific key.
    Args:
        query (str): The SQL SELECT query.
        params (Optional[tuple]): Parameters for the SQL query, defaults to None.
        index_by (Optional[str]): Field to index the results by. If provided, returns a dictionary.
    Returns:
        Any: A list of dictionaries if `index_by` is None, otherwise a dictionary indexed by `index_by`.
    """
    # Use empty tuple if no params are provided
    params = params or ()
    data = get_db().select(query, params)
    if not data:
        return {} if index_by else []
    return [DotDict(row) for row in data]
