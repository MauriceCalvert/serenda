"""Run REAPER on the interactive Windows desktop and read its render dialog."""
import ctypes
import subprocess
import time
from collections.abc import Callable
from ctypes import wintypes

from publisher.reaper_dialog_progress import ReaperDialogProgress

_DESKTOP_NAME: str = "default"
_DESKTOP_READ_OBJECTS: int = 0x0001
# WaitForSingleObject's result when the wait ran out.
_WAIT_TIMEOUT: int = 0x00000102
_MS_PER_S: int = 1000
# The exit code a render killed for over-running is recorded under.
_KILLED_EXIT_CODE: int = 1
_PROGRESS_POLL_MS: int = 200


class _StartupInfo(ctypes.Structure):
    _fields_ = [
        ("cb", wintypes.DWORD), ("lpReserved", wintypes.LPWSTR), ("lpDesktop", wintypes.LPWSTR),
        ("lpTitle", wintypes.LPWSTR), ("dwX", wintypes.DWORD), ("dwY", wintypes.DWORD),
        ("dwXSize", wintypes.DWORD), ("dwYSize", wintypes.DWORD), ("dwXCountChars", wintypes.DWORD),
        ("dwYCountChars", wintypes.DWORD), ("dwFillAttribute", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD), ("wShowWindow", wintypes.WORD), ("cbReserved2", wintypes.WORD),
        ("lpReserved2", ctypes.POINTER(ctypes.c_byte)), ("hStdInput", wintypes.HANDLE),
        ("hStdOutput", wintypes.HANDLE), ("hStdError", wintypes.HANDLE)]


class _ProcessInformation(ctypes.Structure):
    _fields_ = [("hProcess", wintypes.HANDLE), ("hThread", wintypes.HANDLE),
                ("dwProcessId", wintypes.DWORD), ("dwThreadId", wintypes.DWORD)]


def _win32() -> tuple[ctypes.WinDLL, ctypes.WinDLL]:
    """user32 and kernel32 with the signatures used here (a HANDLE is pointer-sized, never an int)."""
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    user32.OpenDesktopW.restype = wintypes.HANDLE
    user32.OpenDesktopW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    user32.CloseDesktop.argtypes = [wintypes.HANDLE]
    kernel32.WaitForSingleObject.restype = wintypes.DWORD
    kernel32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    kernel32.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
    kernel32.TerminateProcess.argtypes = [wintypes.HANDLE, wintypes.UINT]
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    return user32, kernel32


def _start(kernel32: ctypes.WinDLL, cmd: list[str]) -> _ProcessInformation:
    """Start *cmd* on the interactive desktop; refuse, naming the Win32 error, when it cannot."""
    info = _StartupInfo()
    info.cb = ctypes.sizeof(info)
    info.lpDesktop = f"winsta0\\{_DESKTOP_NAME}"
    process = _ProcessInformation()
    command_line = ctypes.create_unicode_buffer(subprocess.list2cmdline(cmd))
    started: bool = bool(kernel32.CreateProcessW(
        None, command_line, None, None, False, 0, None, None, ctypes.byref(info), ctypes.byref(process)))
    assert started, (
        f"could not start {cmd[0]!r} on the interactive desktop (Win32 error {ctypes.get_last_error()}); "
        f"check the executable path in reaper.yaml")
    return process


def _wait_with_progress(
    *, kernel32: ctypes.WinDLL, process: _ProcessInformation, timeout_s: int,
    observer: ReaperDialogProgress, report: Callable[[int], None],
) -> int:
    deadline = time.monotonic() + timeout_s
    last: int | None = None
    while (remaining_ms := int((deadline - time.monotonic()) * _MS_PER_S)) > 0:
        waited = kernel32.WaitForSingleObject(process.hProcess, min(remaining_ms, _PROGRESS_POLL_MS))
        if waited != _WAIT_TIMEOUT:
            return int(waited)
        percent = observer.percentage()
        if percent is not None and percent != last:
            report(percent)
            last = percent
    return int(kernel32.WaitForSingleObject(process.hProcess, 0))


def run_on_interactive_desktop(
    *, cmd: list[str], timeout_s: int, report: Callable[[int], None] | None = None,
) -> int:
    """Run *cmd* visibly, wait for it to exit, and return its exit code. Stop the process after
    *timeout_s* so an unanswered dialog cannot hang the job. When requested, report readings
    from this REAPER process's render dialog while waiting for it to exit."""
    user32, kernel32 = _win32()
    desktop = user32.OpenDesktopW(_DESKTOP_NAME, 0, False, _DESKTOP_READ_OBJECTS) if report is not None else None
    process: _ProcessInformation = _start(kernel32, cmd)
    if report is None:
        waited = kernel32.WaitForSingleObject(process.hProcess, timeout_s * _MS_PER_S)
    else:
        observer = ReaperDialogProgress(user32=user32, desktop=desktop, process_id=process.dwProcessId)
        waited = _wait_with_progress(kernel32=kernel32, process=process, timeout_s=timeout_s,
                                     observer=observer, report=report)
    if waited == _WAIT_TIMEOUT:
        kernel32.TerminateProcess(process.hProcess, _KILLED_EXIT_CODE)
    code = wintypes.DWORD()
    kernel32.GetExitCodeProcess(process.hProcess, ctypes.byref(code))
    for handle in (process.hThread, process.hProcess):
        kernel32.CloseHandle(handle)
    if desktop:
        user32.CloseDesktop(desktop)
    assert waited != _WAIT_TIMEOUT, (
        f"{cmd[0]!r} did not finish within {timeout_s}s and was stopped. If REAPER shows a MODAL DIALOG "
        f"during the render, resolve the reported missing file or plugin error before trying again.")
    return int(code.value)
