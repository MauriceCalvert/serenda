"""Run one audition watcher for the frame currently being swept."""
import os
import subprocess
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

_WATCHER = Path(__file__).with_name("dcp_watch_samples.py")
_FINISH_TIMEOUT_SECONDS = 60


@contextmanager
def watch_frame(frame: Path, *, tempo: int, device: str | None = None) -> Iterator[None]:
    """Signal the child's final scan even if the frame fails or is interrupted."""
    frame.mkdir(parents=True, exist_ok=True)
    log = frame / "watch.log"
    with TemporaryDirectory(dir=frame, prefix=".watch-") as control, log.open("ab") as output:
        finished = Path(control) / "finished"
        argv = [sys.executable, str(_WATCHER), str(frame.resolve()), "--frame-tempo", str(tempo),
                "--finish-file", str(finished.resolve()), "--parent-pid", str(os.getpid())]
        if device is not None:
            argv.extend(("--device", device))
        flags = subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0
        child = subprocess.Popen(argv, stdout=output, stderr=subprocess.STDOUT, creationflags=flags,
                                 start_new_session=os.name != "nt")
        try:  # lawcheck: L001 drain the frame's atomic receipts on both normal and exceptional exits
            yield
        finally:
            status = _finish(child, finished)
        assert status == 0, f"audition watcher exited with status {status}; see {log}"


def _finish(child: subprocess.Popen, finished: Path) -> int:
    finished.touch()
    try:  # lawcheck: L001 reap an unresponsive watcher so it cannot hold the sweep open
        return child.wait(timeout=_FINISH_TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        child.kill()
        return child.wait()
