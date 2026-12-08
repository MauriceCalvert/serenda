"""Set up a Windows checkout and open the local Composer UI."""

import argparse
import logging
import msvcrt
import os
import struct
import sys
from datetime import datetime
from pathlib import Path

from setup_console import quick_edit_disabled
from setup_process import REPORTS, SetupError
from setup_python import prepare_python, verify_python
from setup_reaper_device import prepare_reaper_device
from setup_server import open_composer
from setup_windows_apps import prepare_apps, prepare_native_runtime


def _configure_logging() -> None:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    report = REPORTS / f"setup-{stamp}-{os.getpid()}.log"
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        handlers=[logging.StreamHandler(), logging.FileHandler(report, encoding="utf-8")])
    logging.info("Setup log: %s", report)


def _setup(*, no_launch: bool, python_only: bool) -> None:
    REPORTS.mkdir(parents=True, exist_ok=True)
    with (REPORTS / "setup.lock").open("ab") as lock:
        lock.seek(0)
        try:  # lawcheck: L001 Windows locking reports an active setup by exception
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError as error:
            raise SetupError("Another setup is running or the setup folder is locked. Try again after it exits.") from error
        _configure_logging()
        prepare_native_runtime(check=False)
        prepare_python()
        if python_only:
            return
        failed = prepare_apps(check=False)
        if failed:
            raise SetupError(f"Still needed: {', '.join(failed)}. Resolve the steps above and rerun setup.cmd.")
        if not no_launch:
            prepare_reaper_device()
            open_composer()


def _check() -> int:
    failed = False
    try:  # lawcheck: L001 report app readiness even after a failed Python check
        prepare_native_runtime(check=True)
        verify_python()
    except SetupError as error:
        logging.error("%s", error)
        failed = True
    return int(bool(prepare_apps(check=True)) or failed)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    exclusive = parser.add_mutually_exclusive_group()
    exclusive.add_argument("--check", action="store_true", help="Report readiness without installing or opening Composer.")
    exclusive.add_argument("--python-only", action="store_true", help="Set up Python alone for this checkout.")
    parser.add_argument("--no-launch", action="store_true", help="Install prerequisites without opening Composer.")
    args = parser.parse_args()
    if not (3, 12) <= sys.version_info[:2] <= (3, 14) or struct.calcsize("P") != 8:
        raise SetupError("Run setup.cmd with 64-bit Python 3.12, 3.13, or 3.14.")
    with quick_edit_disabled():
        if args.check:
            logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
            return _check()
        _setup(no_launch=args.no_launch, python_only=args.python_only)
    return 0


if __name__ == "__main__":
    try:  # lawcheck: L001 convert OS/installer failures and cancellation into actionable CLI errors
        sys.exit(main())
    except (SetupError, OSError) as error:
        logging.error("%s", error)
        sys.exit(1)
    except KeyboardInterrupt:
        logging.warning("Setup interrupted. Rerun setup.cmd to continue.")
        sys.exit(130)
