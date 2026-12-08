"""Run REAPER on a Windows desktop -- a hidden one of its own, or the interactive one -- and read its
render dialog.

REAPER has no true no-GUI render mode: `-renderproject` starts the whole application, which opens its
main window and a render-progress dialog, renders, and exits. STARTUPINFO `SW_HIDE` governs only a
process's FIRST window, and REAPER shows its windows itself. A window belongs to the DESKTOP its thread
runs on, and only the desktop the user is switched to is ever displayed. So a hidden render starts
REAPER on a desktop created for that render and closed after it: its windows exist and REAPER behaves
exactly as on screen, but none is seen (operator 2026-09-17: "change reaper so that it runs hidden
windows").

Which desktop is the caller's decision (operator 2026-12-08: "show if no license, hide with license"):
an unlicensed REAPER opens an evaluation notice at startup that someone must click, which no one can
on a hidden desktop. A MODAL dialog -- that notice, a missing file, a plugin error -- is bounded either
way: a process still running after the timeout is killed and refused, naming the cause (L021).

Windows only, by construction: a desktop is a Win32 object. The caller decides the platform.
"""
import ctypes
import os
import subprocess
import time
from collections.abc import Callable
from ctypes import wintypes

from publisher.reaper_dialog_progress import ReaperDialogProgress

_INTERACTIVE_DESKTOP: str = "default"
_DESKTOP_READ_OBJECTS: int = 0x0001
# Access to a hidden desktop for the process started on it (DESKTOP_* rights, all of them).
_GENERIC_ALL: int = 0x10000000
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
    user32.CreateDesktopW.restype = wintypes.HANDLE
    user32.CreateDesktopW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR, ctypes.c_void_p,
                                      wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p]
    user32.OpenDesktopW.restype = wintypes.HANDLE
    user32.OpenDesktopW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    user32.CloseDesktop.argtypes = [wintypes.HANDLE]
    kernel32.WaitForSingleObject.restype = wintypes.DWORD
    kernel32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    kernel32.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
    kernel32.TerminateProcess.argtypes = [wintypes.HANDLE, wintypes.UINT]
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    return user32, kernel32


def _desktop(user32: ctypes.WinDLL, *, hidden: bool, monitored: bool) -> tuple[str, int | None]:
    """The desktop to start on, and a handle to it when one is needed: a hidden desktop is created
    (and must be closed); the interactive one is opened only to read the render dialog on it."""
    if hidden:
        name: str = f"serenda-render-{os.getpid()}"
        handle = user32.CreateDesktopW(name, None, None, 0, _GENERIC_ALL, None)
        assert handle, f"could not create a hidden desktop (Win32 error {ctypes.get_last_error()})"
        return name, handle
    if not monitored:
        return _INTERACTIVE_DESKTOP, None
    return _INTERACTIVE_DESKTOP, user32.OpenDesktopW(_INTERACTIVE_DESKTOP, 0, False, _DESKTOP_READ_OBJECTS)


def _start(kernel32: ctypes.WinDLL, cmd: list[str], desktop_name: str) -> _ProcessInformation:
    """Start *cmd* with its windows on *desktop_name*; refuse, naming the Win32 error, when it cannot."""
    info = _StartupInfo()
    info.cb = ctypes.sizeof(info)
    info.lpDesktop = f"winsta0\\{desktop_name}"
    process = _ProcessInformation()
    command_line = ctypes.create_unicode_buffer(subprocess.list2cmdline(cmd))
    started: bool = bool(kernel32.CreateProcessW(
        None, command_line, None, None, False, 0, None, None, ctypes.byref(info), ctypes.byref(process)))
    assert started, (
        f"could not start {cmd[0]!r} on desktop {desktop_name!r} (Win32 error {ctypes.get_last_error()}); "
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


def _overrun_message(cmd: list[str], timeout_s: int, *, hidden: bool) -> str:
    if hidden:
        return (f"{cmd[0]!r} had not exited after {timeout_s}s on its hidden desktop and was killed. A render "
                f"that long is a MODAL DIALOG no one can see -- a missing file or a plugin error. Open the "
                f".rpp in REAPER by hand to see it, fix the cause, and render again.")
    return (f"{cmd[0]!r} did not finish within {timeout_s}s and was stopped. If REAPER shows a MODAL DIALOG "
            f"during the render, resolve the reported missing file or plugin error before trying again.")


def run_on_desktop(
    *, cmd: list[str], timeout_s: int, hidden: bool, report: Callable[[int], None] | None = None,
) -> int:
    """Run *cmd* on a hidden desktop of its own (*hidden*) or on the interactive one, wait for it to
    exit, and return its exit code. Stop the process after *timeout_s* so an unanswered dialog cannot
    hang the job. When requested, report readings from this REAPER process's render dialog while
    waiting for it to exit."""
    user32, kernel32 = _win32()
    desktop_name, desktop = _desktop(user32, hidden=hidden, monitored=report is not None)
    process: _ProcessInformation = _start(kernel32, cmd, desktop_name)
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
    assert waited != _WAIT_TIMEOUT, _overrun_message(cmd, timeout_s, hidden=hidden)
    return int(code.value)
