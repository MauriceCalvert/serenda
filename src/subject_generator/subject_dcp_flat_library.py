"""Adapt the flat subject catalogue to the Composer's existing row and frame contracts.

A catalogue entry is a LINE valid in several metres (`subject_dcp_collect`): one id, one record per metre. The
Composer works in FRAMES (the Brief's metre, length, chord rhythm and voice count), so every reader here yields one
row per (subject, frame): a subject valid in 3/4 and 6/8 is two rows under two frames, sharing one id, and `metres`
names every metre the id is valid in."""
import re

import yaml

from common.yaml_cache import read_yaml
from subject_generator.subject_contour import contour, opening, span
from subject_generator.subject_dcp_audition_name import row_prefix
from subject_generator.subject_dcp_collect import SUBJECTS_VERSION
from subject_generator.subject_dcp_frame import LIBRARY_ROOT, frame_dirname

_PATH = LIBRARY_ROOT.with_suffix(".yaml")
_NAME = re.compile(r"[AC][0-9A-Z]{7,}")
_LINE_FIELDS = {"degrees": "subject_degrees", "durations": "subject_durations",
                "pitch_levels": "subject_pitch_levels", "alteration": "subject_alteration",
                "head_notes": "kopfmotiv_notes", "spin_notes": "fortspinnung_notes"}
_MODE_LABELS: dict[str, str] = {"C": "Maj", "A": "Min"}
_FIXED_DIGITS: int = 7                        # the audition name's MQRSTUD: mode, then the six counts


def _records() -> list[tuple[dict, dict]]:
    """Every (subject entry, frame record) of the catalogue; none when the catalogue is absent."""
    if not _PATH.is_file():
        return []
    data = read_yaml(_PATH, yaml.CSafeLoader)
    assert data["version"] == SUBJECTS_VERSION and isinstance(data["subjects"], list), (
        f"Invalid subject catalogue {_PATH}: version {data.get('version')!r}, expected {SUBJECTS_VERSION}; "
        f"rebuild it with tools/dcp_collect_subjects.py")
    return [(entry, record) for entry in data["subjects"] for record in entry["frames"]]


def _frame(entry: dict, record: dict) -> tuple[str, dict]:
    stem = entry["id"]
    assert _NAME.fullmatch(stem), f"Invalid subject filename {stem!r} in {_PATH}"
    frame = record["frame"]
    header = {"metre": frame["metre"], "bars": frame["bars"], "harmonic_rhythm": frame["harmonic_rhythm"],
              "voice_count": frame["voice_count"], "invertible": True}
    return frame_dirname(metre=tuple(header["metre"]), bars=header["bars"],
                         harmonic_rhythm=header["harmonic_rhythm"], voice_count=header["voice_count"]), header


def _fixed(record: dict) -> str:
    """The seven fixed digits of the audition name a frame record carries."""
    return record["audition"].removesuffix(".mid").replace("-", "")[:_FIXED_DIGITS]


def _counts(record: dict) -> list[str | int]:
    """The table's columns for one frame record, read off its audition name: the mode, then the notes of the subject,
    countersubject and second countersubject, the strettos, the invertible distances and the clean devices."""
    fixed = _fixed(record)
    return [_MODE_LABELS[fixed[0]], *(int(c, 36) for c in fixed[1:])]


def _metres(entry: dict) -> list[str]:
    """Every metre the subject is valid in, as `n/d`, in catalogue order."""
    return list(dict.fromkeys(f"{r['frame']['metre'][0]}/{r['frame']['metre'][1]}" for r in entry["frames"]))


def flat_entries() -> list[dict]:
    """Every (subject, frame) of the library: its id, frame, the metres the subject is valid in, the table's columns
    for this frame, and the shape words the Composer's library filters on (`subject_generator.subject_contour`)."""
    return [{"stem": entry["id"], "frame": _frame(entry, record)[0], "metres": _metres(entry),
             "values": _counts(record), "contour": contour(entry["line"]["pitch_levels"]),
             "opening": opening(entry["line"]["pitch_levels"]), "span": span(entry["line"]["pitch_levels"])}
            for entry, record in _records()]


def flat_subject(stem: object, frame_name: str | None = None) -> tuple[str, dict, dict] | None:
    """The subject *stem* in the frame *frame_name* (None: its only frame); None when no such subject. A subject
    valid in several frames asks which one: the metre is the Brief's, never a default."""
    if not isinstance(stem, str) or not _NAME.fullmatch(stem.upper()):
        return None
    named = [(entry, record) for entry, record in _records() if entry["id"] == stem.upper()]
    found = [(entry, record) for entry, record in named if frame_name is None or _frame(entry, record)[0] == frame_name]
    assert found or not named, (
        f"subject {stem.upper()} is not valid for the frame {frame_name}: it is valid in "
        f"{', '.join(_frame(*pair)[0] for pair in named)}")
    if not found:
        return None
    assert len(found) == 1, (
        f"subject {stem.upper()} is valid in {len(found)} frames ({', '.join(_frame(*f)[0] for f in found)}); "
        f"name the frame -- the Brief's metre, bars and voice count")
    return _realised(*found[0])


def flat_manifest(frame_name: str) -> dict | None:
    matches = [_realised(entry, record) for entry, record in _records() if _frame(entry, record)[0] == frame_name]
    return {"frame": matches[0][1], "subjects": [row for _, _, row in matches]} if matches else None


def _realised(entry: dict, record: dict) -> tuple[str, dict, dict]:
    name, frame = _frame(entry, record)
    line = {_LINE_FIELDS[key]: value for key, value in entry["line"].items() if key in _LINE_FIELDS}
    rows = ({**values, **line} for values in record["combinations"])
    row = next((candidate for candidate in rows if row_prefix(candidate, devices=record["devices"]) == _fixed(record)), None)
    assert row is not None, f"{entry['id']} has no combination matching its audition in {_PATH}"
    return name, frame, {**row, "stem": entry["id"]}
