"""Prepare and verify the checkout's own runtime environment."""

import logging
import os
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

from setup_process import ROOT, SetupError, run_setup_command

_VENV = ROOT / ".venv"
PYTHON = _VENV / "Scripts" / "python.exe"
_STAMP = _VENV / "serenda-setup.sha256"
_VERIFY_TIMEOUT = 10 * 60
_PROBES = {
    "lilypond": "from output.pdf_compile import lilypond_path; p = lilypond_path(); print(p or '')",
    "reaper": "from mix.reaper_host import load_reaper_host; print(load_reaper_host().executable)",
}


def runtime_probe(expression: str) -> str:
    if not PYTHON.is_file():
        return ""
    try:  # lawcheck: L001 a missing or broken interpreter and timeouts have no return code
        result = subprocess.run([str(PYTHON), "-c", expression], cwd=ROOT, check=False, stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, text=True, encoding="utf-8",
                                env=os.environ | {"PYTHONIOENCODING": "utf-8"}, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as error:
        logging.warning("The checkout Python could not be probed: %s", error)
        return ""
    return result.stdout.strip() if not result.returncode else ""


def verify_python() -> None:
    verifier = Path(__file__).with_name("setup_verify_runtime.py")
    run_setup_command("Checking the Serenda runtime, dependencies and FFmpeg", [str(PYTHON), "-u", str(verifier)],
                      timeout=_VERIFY_TIMEOUT)


def prepare_python() -> None:
    fingerprint = sha256((ROOT / "pyproject.toml").read_bytes()).hexdigest()
    if _STAMP.is_file() and _STAMP.read_text(encoding="ascii", errors="replace").strip() == fingerprint:
        try:  # lawcheck: L001 a damaged previously configured venv must be repaired
            verify_python()
        except SetupError as error:
            logging.warning("Repairing the checkout environment: %s", error)
        else:
            return
    if not PYTHON.is_file() or not runtime_probe("import sys; print(sys.executable)"):
        run_setup_command("Creating the checkout Python environment", [sys.executable, "-m", "venv", str(_VENV)])
    if not runtime_probe("import pip; print(pip.__version__)"):
        run_setup_command("Repairing pip in the checkout environment", [str(PYTHON), "-m", "ensurepip", "--upgrade"])
    if not runtime_probe("import setuptools.command.bdist_wheel; print('ready')"):
        run_setup_command("Installing Python build support",
                          [str(PYTHON), "-m", "pip", "install", "setuptools>=70.1"])
    run_setup_command("Installing Serenda and its pinned Python dependencies",
                      [str(PYTHON), "-m", "pip", "install", "--disable-pip-version-check",
                       "--retries", "3", "--no-build-isolation", "-e", str(ROOT)])
    verify_python()
    _STAMP.write_text(fingerprint + "\n", encoding="ascii")


def installed_tool(name: str) -> Path | None:
    value = runtime_probe(_PROBES[name])
    return Path(value) if value and Path(value).is_file() else None
