"""Read the Composer Subject tab's manifests and local MIDI source files."""

from fractions import Fraction
from pathlib import Path

import yaml

from common.yaml_cache import read_yaml
from subject_generator.subject_checker_pitch import line_midi
from subject_generator.subject_dcp_frame import IMPORTED_ROOT, LIBRARY_ROOT, PRIZES_MANIFEST

from subject_generator.subject_dcp_flat_library import flat_entries, flat_subject

SOURCE_DIRECTORY = IMPORTED_ROOT / "_sources"
MAX_MIDI_BYTES = 128 * 1024
_PREVIEW_REGISTER = (60, 79)


def library_frames() -> dict[str, Path]:
    """Enumerate only committed manifest-bearing frames."""
    return {path.parent.name: path for path in sorted(LIBRARY_ROOT.glob(f"*/{PRIZES_MANIFEST}"))
            if path.resolve().is_relative_to(LIBRARY_ROOT.resolve())}


def manifest(frame: object) -> dict:
    path = library_frames().get(frame) if isinstance(frame, str) else None
    assert path is not None, "Choose a frame from the subject library."
    data = read_yaml(path, yaml.CSafeLoader)
    assert isinstance(data, dict), f"{path} must contain a YAML mapping."
    return data


def entries(data: dict) -> dict[str, tuple[str, dict]]:
    """Deduplicate the manifest's two spans, retaining prize status."""
    rows = {row["stem"]: ("Listed subject", row) for row in (data.get("subjects") or [])}
    rows.update({row["stem"]: ("Prize", row) for row in (data.get("prizes") or [])})
    return rows


def find_subject(frame: object, stem: object) -> tuple[dict, str, dict]:
    if (flat := flat_subject(stem, frame if isinstance(frame, str) else None)) is not None:
        name, header, row = flat
        assert frame == name, "The subject is in a different frame."
        return header, "", row
    data = manifest(frame)
    item = entries(data).get(stem) if isinstance(stem, str) else None
    assert item is not None, "Choose a subject from this frame."
    return data["frame"], *item


def adopt_library_frame(data: dict, choice: object) -> tuple[dict, dict]:
    if not data.get("adopt_frame"):
        return data, {}
    assert isinstance(choice, dict), "Choose a subject from the library."
    frame, _, row = find_subject(choice.get("frame"), choice.get("stem"))
    key = str(data.get("home_key", "C")).removesuffix("m")
    adopted = {"metre": frame["metre"]}
    return {**data, **adopted, "home_key": key + ("m" if row["home_mode"] == "minor" else "")}, adopted


def subject_detail(frame: dict, category: str, row: dict) -> dict:
    """One representation for both library and validated imported subjects."""
    minor = row["home_mode"] == "minor"
    midi = line_midi(row["subject_degrees"], row["subject_pitch_levels"], "Am" if minor else "C",
                     _PREVIEW_REGISTER, row.get("subject_alteration"))
    durations = row["subject_durations"]
    return {
        "frame": frame, "category": category, "stem": row["stem"], "seed": row["seed"],
        "key": "A minor" if minor else "C major", "notes": midi, "durations": durations,
        "beats": [float(4 * Fraction(value)) for value in durations],
        "harmony": row.get("harmonic_skeleton", []), "faults": row.get("faults", []),
        "invertible_at": row.get("invertible_at", []),
        "stretto_offsets": row.get("stretto_offsets") or [],
        "inversion_stretto_offsets": row.get("inversion_stretto_offsets") or [],
        "pairs": row.get("triple_invertible_at") or (
            [{"pair": "S + CS1", "intervals": row.get("invertible_at", [])}] if row.get("cs_degrees") else []),
        "has_cs2": bool(row.get("cs2_degrees")),
    }


def source_files() -> dict[str, Path]:
    root = SOURCE_DIRECTORY.resolve()
    return {path.name: path for path in sorted(SOURCE_DIRECTORY.glob("*"), key=lambda p: p.name.casefold())
            if path.suffix.lower() == ".mid" and path.is_file() and path.resolve().parent == root}


def source_midi(filename: object) -> list[int]:
    path = source_files().get(filename) if isinstance(filename, str) else None
    assert path is not None, "Choose a .mid file from the imported sources folder."
    with path.open("rb") as source:
        midi = source.read(MAX_MIDI_BYTES + 1)
    assert 0 < len(midi) <= MAX_MIDI_BYTES, "MIDI must be at most 128 KiB."
    return list(midi)
