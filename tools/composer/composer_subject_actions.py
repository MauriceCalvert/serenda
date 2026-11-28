"""Validate Subject-tab requests and turn accepted choices into brief pins."""

from collections.abc import Callable
from dataclasses import replace
from pathlib import Path

from common.domain_brief import ResolvedBrief
from composer_subject_import import register_subject, registered_subject, subject_frame
from composer_subject_library import (SOURCE_DIRECTORY, adopt_library_frame, entries, flat_entries, find_subject, library_frames, manifest,
                                      source_files, source_midi, subject_detail)
from composer_subject_lookup import lookup_subject
from composer_subject_xml import write_subject_musicxml
from subject_source_dcp import DcpSubjectSource
from subject_generator.subject_dcp_frame import IMPORTED_ROOT, PRIZES_MANIFEST
from common.yaml_cache import read_yaml
from yaml import CSafeLoader


def _imported_pin(token: object, uploads: Path, resolved: ResolvedBrief) -> dict:
    assert resolved.composition_model == "imitative", "Choose an imitative genre to select a subject."
    imported = registered_subject(token, uploads)
    assert imported["frame"] == subject_frame(resolved) and imported["key"] == resolved.home_key, (
        "Key or subject frame changed. Choose the custom MIDI again.")
    return {"subject_stem": imported["stem"], "subject_library": "imported",
            "subject_length_bars": resolved.subject_length_bars}


def with_library_subject_length(data: dict) -> dict:
    """Use a library pin's committed frame length before resolving the brief."""
    choice = data.get("subject_choice")
    if choice is None:
        return data
    assert isinstance(choice, dict), "Choose a subject from the library."
    bars = find_subject(choice.get("frame"), choice.get("stem"))[0]["bars"]
    assert type(bars) is int and bars > 0, "The chosen subject frame needs a positive bar count."
    assert data.get("subject_length_bars", bars) == bars, (
        f"The chosen subject is {bars} bars. Clear or match the Brief's pinned subject length.")
    return {**data, "subject_length_bars": bars}


def _library_pin(choice: object, resolved: ResolvedBrief) -> dict:
    assert isinstance(choice, dict) and resolved.composition_model == "imitative", (
        "Choose an imitative genre to select a subject.")
    frame, stem = choice.get("frame"), choice.get("stem")
    expected = subject_frame(resolved)
    assert frame == expected, f"This subject is in {frame}. The Brief requires {expected}."
    _, _, row = find_subject(frame, stem)
    assert row["home_mode"] == resolved.mode, f"This subject requires a {row['home_mode']} key."
    DcpSubjectSource().generate(brief=replace(resolved, subject_stem=stem, subject_prizes_only=False))
    return {"subject_stem": stem, "subject_length_bars": resolved.subject_length_bars}


def subject_pin(data: dict, uploads: Path, resolved: ResolvedBrief) -> dict:
    if (choice := data.get("subject_choice")) is not None:
        return _library_pin(choice, resolved)
    token = data.get("import_token")
    return _imported_pin(token, uploads, resolved) if token else {}


def _select_library_subject(data: dict, *, resolve: Callable[[dict], ResolvedBrief]) -> dict:
    if data.get("action") == "select_name":
        point = resolve(data)
        assert point.composition_model == "imitative", "Choose an imitative genre to select a subject."
        choice = lookup_subject(data.get("name"), frame=subject_frame(point))
        data = {**data, "subject_choice": choice}
    choice = data.get("subject_choice")
    data, adopted = adopt_library_frame(data, choice)
    resolved = resolve(with_library_subject_length(data))
    _library_pin(choice, resolved)
    return {"subject_choice": choice, "filename": choice["stem"], "home_key": resolved.home_key, **adopted}


def _imported_row(token: object, uploads: Path) -> tuple[dict, dict]:
    """The (frame header, manifest row) of a registered custom-MIDI subject."""
    imported = registered_subject(token, uploads)
    item = read_yaml(IMPORTED_ROOT / imported["frame"] / PRIZES_MANIFEST, CSafeLoader)
    found = entries(item).get(imported["stem"])
    assert found is not None, "Choose the custom MIDI again."
    return item["frame"], found[1]


def _musicxml(data: dict, uploads: Path) -> dict:
    """Write the chosen subject's annotated score to \\output and open it."""
    if data.get("import_token") is None:
        frame, _, row = find_subject(data.get("frame"), data.get("stem"))
    else:
        frame, row = _imported_row(data.get("import_token"), uploads)
    return write_subject_musicxml(frame=frame, row=row)


def subject_request(data: dict, uploads: Path, *, resolve: Callable[[dict], ResolvedBrief]) -> dict:
    action = data.get("action")
    if action == "library":
        return {"rows": flat_entries()}
    if action == "frames":
        return {"frames": list(library_frames())}
    if action == "entries":
        item = manifest(data.get("frame"))
        return {"rows": [{"stem": stem, "category": category}
                         for stem, (category, _) in entries(item).items()]}
    if action == "detail":
        return subject_detail(*find_subject(data.get("frame"), data.get("stem")))
    if action == "import_detail":
        frame, row = _imported_row(data.get("import_token"), uploads)
        return subject_detail(frame, "Custom MIDI", row)
    if action == "musicxml":
        return _musicxml(data, uploads)
    if action == "sources":
        return {"folder": str(SOURCE_DIRECTORY), "files": list(source_files())}
    if action in ("select", "select_name"):
        return _select_library_subject(data, resolve=resolve)
    resolved = resolve(data)
    if action == "select_import":
        token = data.get("import_token")
        _imported_pin(token, uploads, resolved)
        return {"import_token": token, "filename": data["filename"], "home_key": resolved.home_key}
    assert action in (None, "import", "upload"), "Unknown subject action."
    if action == "import":
        data = {**data, "midi": source_midi(data.get("filename"))}
    return register_subject(data, brief=resolved, uploads=uploads)
