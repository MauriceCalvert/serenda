"""The PIN-ONLY store beside a committed frame's manifest: the rows a published or approved piece pins.

A re-sweep replaces a frame's manifest whole, and a piece that pins its subject by stem (a brief's `subject_stem`,
the `--subject` flag) then names a row that no longer exists. The 2026-09-30 re-sweep did exactly that to the
published sinfonia 010 (`prize_Am_1283_160`) and the approved duetto D/37 (`prize_C_42_09`). Subjects are composed,
then FROZEN, so a pinned subject outlives the sweep that dropped it: its row is kept VERBATIM in
`pinned_subjects.yaml` (`subject_dcp_frame.PINNED_MANIFEST`) beside the manifest, with the piece that pins it and
the revision it came from:

    frame: {metre: [4, 4], bars: 1, harmonic_rhythm: bar, voice_count: 2}
    pinned:
      - pinned_by: duetto D/37 (approved 2026-09-29)
        from_rev: 5234e80e6
        row: {stem: prize_C_42_09, ...}

The store is PIN-ONLY, like the `imported` library: a pin may name one of its rows, and no seed draw ever sees
them, so every blind draw stays byte-identical. The rows render under the manifest's frame header, so the store
must state the same frame -- refused otherwise, naming both headers. External data: every entry is checked.
"""
from pathlib import Path

import yaml

from subject_generator.subject_dcp_frame import PINNED_MANIFEST, frame_invertible


def _identity(frame: dict) -> tuple:
    """The frame-header facts a row is rendered under (subject_dcp_render.pair_from_survivor) and keyed by."""
    return (tuple(frame.get("metre") or ()), frame.get("bars"), frame.get("harmonic_rhythm"),
            frame.get("voice_count", 2), frame_invertible(frame))


def pinned_rows(*, frame_dir: Path, frame: dict) -> list[dict]:
    """The pin-only rows of the committed frame at *frame_dir* whose manifest header is *frame*; none when the
    frame keeps no store."""
    path: Path = frame_dir / PINNED_MANIFEST
    if not path.is_file():
        return []
    store: object = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
    assert isinstance(store, dict) and isinstance(store.get("frame"), dict) and isinstance(
        store.get("pinned"), list) and store["pinned"], (
        f"{path}: a pin-only store is a mapping with a `frame:` header and a non-empty `pinned:` list "
        f"(subject_source_dcp_pinned); fix the file or delete it if nothing pins its rows")
    assert _identity(store["frame"]) == _identity(frame), (
        f"{path}: its frame header {store['frame']} is not the manifest's {frame}, and its rows render under the "
        f"manifest's; a pinned row belongs in the store of the frame it was swept in")
    rows: list[dict] = []
    for entry in store["pinned"]:
        row: object = entry.get("row") if isinstance(entry, dict) else None
        assert isinstance(row, dict) and isinstance(row.get("stem"), str) and row["stem"], (
            f"{path}: every `pinned:` entry carries a named `row:` (the verbatim manifest row), got {entry!r}")
        assert isinstance(entry.get("pinned_by"), str) and entry["pinned_by"].strip(), (
            f"{path}: entry {row['stem']!r} names no `pinned_by`; a row is kept only for a piece that pins it")
        rows.append(row)
    return rows
