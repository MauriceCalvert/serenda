"""Setup's command runner: no waiting on input, a heartbeat, and a hard stop for the whole tree."""

import logging
import sys
import time
from pathlib import Path

import psutil
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import setup_process
from setup_process import SetupError, run_setup_command


def check_a_prompt_gets_end_of_input_instead_of_waiting() -> None:
    started = time.monotonic()
    run_setup_command("Reading a prompt", [sys.executable, "-c", "import sys; assert sys.stdin.read() == ''"],
                      timeout=60)
    assert time.monotonic() - started < 30


def check_a_failing_command_names_its_exit_code() -> None:
    with pytest.raises(SetupError, match="exit code 3"):
        run_setup_command("Failing", [sys.executable, "-c", "raise SystemExit(3)"], timeout=60)


def check_a_long_command_reports_it_is_still_running(monkeypatch, caplog) -> None:
    monkeypatch.setattr(setup_process, "_HEARTBEAT", 1)
    with caplog.at_level(logging.INFO):
        run_setup_command("Napping", [sys.executable, "-c", "import time; time.sleep(3)"], timeout=60,
                          waiting_for="waiting for you")
    assert "still waiting for you: Napping" in caplog.text


def check_a_command_over_its_limit_is_stopped_with_its_children(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr(setup_process, "_HEARTBEAT", 1)
    marker = tmp_path / "child.pid"
    spawn = ("import subprocess, sys, time; "
             f"child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(600)']); "
             f"open({str(marker)!r}, 'w').write(str(child.pid)); time.sleep(600)")
    started = time.monotonic()
    with pytest.raises(SetupError, match="did not finish within"):
        run_setup_command("Hanging installer", [sys.executable, "-c", spawn], timeout=4)
    assert time.monotonic() - started < 60
    child = int(marker.read_text())
    assert not psutil.pid_exists(child) or psutil.Process(child).status() == psutil.STATUS_ZOMBIE, (
        "the installer's child outlived the stop")
