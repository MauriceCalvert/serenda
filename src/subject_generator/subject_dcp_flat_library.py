"""Adapt the flat subject catalogue to the Composer's existing row and frame contracts.

A catalogue entry is a LINE valid in several metres (`subject_dcp_collect`): one id, one record per metre. The
Composer works in FRAMES (the Brief's metre, length, chord rhythm and voice count), so every reader here yields one
row per (subject, frame): a subject valid in 3/4 and 6/8 is two rows under two frames, sharing one id, and `metres`
names every metre the id is valid in."""
import copy
import re
from dataclasses import dataclass
from functools import lru_cache

from subject_generator.subject_dcp_catalogue_cache import load_catalogue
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


@dataclass(frozen=True)
class _Index:
    """The catalogue read once: every (entry, record) with its frame, grouped by frame and by id. Parsing and indexing
    cost seconds, so one index serves every call until the file changes on disk."""

    records: tuple[tuple[dict, dict, str, dict], ...]      # entry, record, frame name, frame header
    by_frame: dict[str, tuple[int, ...]]
    by_stem: dict[str, tuple[int, ...]]


def _records() -> list[tuple[dict, dict]]:
    """Every (subject entry, frame record) of the catalogue; none when the catalogue is absent."""
    return [(entry, record) for entry, record, _name, _frame_header in _index().records]


def _index() -> _Index:
    if not _PATH.is_file():
        return _Index((), {}, {})
    stat = _PATH.stat()
    return _indexed(str(_PATH), stat.st_size, stat.st_mtime_ns)


@lru_cache(maxsize=2)
def _indexed(path: str, _size: int, _mtime: int) -> _Index:
    data = load_catalogue(_PATH, _size, _mtime)
    assert data["version"] == SUBJECTS_VERSION and isinstance(data["subjects"], list), (
        f"Invalid subject catalogue {path}: version {data.get('version')!r}, expected {SUBJECTS_VERSION}; "
        f"rebuild it with tools/dcp/dcp_collect_subjects.py")
    records = tuple((entry, record, *_frame(entry, record)) for entry in data["subjects"] for record in entry["frames"])
    by_frame: dict[str, list[int]] = {}
    by_stem: dict[str, list[int]] = {}
    for position, (entry, _record, name, _header) in enumerate(records):
        by_frame.setdefault(name, []).append(position)
        by_stem.setdefault(entry["id"], []).append(position)
    return _Index(records, {k: tuple(v) for k, v in by_frame.items()}, {k: tuple(v) for k, v in by_stem.items()})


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


@lru_cache(maxsize=2)
def _rows(path: str, _size: int, _mtime: int) -> tuple[dict, ...]:
    return tuple({"stem": entry["id"], "frame": name, "metres": _metres(entry), "values": _counts(record),
                  "contour": contour(entry["line"]["pitch_levels"]), "opening": opening(entry["line"]["pitch_levels"]),
                  "span": span(entry["line"]["pitch_levels"])}
                 for entry, record, name, _header in _indexed(path, _size, _mtime).records)


def flat_entries() -> list[dict]:
    """Every (subject, frame) of the library: its id, frame, the metres the subject is valid in, the table's columns
    for this frame, and the shape words the Composer's library filters on (`subject_generator.subject_contour`)."""
    if not _PATH.is_file():
        return []
    stat = _PATH.stat()
    return [dict(row) for row in _rows(str(_PATH), stat.st_size, stat.st_mtime_ns)]


def flat_subject(stem: object, frame_name: str | None = None) -> tuple[str, dict, dict] | None:
    """The subject *stem* in the frame *frame_name* (None: its only frame); None when no such subject. A subject
    valid in several frames asks which one: the metre is the Brief's, never a default."""
    if not isinstance(stem, str) or not _NAME.fullmatch(stem.upper()):
        return None
    index = _index()
    named = index.by_stem.get(stem.upper(), ())
    found = [i for i in named if frame_name is None or index.records[i][2] == frame_name]
    assert found or not named, (
        f"subject {stem.upper()} is not valid for the frame {frame_name}: it is valid in "
        f"{', '.join(index.records[i][2] for i in named)}")
    if not found:
        return None
    assert len(found) == 1, (
        f"subject {stem.upper()} is valid in {len(found)} frames ({', '.join(index.records[i][2] for i in found)}); "
        f"name the frame -- the Brief's metre, bars and voice count")
    return _realised(index.records[found[0]])


def flat_manifest(frame_name: str) -> dict | None:
    index = _index()
    matches = [_realised(index.records[i]) for i in index.by_frame.get(frame_name, ())]
    return {"frame": matches[0][1], "subjects": [row for _, _, row in matches]} if matches else None


def _realised(item: tuple[dict, dict, str, dict]) -> tuple[str, dict, dict]:
    """The subject's row in one frame, a copy the caller may keep or change."""
    entry, record, name, frame = item
    line = {_LINE_FIELDS[key]: value for key, value in entry["line"].items() if key in _LINE_FIELDS}
    rows = ({**values, **line} for values in record["combinations"])
    row = next((candidate for candidate in rows if row_prefix(candidate, devices=record["devices"]) == _fixed(record)), None)
    assert row is not None, f"{entry['id']} has no combination matching its audition in {_PATH}"
    return name, copy.deepcopy(frame), copy.deepcopy({**row, "stem": entry["id"]})
