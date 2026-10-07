"""tools/machine_lock: one lock for heavy jobs, shared across sessions, processes and worktrees.

Falsifiers first (E007): a second acquirer in this process WAITS while another PROCESS holds the lock, and takes it
once that process lets go -- or once it is killed, which proves the OS, not a cleanup step, releases it; `status`
names the holder; a stale `HELD_ENV` naming no ancestor lets nobody in, while a holder's own child passes; an empty
label and a `run` with no command are refused. Every lock here lives in a temporary directory, never the repo's
common git dir, so no check queues behind (or blocks) a real job on this machine. Nothing is composed: the two
wired entry points are checked with their lock and their work replaced by recorders.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import threading
import time
from contextlib import nullcontext
from pathlib import Path

import psutil
import pytest

_TOOLS: Path = Path(__file__).resolve().parent.parent / "tools"
sys.path.insert(0, str(_TOOLS))
import compose_run  # noqa: E402
import compose_workers  # noqa: E402
import machine_lock  # noqa: E402
import q1  # noqa: E402

_PATIENCE_S: float = 30.0


def _holder_script(tmp: Path, lock_dir: Path, release: Path) -> Path:
    """A separate process that holds the lock until *release* exists."""
    script: Path = tmp / "holder.py"
    script.write_text(
        "import sys, time\n"
        "from pathlib import Path\n"
        f"sys.path.insert(0, {str(_TOOLS)!r})\n"
        "import machine_lock\n"
        f"with machine_lock.heavy_job('holder', lock_dir=Path({str(lock_dir)!r})):\n"
        f"    while not Path({str(release)!r}).exists():\n"
        "        time.sleep(0.05)\n", encoding="utf-8")
    return script


def _start_holder(tmp: Path, lock_dir: Path) -> tuple[subprocess.Popen[bytes], Path, int]:
    """Start a holder process and wait until it holds the lock: (its Popen, its release file, the pid it records)."""
    release: Path = tmp / "release"
    proc = subprocess.Popen([sys.executable, str(_holder_script(tmp, lock_dir, release))])
    deadline: float = time.monotonic() + _PATIENCE_S
    while not machine_lock.status(lock_dir).startswith("held by holder"):
        assert proc.poll() is None, f"the holder exited ({proc.returncode}) before taking the lock"
        assert time.monotonic() < deadline, "the holder never took the lock"
        time.sleep(0.05)
    found = re.search(r"pid (\d+)", machine_lock.status(lock_dir))
    assert found is not None
    return proc, release, int(found.group(1))


def _waiter(lock_dir: Path, got: threading.Event) -> threading.Thread:
    def body() -> None:
        with machine_lock.heavy_job("waiter", lock_dir=lock_dir):
            got.set()
    thread = threading.Thread(target=body, daemon=True)
    thread.start()
    return thread


@pytest.fixture(autouse=True)
def _fast(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(machine_lock, "POLL_S", 0.05)
    monkeypatch.delenv(machine_lock.HELD_ENV, raising=False)


def check_acquire_and_release_in_one_process(tmp_path: Path) -> None:
    assert machine_lock.status(tmp_path) == "free"
    with machine_lock.heavy_job("first", lock_dir=tmp_path, command="the command"):
        held: str = machine_lock.status(tmp_path)
        assert held.startswith("held by first (pid ") and held.endswith(": the command")
    assert machine_lock.status(tmp_path) == "free"
    with machine_lock.heavy_job("second", lock_dir=tmp_path):
        assert machine_lock.status(tmp_path).startswith("held by second")
    assert machine_lock.status(tmp_path) == "free"


def check_the_lock_is_released_when_the_block_raises(tmp_path: Path) -> None:
    with pytest.raises(ZeroDivisionError):
        with machine_lock.heavy_job("raises", lock_dir=tmp_path):
            _ = 1 / 0
    assert machine_lock.status(tmp_path) == "free"


def check_another_process_holding_makes_this_one_wait(tmp_path: Path) -> None:
    proc, release, pid = _start_holder(tmp_path, tmp_path)
    assert pid in {proc.pid, *(c.pid for c in psutil.Process(proc.pid).children(recursive=True))}
    got = threading.Event()
    thread = _waiter(tmp_path, got)
    assert not got.wait(1.0), "the waiter took a lock another process holds"
    release.touch()
    assert got.wait(_PATIENCE_S), "the waiter never took the lock its holder released"
    thread.join(_PATIENCE_S)
    assert proc.wait(_PATIENCE_S) == 0


def check_killing_the_holder_releases_the_lock(tmp_path: Path) -> None:
    proc, _, pid = _start_holder(tmp_path, tmp_path)
    got = threading.Event()
    thread = _waiter(tmp_path, got)
    assert not got.wait(1.0), "the waiter took a lock another process holds"
    psutil.Process(pid).kill()
    assert got.wait(_PATIENCE_S), "a killed holder's lock was never released"
    thread.join(_PATIENCE_S)
    proc.wait(_PATIENCE_S)


def check_status_names_a_holder_that_died_holding_the_lock(tmp_path: Path) -> None:
    proc, _, pid = _start_holder(tmp_path, tmp_path)
    psutil.Process(pid).kill()
    proc.wait(_PATIENCE_S)
    assert machine_lock.status(tmp_path).startswith(f"free (its last holder died holding it: holder (pid {pid}, ")
    with machine_lock.heavy_job("next", lock_dir=tmp_path):
        assert machine_lock.status(tmp_path).startswith("held by next")
    assert machine_lock.status(tmp_path) == "free"


def check_a_holders_child_runs_inside_the_lock(tmp_path: Path) -> None:
    probe: Path = tmp_path / "child.py"
    probe.write_text(
        "import sys\nfrom pathlib import Path\n"
        f"sys.path.insert(0, {str(_TOOLS)!r})\n"
        "import machine_lock\n"
        f"with machine_lock.heavy_job('child', lock_dir=Path({str(tmp_path)!r})):\n"
        "    print('inside')\n", encoding="utf-8")
    with machine_lock.heavy_job("parent", lock_dir=tmp_path):
        out = subprocess.run([sys.executable, str(probe)], capture_output=True, text=True, timeout=_PATIENCE_S)
        assert out.stdout.strip() == "inside", out.stderr
        assert machine_lock.status(tmp_path).startswith("held by parent")
    assert machine_lock.HELD_ENV not in os.environ


def check_a_stale_held_variable_lets_nobody_in(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    proc, release, pid = _start_holder(tmp_path, tmp_path)
    monkeypatch.setenv(machine_lock.HELD_ENV, str(pid))   # the holder's pid, but it is no ancestor of this process
    got = threading.Event()
    thread = _waiter(tmp_path, got)
    assert not got.wait(1.0), "a HELD_ENV naming a non-ancestor let a stranger past the lock"
    release.touch()
    assert got.wait(_PATIENCE_S)
    thread.join(_PATIENCE_S)
    proc.wait(_PATIENCE_S)


def check_run_holds_the_lock_for_its_command_and_returns_its_exit_code(tmp_path: Path,
                                                                        capfd: pytest.CaptureFixture[str]) -> None:
    probe: Path = tmp_path / "probe.py"
    probe.write_text(
        "import sys\nfrom pathlib import Path\n"
        f"sys.path.insert(0, {str(_TOOLS)!r})\n"
        "import machine_lock\n"
        f"print(machine_lock.status(Path({str(tmp_path)!r})))\n"
        "sys.exit(3)\n", encoding="utf-8")
    code: int = machine_lock.main(["--lock-dir", str(tmp_path), "run", "--label", "wrapped", "--",
                                   sys.executable, str(probe)])
    assert code == 3
    assert "held by wrapped (pid " in capfd.readouterr().out
    assert machine_lock.status(tmp_path) == "free"


def check_status_from_the_cli(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert machine_lock.main(["--lock-dir", str(tmp_path), "status"]) == 0
    assert capsys.readouterr().out.strip() == "free"


def check_the_default_lock_lives_in_the_common_git_dir() -> None:
    common: Path = machine_lock.common_git_dir()
    assert common.is_dir() and (common / "HEAD").is_file(), common
    assert common.name == ".git", f"the lock must live in the repo's common git dir, not a worktree's: {common}"


def check_an_empty_label_is_refused(tmp_path: Path) -> None:
    for label in ("", "   "):
        with pytest.raises(AssertionError, match="non-empty label"):
            machine_lock.heavy_job(label, lock_dir=tmp_path)


def check_run_without_a_command_is_refused(tmp_path: Path) -> None:
    for tail in ([], ["--"]):
        with pytest.raises(AssertionError, match="run needs the command"):
            machine_lock.main(["--lock-dir", str(tmp_path), "run", "--label", "x", *tail])
    assert machine_lock.status(tmp_path) == "free"


def check_a_missing_lock_dir_is_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="does not exist"):
        machine_lock.status(tmp_path / "absent")


def check_q1_compose_holds_the_lock_for_the_whole_run(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    events: list[str] = []

    class Recorder:
        def __init__(self, label: str) -> None:
            events.append(f"take {label}")

        def __enter__(self) -> None:
            events.append("enter")

        def __exit__(self, *_: object) -> None:
            events.append("exit")

    monkeypatch.setattr(q1, "heavy_job", Recorder)
    monkeypatch.setattr(q1, "load_sets", lambda: {})
    monkeypatch.setattr(q1, "compose", lambda *a, **k: events.append("compose") or 0)
    assert q1.main(["compose", str(tmp_path), "N2"]) == 0
    assert events == [f"take q1 compose N2 -> {tmp_path}", "enter", "compose", "exit"]


@pytest.mark.parametrize(("workers", "seeds", "locked"), [(2, 3, True), (0, 3, True), (1, 3, False), (32, 1, False)])
def check_a_compose_batch_takes_the_lock_only_beyond_one_worker(monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
                                                                  workers: int, seeds: int, locked: bool) -> None:
    taken: list[tuple[bool, str]] = []
    monkeypatch.setattr(compose_run, "heavy_job_if",
                        lambda heavy, label: taken.append((heavy, label)) or nullcontext())
    monkeypatch.setattr(compose_run, "_run_batch", lambda **_: ["ran"])
    monkeypatch.setattr(compose_workers.os, "cpu_count", lambda: 48)
    args = argparse.Namespace(workers=workers, out=tmp_path)
    assert compose_run.run_batch_held(brief_dict={}, seeds=list(range(seeds)), args=args, humanise=None) == ["ran"]
    assert [heavy for heavy, _ in taken] == [locked]


def check_heavy_job_if_is_the_lock_only_when_heavy(tmp_path: Path) -> None:
    assert isinstance(machine_lock.heavy_job_if(False, "light"), nullcontext)
    assert isinstance(machine_lock.heavy_job_if(True, "heavy"), machine_lock.HeavyJob)
