"""Register and retrieve a validated Custom subject in Composer's uploads directory."""

import json
import re
import subprocess
import sys
from dataclasses import replace
from pathlib import Path
from threading import Lock
from uuid import uuid4

import yaml

from composer_subject_library import MAX_MIDI_BYTES, subject_detail
from common.constants import WEAVE_LINE_COUNT
from common.domain_brief import ResolvedBrief
from common.yaml_cache import read_yaml
from subject_generator.subject_dcp_frame import PRIZES_MANIFEST, frame_dirname, library_root
from subject_generator.subject_dcp_import_write import IMPORT_STEM_PREFIX
from subject_source_dcp import DcpSubjectSource

ROOT = Path(__file__).resolve().parents[2]
IMPORT_LOCK = Lock()
IMPORT_TOKEN = re.compile(r"[0-9a-f]{32}")


def registered_subject(token: object, uploads: Path) -> dict:
    assert isinstance(token, str) and IMPORT_TOKEN.fullmatch(token), "Choose the custom MIDI again."
    path = uploads / f"{token}.json"
    assert path.is_file(), "Choose the custom MIDI again."
    return json.loads(path.read_text(encoding="utf-8"))


def subject_frame(brief: ResolvedBrief) -> str:
    return frame_dirname(
        metre=tuple(brief.metre), bars=brief.subject_length_bars,
        harmonic_rhythm=brief.harmonic_rhythm, voice_count=min(brief.thematic_voices, WEAVE_LINE_COUNT),
        invertible=brief.invertible)


def _run_import(command: list[str]) -> None:
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                            errors="replace", check=False)
    report = result.stderr or result.stdout
    reason = next((line.removeprefix("AssertionError: ") for line in reversed(report.splitlines())
                   if line.startswith("AssertionError: ")), report.strip())
    assert result.returncode == 0, reason or "The MIDI importer did not complete."


def register_subject(data: dict, *, brief: ResolvedBrief, uploads: Path) -> dict:
    assert brief.composition_model == "imitative", "This form has no imported subject pin."
    filename = data.get("filename")
    assert isinstance(filename, str) and not set(filename) & {"/", chr(92)} and (
        Path(filename).suffix.lower() in {".mid", ".midi"}), "Choose a MIDI file."
    midi = data.get("midi")
    assert isinstance(midi, list) and 0 < len(midi) <= MAX_MIDI_BYTES, "MIDI must be at most 128 KiB."
    token = uuid4().hex
    name = f"ui{token}"
    uploads.mkdir(parents=True, exist_ok=True)
    path = uploads / f"{name}.mid"
    path.write_bytes(bytes(midi))
    command = [
        sys.executable, str(ROOT / "tools" / "dcp_subject_import.py"),
        "--midi", str(path), "--key", brief.home_key, "--name", name,
        "--metre", "/".join(map(str, brief.metre)), "--bars", str(brief.subject_length_bars),
        "--harmonic-rhythm", brief.harmonic_rhythm, "--invertible", str(brief.invertible).lower(),
        "--voices", str(min(brief.thematic_voices, WEAVE_LINE_COUNT)), "--workers", "1", "--demos", "0",
    ]
    with IMPORT_LOCK:
        _run_import(command)
        frame = subject_frame(brief)
        manifest_path = library_root("imported") / frame / PRIZES_MANIFEST
        manifest = read_yaml(manifest_path, yaml.CSafeLoader)
        assert isinstance(manifest, dict), f"{manifest_path} must contain a YAML mapping."
    rows = manifest.get("subjects", []) + manifest.get("prizes", [])
    chosen = next((row for row in rows if row["stem"].startswith(f"{IMPORT_STEM_PREFIX}_{name}_")), None)
    assert chosen is not None, "The importer returned no certified subject for this frame."
    stem = chosen["stem"]
    pinned = replace(brief, subject_stem=stem, subject_library="imported")
    DcpSubjectSource().generate(brief=pinned)
    metadata = {"frame": frame, "stem": stem, "key": brief.home_key}
    pending = uploads / f"{token}.tmp"
    pending.write_text(json.dumps(metadata), encoding="utf-8")
    pending.replace(uploads / f"{token}.json")
    return {"import_token": token, "filename": filename, "home_key": brief.home_key,
            "detail": subject_detail(manifest["frame"], "Custom MIDI", chosen)}
