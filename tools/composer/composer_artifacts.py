"""Read a Composer run's completed artifacts and movement scores."""

import json
from pathlib import Path

from output.musicxml_file import read_mxl_document

ARTIFACTS = {"brief", "note", "trace", "pdf", "mid", "flac", "mxl", "assembly"}


def assembly_data(folder: Path) -> dict | None:
    path = next(folder.glob("*.assembly"), None)
    return json.loads(path.read_text(encoding="utf-8")) if path else None


def artifact(folder: Path, item: str) -> tuple[bytes, str] | None:
    if item.startswith("movement/"):
        return _movement_artifact(folder, item)
    if item not in ARTIFACTS:
        return None
    paths = sorted(folder.glob(f"*.{item}"))
    if not paths:
        return None
    mime = {"pdf": "application/pdf", "mid": "audio/midi", "flac": "audio/flac"}.get(
        item, "text/plain; charset=utf-8")
    return (read_mxl_document(paths[0]) if item == "mxl" else paths[0].read_bytes()), mime


def _movement_artifact(folder: Path, item: str) -> tuple[bytes, str] | None:
    _, number, kind = (item.split("/", 2) + [""])[:3]
    work = assembly_data(folder)
    if not work or kind != "pdf" or number not in {str(i) for i in range(1, len(work["movements"]) + 1)}:
        return None
    return artifact(folder / work["movements"][int(number) - 1]["folder"], kind)
