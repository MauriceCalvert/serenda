"""Write a Subject-tab subject's annotated MusicXML to \\output and open it in its associated app."""

import os, sys, subprocess
from collections.abc import Callable
from pathlib import Path

from common.yaml_cache import read_yaml
from composer_subject_import import registered_subject
from composer_subject_library import entries, find_subject
from subject_generator.subject_dcp_frame import IMPORTED_ROOT, PRIZES_MANIFEST
from yaml import CSafeLoader

from output.subject_demo_musicxml import write_demo_musicxml
from subject_generator.subject_dcp_render import pair_from_survivor

OUTPUT_DIRECTORY = Path(__file__).resolve().parents[2] / "output"
_FORBIDDEN_IN_NAME = ("/", "\\", "..")

def open_file(filename):
    if sys.platform == "win32":
        os.startfile(filename)
    else:
        opener = "open" if sys.platform == "darwin" else "xdg-open"
        subprocess.call([opener, filename])

def write_subject_musicxml(
    *, frame: dict, row: dict, directory: Path = OUTPUT_DIRECTORY,
    opener: Callable[[Path], None] = open_file,
) -> dict:
    """Render *row* (a manifest row of *frame*) to `<directory>/<stem>.musicxml`, hand the file to
    *opener* (the OS's associated application) and return its path."""
    stem = row.get("stem")
    assert isinstance(stem, str) and stem and not any(part in stem for part in _FORBIDDEN_IN_NAME), (
        f"The subject's name {stem!r} cannot name a file.")
    pair, brief = pair_from_survivor(row=row, frame=frame)
    path = write_demo_musicxml(
        pair=pair, brief=brief, path=directory / f"{stem}.musicxml", stem=stem,
        harmony=tuple(row.get("harmonic_skeleton") or ()), faults=row.get("faults"))
    opener(path)
    return {"path": str(path)}


def imported_row(token: object, uploads: Path) -> tuple[dict, dict]:
    """The (frame header, manifest row) of a registered custom-MIDI subject."""
    imported = registered_subject(token, uploads)
    item = read_yaml(IMPORTED_ROOT / imported["frame"] / PRIZES_MANIFEST, CSafeLoader)
    found = entries(item).get(imported["stem"])
    assert found is not None, "Choose the custom MIDI again."
    return item["frame"], found[1]


def musicxml(data: dict, uploads: Path) -> dict:
    """Write the chosen subject's annotated score to \\output and open it."""
    if data.get("import_token") is None:
        frame, _, row = find_subject(data.get("frame"), data.get("stem"))
    else:
        frame, row = imported_row(data.get("import_token"), uploads)
    return write_subject_musicxml(frame=frame, row=row)
