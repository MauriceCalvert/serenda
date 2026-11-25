"""Read REAPER's native progress control on a render's private Windows desktop."""
from __future__ import annotations

import ctypes
from collections.abc import Callable
from ctypes import wintypes

_DIALOG_CLASS: str = "#32770"
_PROGRESS_CLASS: str = "msctls_progress32"
# Verified on REAPER 7.78. Identify the render control without relying on the UI language.
_RENDER_PROGRESS_ID: int = 1079
_PBM_GETRANGE: int = 0x0407
_PBM_GETPOS: int = 0x0408
_SMTO_ABORTIFHUNG: int = 0x0002
_SMTO_ERRORONEXIT: int = 0x0020
_MESSAGE_TIMEOUT_MS: int = 80


class ReaperDialogProgress:
    """One observer for one REAPER process. An absent or busy dialog has no reading."""

    def __init__(self, *, user32: ctypes.WinDLL, desktop: int, process_id: int) -> None:
        self._user32 = user32
        self._desktop = desktop
        self._process_id = process_id
        self._callback = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        for enum in (user32.EnumDesktopWindows, user32.EnumChildWindows):
            enum.restype = wintypes.BOOL
            enum.argtypes = (wintypes.HANDLE, self._callback, wintypes.LPARAM)
        user32.GetWindowThreadProcessId.restype = wintypes.DWORD
        user32.GetWindowThreadProcessId.argtypes = (wintypes.HWND, ctypes.POINTER(wintypes.DWORD))
        user32.GetClassNameW.restype = ctypes.c_int
        user32.GetClassNameW.argtypes = (wintypes.HWND, wintypes.LPWSTR, ctypes.c_int)
        user32.GetDlgCtrlID.restype = ctypes.c_int
        user32.GetDlgCtrlID.argtypes = (wintypes.HWND,)
        user32.SendMessageTimeoutW.restype = wintypes.LPARAM
        user32.SendMessageTimeoutW.argtypes = (
            wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM,
            wintypes.UINT, wintypes.UINT, ctypes.POINTER(ctypes.c_size_t),
        )

    def _windows(self, enum: Callable[..., int], parent: int) -> list[int]:
        windows: list[int] = []

        @self._callback
        def collect(window: int, _parameter: int) -> bool:
            windows.append(window)
            return True

        enum(parent, collect, 0)
        return windows

    def _is_render_dialog(self, window: int) -> bool:
        process_id = wintypes.DWORD()
        self._user32.GetWindowThreadProcessId(window, ctypes.byref(process_id))
        return process_id.value == self._process_id and self._class(window) == _DIALOG_CLASS

    def _class(self, window: int) -> str:
        name = ctypes.create_unicode_buffer(256)
        self._user32.GetClassNameW(window, name, len(name))
        return name.value

    def _control(self) -> int | None:
        dialogs = self._windows(self._user32.EnumDesktopWindows, self._desktop)
        for dialog in filter(self._is_render_dialog, dialogs):
            for control in self._windows(self._user32.EnumChildWindows, dialog):
                if (self._user32.GetDlgCtrlID(control) == _RENDER_PROGRESS_ID
                        and self._class(control).casefold() == _PROGRESS_CLASS):
                    return control
        return None

    def _read(self, control: int, message: int, parameter: int = 0) -> int | None:
        result = ctypes.c_size_t()
        success = self._user32.SendMessageTimeoutW(
            control, message, parameter, 0, _SMTO_ABORTIFHUNG | _SMTO_ERRORONEXIT,
            _MESSAGE_TIMEOUT_MS, ctypes.byref(result),
        )
        return ctypes.c_int(result.value).value if success else None

    def percentage(self) -> int | None:
        control = self._control()
        if control is None:
            return None
        position = self._read(control, _PBM_GETPOS)
        low = self._read(control, _PBM_GETRANGE, 1)
        high = self._read(control, _PBM_GETRANGE)
        if position is None or low is None or high is None or high <= low or not low <= position <= high:
            return None
        return (position - low) * 100 // (high - low)
