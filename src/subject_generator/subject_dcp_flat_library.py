"""Adapt the flat subject catalogue to the Composer's existing row and frame contracts."""
import re

import yaml

from common.yaml_cache import read_yaml
from subject_generator.subject_dcp_audition_name import row_prefix
from subject_generator.subject_contour import contour, opening, span
from subject_generator.subject_dcp_frame import LIBRARY_ROOT, frame_dirname

_PATH = LIBRARY_ROOT.with_suffix(".yaml")
_NAME = re.compile(r"[AC][0-9A-Z]{7,}")
_LINE_FIELDS = {"degrees": "subject_degrees", "durations": "subject_durations",
                "pitch_levels": "subject_pitch_levels", "alteration": "subject_alteration",
                "head_notes": "kopfmotiv_notes", "spin_notes": "fortspinnung_notes"}


def _entries() -> list[dict]:
    if not _PATH.is_file():
        return []
    data = read_yaml(_PATH, yaml.CSafeLoader)
    assert data["version"] == 1 and isinstance(data["subjects"], list), f"Invalid subject catalogue {_PATH}"
    return data["subjects"]


def _frame(entry: dict) -> tuple[str, dict]:
    stem = entry["id"]
    assert _NAME.fullmatch(stem), f"Invalid subject filename {stem!r} in {_PATH}"
    header = {"metre": entry["metre"], "bars": entry["bars"], "harmonic_rhythm": "bar",
              "voice_count": 3 if stem[3] != "0" else 2, "invertible": True}
    return frame_dirname(metre=tuple(header["metre"]), bars=header["bars"], harmonic_rhythm="bar",
                         voice_count=header["voice_count"]), header


def flat_entries() -> list[dict[str, str]]:
    """Every library subject: its filename, frame, and the shape words the Composer's library filters on
    (`subject_generator.subject_contour`)."""
    return [{"stem": entry["id"], "frame": _frame(entry)[0], "contour": contour(entry["line"]["pitch_levels"]),
             "opening": opening(entry["line"]["pitch_levels"]), "span": span(entry["line"]["pitch_levels"])}
            for entry in _entries()]


def flat_subject(stem: object) -> tuple[str, dict, dict] | None:
    if not isinstance(stem, str) or not _NAME.fullmatch(stem.upper()):
        return None
    item = next((entry for entry in _entries() if entry["id"] == stem.upper()), None)
    if item is None:
        return None
    return _realised(item)


def flat_manifest(frame_name: str) -> dict | None:
    matches = [_realised(item) for item in _entries() if _frame(item)[0] == frame_name]
    return {"frame": matches[0][1], "subjects": [row for _, _, row in matches]} if matches else None


def _realised(item: dict) -> tuple[str, dict, dict]:
    name, frame = _frame(item)
    line = {_LINE_FIELDS[key]: value for key, value in item["line"].items() if key in _LINE_FIELDS}
    rows = ({**values, **line} for values in item["combinations"])
    row = next((candidate for candidate in rows if row_prefix(candidate, devices=item["devices"]) == item["id"][:7]), None)
    assert row is not None, f"{item['id']} has no combination matching its filename in {_PATH}"
    return name, frame, {**row, "stem": item["id"]}
