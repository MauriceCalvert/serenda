"""Launch production composer jobs and retain their output locations."""

import json
import os
import subprocess
import sys
from pathlib import Path
from threading import Lock
from uuid import uuid4

import yaml

from composer_inputs import ROOT, compose_brief
from composer_audition import launch_audition
from composer_run_folders import reserve_run_folder
from output.musicxml_file import read_mxl_document
from publisher.render_progress import PROGRESS_ENV, split_render_progress

RUNS = ROOT / "output" / "composer"
UPLOADS = RUNS / "uploads"
ARTIFACTS = {"brief", "note", "trace", "pdf", "mid", "flac", "mxl"}
OPTION_KEYS = ("score", "annotate", "humanise", "render")


def dashboard(folder: Path) -> tuple[int, int]:
    summary = (folder / "batch_summary.txt").read_text(encoding="ascii").splitlines()
    columns = summary[1].split()
    return int(columns[1]), int(columns[3])


def launch(options: dict, folder: Path) -> subprocess.Popen:
    input_file = folder / "input.yaml"
    command = [sys.executable, "-u", str(ROOT / "tools" / "compose.py"), str(input_file)]
    brief = yaml.safe_load(input_file.read_text(encoding="utf-8"))
    if "metre" in brief:
        command.extend(("--metre", "/".join(map(str, brief["metre"]))))
    command.extend(("--pdf" if options["score"] else "--no-pdf",
                    "--annotate" if options["annotate"] else "--no-annotate"))
    command.extend(("--out", str(folder)))
    if not options["humanise"]:
        command.append("--mechanical")
    if options["render"]:
        command.append("--render")
    with (folder / "compose.log").open("wb") as log:
        return subprocess.Popen(
            command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
            env={**os.environ, "SERENDA_NOTATION": "1",
                 "PYTHONIOENCODING": "utf-8", PROGRESS_ENV: "1"})


class Jobs:
    def __init__(self) -> None:
        self.processes: dict[tuple[str, str], subprocess.Popen] = {}
        self.folders: dict[str, Path] = {}
        self.audition_lock = Lock()
        self.publish_lock = Lock()

    def compose(self, data: dict) -> str:
        brief, title = compose_brief(data, UPLOADS)
        options = {key: data.get(key, key in {"humanise", "score"}) for key in OPTION_KEYS}
        assert all(type(value) is bool for value in options.values()), "Expected checkbox values."
        assert not options["render"] or options["humanise"], "Render requires Humanise."
        run = uuid4().hex
        folder = reserve_run_folder(root=RUNS, title=title, genre=brief["genre"])
        (folder / "input.yaml").write_text(yaml.safe_dump(brief), encoding="utf-8")
        (folder / "options.json").write_text(json.dumps(options), encoding="utf-8")
        self.processes[run, "compose"] = launch(options, folder)
        self.folders[run] = folder
        return run

    def publish(self, run: str) -> None:
        with self.publish_lock:
            composed = self.processes.get((run, "compose"))
            assert composed is not None and composed.poll() == 0, "Compose a piece first."
            previous = self.processes.get((run, "publish"))
            assert previous is None or previous.poll() not in {0, None}, "This run already has a publish job."
            folder = self.folders[run]
            assert dashboard(folder)[1] == 0, "Publishing requires a checker-clean composition."
            assert any(folder.glob("*.human.mid")), "Compose with Humanise enabled before publishing."
            command = [sys.executable, "-u", str(ROOT / "tools" / "publish_folder.py"), str(folder)]
            with (folder / "publish.log").open("wb") as log:
                self.processes[run, "publish"] = subprocess.Popen(
                    command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
                    env={**os.environ, "PYTHONIOENCODING": "utf-8", PROGRESS_ENV: "1"})

    def audition(self, run: str) -> None:
        with self.audition_lock:
            composed = self.processes.get((run, "compose"))
            assert composed is not None and composed.poll() == 0, "Compose a piece first."
            folder = self.folders[run]
            assert dashboard(folder)[1] == 0, "Audition requires a checker-clean composition."
            if (process := launch_audition(folder, self.processes.get((run, "audition")))) is not None:
                self.processes[run, "audition"] = process

    def progress(self, *, run: str, kind: str) -> dict | None:
        process = self.processes.get((run, kind))
        if process is None:
            return None
        folder = self.folders[run]
        status = process.poll()
        log = (folder / f"{kind}.log").read_text(encoding="utf-8", errors="replace")
        result: dict = {"log": log, "status": status,
                        "files": sorted({p.suffix[1:] for p in folder.iterdir()} & ARTIFACTS)}
        result["log"], result["render"] = split_render_progress(log)
        return result


def artifact(folder: Path, item: str) -> tuple[bytes, str] | None:
    if item not in ARTIFACTS:
        return None
    paths = sorted(folder.glob(f"*.{item}"))
    if not paths:
        return None
    mime = {"pdf": "application/pdf", "mid": "audio/midi", "flac": "audio/flac"}.get(
        item, "text/plain; charset=utf-8")
    return (read_mxl_document(paths[0]) if item == "mxl" else paths[0].read_bytes()), mime
