"""Run setup commands with diagnostics and bounded waits.

Every external program setup starts goes through ``run_setup_command``: it gets no console
input (a prompt fails at once instead of waiting), it reports that it is still running every
``_HEARTBEAT`` seconds so a long step never looks like a hang, and when its limit runs out its
whole process tree is stopped, so an installer's hidden child cannot keep setup waiting.
"""

import logging
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPORTS = ROOT / "output" / "setup"
_COMMAND_TIMEOUT = 20 * 60
_HEARTBEAT = 30
_KILL_WAIT = 30


class SetupError(Exception):
    """An expected setup failure with a user-facing recovery step."""


def _stop_tree(process: subprocess.Popen) -> None:
    """Stop *process* and every process it started; taskkill /T walks the parent links."""
    subprocess.run(["taskkill.exe", "/T", "/F", "/PID", str(process.pid)], stdin=subprocess.DEVNULL,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=_KILL_WAIT, check=False)
    process.kill()
    process.wait(timeout=_KILL_WAIT)


def _wait(label: str, process: subprocess.Popen, timeout: int, waiting_for: str) -> int | None:
    """Return the exit code, or None when *timeout* ran out; log a heartbeat while waiting."""
    started = time.monotonic()
    while (remaining := timeout - (time.monotonic() - started)) > 0:
        try:  # lawcheck: L001 Popen.wait reports a heartbeat interval with no exit by exception
            return process.wait(timeout=min(_HEARTBEAT, remaining))
        except subprocess.TimeoutExpired:
            elapsed = int(time.monotonic() - started)
            logging.info("  still %s: %s (%d s of %d s allowed)", waiting_for, label, elapsed, timeout)
    return None


def run_setup_command(label: str, command: list[str], *, timeout: int = _COMMAND_TIMEOUT,
                      waiting_for: str = "working") -> None:
    logging.info("%s", label)
    try:  # lawcheck: L001 subprocess signals launch failure by exception
        process = subprocess.Popen(command, cwd=ROOT, stdin=subprocess.DEVNULL)
    except OSError as error:
        raise SetupError(f"{label} could not start. {error}. Check access and rerun setup.cmd.") from error
    try:  # lawcheck: L001 an interrupted setup must not leave the command running
        code = _wait(label, process, timeout, waiting_for)
    finally:
        if process.poll() is None:
            _stop_tree(process)
    if code is None:
        raise SetupError(f"{label} did not finish within {timeout // 60} minutes and was stopped. "
                         "Check for a window asking for attention, then rerun setup.cmd.")
    if code:
        raise SetupError(f"{label} failed with exit code {code}. "
                         "Check the command output above and rerun setup.cmd.")
