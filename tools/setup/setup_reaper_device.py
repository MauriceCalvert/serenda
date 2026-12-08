"""Let a first-time REAPER user configure the device on the visible desktop."""

import logging
import os
import re
from pathlib import Path

from setup_process import SetupError, run_setup_command
from setup_python import installed_tool


def device_configured(config: Path) -> bool:
    if not config.is_file():
        return False
    data = config.read_text(encoding="utf-8-sig", errors="replace")
    section = re.search(r"(?im)^\[audioconfig\]\s*\n([^\[]*)", data)
    return bool(section and re.search(r"(?m)^mode\s*=\s*\d+\s*$", section[1]))


def prepare_reaper_device() -> None:
    executable = installed_tool("reaper")
    if executable is None:
        raise SetupError("REAPER is missing. Rerun setup.cmd to install it.")
    portable = executable.with_name("reaper.ini")
    config = portable if portable.is_file() else Path(os.environ["APPDATA"]) / "REAPER" / "reaper.ini"
    if device_configured(config):
        return
    logging.info("REAPER will open visibly. Choose an audio device, then close REAPER to continue setup.")
    run_setup_command("Opening REAPER for first-run audio setup", [str(executable), "-newinst"],
                      waiting_for="waiting for you to close REAPER")
    if not device_configured(config):
        raise SetupError("REAPER did not save an audio device. Choose one when you rerun setup.cmd, then close REAPER.")
