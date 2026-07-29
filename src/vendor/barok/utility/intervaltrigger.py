# lawcheck: vendored
import time
from typing import Callable

def interval_trigger(seconds: float, *, immediate: bool = False) -> Callable[[], bool]:
    next_time = [time.time() + (0 if immediate else seconds)]

    def should_trigger() -> bool:
        now = time.time()
        if now >= next_time[0]:
            next_time[0] = now + seconds
            return True
        return False
    return should_trigger
