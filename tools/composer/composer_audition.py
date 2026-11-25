"""Generate playback audio with the production REAPER renderer."""

import os
from pathlib import Path
import subprocess
import sys

from composer_inputs import ROOT, read_yaml


def launch_audition(folder: Path, previous: subprocess.Popen | None) -> subprocess.Popen | None:
    """Reuse a finished export or active/successful audition before rendering."""
    if any(folder.glob("*.flac")) or (previous is not None and previous.poll() in {None, 0}):
        return None
    midi = next(folder.glob("*.human.mid"), None)
    assert midi is not None, "Compose with Humanise to audition the performance in REAPER."
    brief = read_yaml(Path(str(midi).removesuffix(".human.mid") + ".brief"))
    audio = folder / "audition" / "performance.flac"
    command = [sys.executable, "-u", str(ROOT / "tools" / "reaper_render.py"),
               "--mid", str(midi), "--consort", brief["consort"], "--out", str(audio),
               "--report-progress"]
    if brief.get("consort_layout"):
        command.extend(("--consort-layout", brief["consort_layout"]))
    with (folder / "audition.log").open("wb") as log:
        return subprocess.Popen(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
                                env={**os.environ, "PYTHONIOENCODING": "utf-8"})


def audition_file(folder: Path, item: str, process: subprocess.Popen | None) -> Path:
    """Select a complete FLAC source for the playback route."""
    if item == "audition-audio" and process is not None and process.poll() == 0:
        return folder / "audition"
    return folder
