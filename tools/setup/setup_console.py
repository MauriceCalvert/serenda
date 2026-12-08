"""Keep a stray click from freezing setup's console window.

With QuickEdit on (the Windows default), a click inside the console starts a text selection,
and every program writing to that console blocks until Esc or Enter ends it. A long setup
looks hung at whatever line was last printed. Setup turns QuickEdit off while it runs and
restores the window's own mode when it exits.
"""

import ctypes
from collections.abc import Iterator
from contextlib import contextmanager
from ctypes import wintypes

_STD_INPUT_HANDLE = -10
_ENABLE_QUICK_EDIT_MODE = 0x0040
_ENABLE_EXTENDED_FLAGS = 0x0080


@contextmanager
def quick_edit_disabled() -> Iterator[None]:
    """Turn QuickEdit off for the duration; a no-op when stdin is not a console."""
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.GetStdHandle.restype = wintypes.HANDLE
    kernel32.GetConsoleMode.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
    kernel32.SetConsoleMode.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    handle = kernel32.GetStdHandle(_STD_INPUT_HANDLE)
    original = wintypes.DWORD()
    if not kernel32.GetConsoleMode(handle, ctypes.byref(original)):
        yield
        return
    kernel32.SetConsoleMode(handle, (original.value | _ENABLE_EXTENDED_FLAGS) & ~_ENABLE_QUICK_EDIT_MODE)
    try:  # lawcheck: L001 the window's own mode must come back however setup ends
        yield
    finally:
        kernel32.SetConsoleMode(handle, original.value)
