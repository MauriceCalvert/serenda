"""Run setup commands with diagnostics and bounded waits."""

import logging
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPORTS = ROOT / "output" / "setup"
_COMMAND_TIMEOUT = 20 * 60


class SetupError(Exception):
    """An expected setup failure with a user-facing recovery step."""


def run_setup_command(label: str, command: list[str], *, timeout: int = _COMMAND_TIMEOUT) -> None:
    logging.info("%s", label)
    try:  # lawcheck: L001 subprocess signals launch failure and timeout by exception
        result = subprocess.run(command, cwd=ROOT, timeout=timeout, check=False)
    except subprocess.TimeoutExpired as error:
        raise SetupError(f"{label} timed out. Check the network or installer dialog and rerun setup.cmd.") from error
    except OSError as error:
        raise SetupError(f"{label} could not start. {error}. Check access and rerun setup.cmd.") from error
    if result.returncode:
        raise SetupError(f"{label} failed with exit code {result.returncode}. "
                         "Check the command output above and rerun setup.cmd.")
