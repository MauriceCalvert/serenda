"""A staged slice's SUBJECT LENGTH per work, as the mines that measure against it read it.

`data/mined/<slice>/subject_length.yaml` (`tools/research/mine_subject_length.py`) states each work's subject
length by two instruments. A mine that needs "how long is this movement's subject" reads it one
way: the ONSET measurement where it exists, else the corpus's own head-to-answer distance, and
NOTHING for a work whose stated answer begins inside its head (a stretto or a mislabelled
accompanied opening, not a distance) or whose length is not positive. Stated once here because
three mines needed it and two had already copied it (A007).
"""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import yaml

from analysis.io.paths import mined_dir

_TABLE: str = "subject_length.yaml"


def subject_lengths(*, slice_name: str) -> dict[str, tuple[Fraction, str]]:
    """`{work -> (subject length in whole notes, "onset" | "theme")}` for the staged slice.

    A work absent from the result has no stated subject length; the caller counts it out of its
    population BY NAME, never against an invented one."""
    path = Path(mined_dir(slice_name)) / _TABLE
    assert path.is_file(), (
        f"missing {path}: run tools/research/mine_subject_length.py --slice {slice_name} first -- a "
        f"measurement against the subject's own length needs the subject-length mine")
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(doc, dict), f"{path}: not a mapping -- regenerate it"
    overlaps: dict = doc.get("theme_entry_overlaps_head") or {}
    out: dict[str, tuple[Fraction, str]] = {}
    for work, value in (doc.get("theme_entry_whole_notes") or {}).items():
        if not overlaps.get(work, False):
            out[work] = (Fraction(str(value)), "theme")
    for work, value in (doc.get("subjects_whole_notes") or {}).items():
        out[work] = (Fraction(str(value)), "onset")
    return {work: pair for work, pair in out.items() if pair[0] > 0}
