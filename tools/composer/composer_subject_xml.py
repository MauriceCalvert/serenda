"""Write a Subject-tab subject's annotated MusicXML to \\output and open it in its associated app."""

import os
from collections.abc import Callable
from pathlib import Path

from output.subject_demo_musicxml import write_demo_musicxml
from subject_generator.subject_dcp_render import pair_from_survivor

OUTPUT_DIRECTORY = Path(__file__).resolve().parents[2] / "output"
_FORBIDDEN_IN_NAME = ("/", "\\", "..")


def write_subject_musicxml(
    *, frame: dict, row: dict, directory: Path = OUTPUT_DIRECTORY,
    opener: Callable[[Path], None] = os.startfile,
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
