"""Run REAPER on a private desktop no one is looking at, so a render never puts a window on the screen.

REAPER has no true no-GUI render mode: `-renderproject` starts the whole application, which opens its
main window and a render-progress dialog, renders, and exits. Starting it hidden (STARTUPINFO
`SW_HIDE`) governs only the FIRST window a process shows, and REAPER shows its windows itself -- so
they still came up on the operator's screen (operator 2026-09-17: "change reaper so that it runs
hidden windows"). A window belongs to the DESKTOP its thread runs on, and only the desktop the user is
switched to is ever displayed. So the render's REAPER starts on a desktop created for that render and
closed after it: its windows exist and REAPER behaves exactly as before, but none is seen.

What hiding costs, and how it is paid. A MODAL dialog on the hidden desktop -- a missing file, a plugin
error -- can no longer be seen or dismissed, so the render would wait for ever. The one known modal is
refused before launch (`publisher.reverb_ir`); any other is bounded here: a process that has not exited
within the timeout is killed and refused, naming the likely cause (no silent hang, L021).

Windows only, by construction: a desktop is a Win32 object. The caller decides the platform.
"""
import ctypes
import os
import subprocess
import time
from collections.abc import Callable
from ctypes import wintypes

from publisher.reaper_dialog_progress import ReaperDialogProgress

# Access to the new desktop for the process started on it (DESKTOP_* rights, all of them).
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
    user32.CloseDesktop.argtypes = [wintypes.HANDLE]
    kernel32.WaitForSingleObject.restype = wintypes.DWORD
    kernel32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    kernel32.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
    kernel32.TerminateProcess.argtypes = [wintypes.HANDLE, wintypes.UINT]
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    return user32, kernel32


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
        f"could not start {cmd[0]!r} on a hidden desktop (Win32 error {ctypes.get_last_error()}); "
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


def run_on_hidden_desktop(
    *, cmd: list[str], timeout_s: int, report: Callable[[int], None] | None = None,
) -> int:
    """Run *cmd* on a desktop created for it, wait for it to exit, and return its exit code. A process
    still running after *timeout_s* is killed and refused: on a hidden desktop that is a modal dialog
    no one can see, never a render that is merely slow. When requested, report readings
    from this REAPER process's render dialog while waiting for it to exit."""
    user32, kernel32 = _win32()
    desktop_name: str = f"serenda-render-{os.getpid()}"
    desktop = user32.CreateDesktopW(desktop_name, None, None, 0, _GENERIC_ALL, None)
    assert desktop, f"could not create a hidden desktop (Win32 error {ctypes.get_last_error()})"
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
    user32.CloseDesktop(desktop)
    assert waited != _WAIT_TIMEOUT, (
        f"{cmd[0]!r} had not exited after {timeout_s}s on its hidden desktop and was killed. A render "
        f"that long is a MODAL DIALOG no one can see -- a missing file or a plugin error. Open the "
        f".rpp in REAPER by hand to see it, fix the cause, and render again.")
    return int(code.value)
