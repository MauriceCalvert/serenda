# lawcheck: vendored
from typing import TypeVar, Union
T = TypeVar('T', int, float)

def clamp(x: Union[int, float], min_val: T, max_val: T) -> T:
    assert type(min_val) == type(max_val), "min_val and max_val must be same type"
    result = max(min_val, min(x, max_val))
    return type(min_val)(result)
