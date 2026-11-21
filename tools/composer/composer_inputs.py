"""Resolve composer form choices and register operator-supplied MIDI subjects."""

import subprocess
import sys
from pathlib import Path
from threading import Lock
from uuid import uuid4

import yaml

from brief.brief_resolver import resolve
from common.constants import KEY_PC, WEAVE_LINE_COUNT
from common.domain_brief import ResolvedBrief
from driver_scoring import AFFECTS_DIR, GENRES_DIR
from planner.peer_rhythm_source import profiled_metres
from subject_generator.subject_dcp_frame import PRIZES_MANIFEST, frame_dirname, library_root
from subject_generator.subject_dcp_import_write import IMPORT_STEM_PREFIX
from subject_source_dcp import DcpSubjectSource

ROOT = Path(__file__).resolve().parents[2]
IMPORT_LOCK = Lock()
BRIEF_KEYS = {"genre", "consort", "seed", "home_key", "title", "intricacy",
              "metre", "ornamentation", "playback_tempo_bpm", "duration_seconds"}


def read_yaml(path: Path) -> dict:
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(value, dict), f"{path} must contain a YAML mapping."
    return value


def genres() -> list[str]:
    return sorted(path.stem for path in GENRES_DIR.glob("*.yaml")
                  if not read_yaml(path).get("disabled"))


def resolve_input(data: dict) -> dict:
    brief = {key: value for key, value in data.items() if key in BRIEF_KEYS and value not in (None, "")}
    assert brief.get("genre") in genres(), "Choose an enabled genre."
    seed = brief.get("seed")
    assert type(seed) is int and 1000 <= seed <= 9999, "Seed must be between 1000 and 9999."
    key = brief.get("home_key")
    assert key is None or isinstance(key, str) and key.removesuffix("m") in KEY_PC, "Choose a valid key."
    return brief


def _resolve(brief: dict) -> ResolvedBrief:
    return resolve(GENRES_DIR, AFFECTS_DIR, brief)


def _eligible_metres(brief: dict, resolved: ResolvedBrief) -> list[str]:
    eligible = {tuple(resolved.metre)}
    for metre in profiled_metres() - eligible:
        try:  # lawcheck: L001 the production resolver refuses ineligible metre pins
            _resolve({**brief, "metre": list(metre)})
        except (AssertionError, ValueError):
            continue
        eligible.add(metre)
    return [f"{n}/{d}" for n, d in sorted(eligible)]


def _subject_pin(brief: ResolvedBrief) -> str | None:
    if brief.composition_model != "imitative" or brief.intricacy == "solo":
        return None
    return DcpSubjectSource(prizes_only=True).generate(brief=brief).source_stem


def preview(data: dict) -> dict:
    brief = resolve_input(data)
    resolved = _resolve(brief)
    preset = read_yaml(GENRES_DIR / f"{resolved.genre}.yaml")
    consorts = [
        path.stem for path in (ROOT / "data" / "consorts").glob("*.yaml")
        if "forces" not in preset and len(read_yaml(path).get("voices", [])) == resolved.voice_count]
    try:  # lawcheck: L001 show the resolver's prize refusal while keeping the controls editable
        subject, warning = _subject_pin(resolved), ""
    except AssertionError as error:
        subject, warning = None, str(error)
    return {
        "key": resolved.home_key.removesuffix("m"),
        "keys": sorted(KEY_PC),
        "mode": "minor" if resolved.home_key.endswith("m") else "major",
        "title": resolved.title or resolved.genre.replace("_", " ").title(),
        "intricacy": resolved.intricacy,
        "tempo": resolved.playback_tempo_bpm or resolved.tempo_bpm,
        "metre": "/".join(map(str, resolved.metre)),
        "metres": _eligible_metres(brief, resolved),
        "ornament": resolved.ornamentation,
        "consorts": consorts,
        "form": resolved.composition_model,
        "subject": subject,
        "warning": warning,
    }


def compose_brief(data: dict, imports: dict[str, dict]) -> dict:
    brief = resolve_input(data)
    token = data.get("import_token")
    if token:
        assert isinstance(token, str) and token in imports, "Choose the custom MIDI again."
        imported = imports[token]
        resolved = _resolve(brief)
        assert imported["frame"] == _frame(resolved) and imported["key"] == resolved.home_key, (
            "Key or subject frame changed. Choose the custom MIDI again.")
        return {**brief, "subject_stem": imported["stem"], "subject_library": "imported",
                "subject_length_bars": resolved.subject_length_bars}
    pin = _subject_pin(_resolve(brief))
    return {**brief, "subject_stem": pin} if pin else brief


def _frame(brief: ResolvedBrief) -> str:
    return frame_dirname(
        metre=tuple(brief.metre), bars=brief.subject_length_bars,
        harmonic_rhythm=brief.harmonic_rhythm, voice_count=min(brief.thematic_voices, WEAVE_LINE_COUNT),
        invertible=brief.invertible)


def import_subject(data: dict, uploads: Path) -> dict:
    brief = _resolve(resolve_input(data))
    assert brief.composition_model == "imitative", "This form has no imported subject pin."
    filename = data.get("filename")
    assert isinstance(filename, str) and not set(filename) & {"/", chr(92)} and (
        Path(filename).suffix.lower() in {".mid", ".midi"}), "Choose a MIDI file."
    midi = data.get("midi")
    assert isinstance(midi, list) and 0 < len(midi) <= 131072, "MIDI must be at most 128 KiB."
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
        "--voices", str(min(brief.thematic_voices, WEAVE_LINE_COUNT)), "--workers", "1",
    ]
    with IMPORT_LOCK:
        result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                                errors="replace", check=False)
        assert result.returncode == 0, result.stderr or result.stdout
        frame = _frame(brief)
        manifest = read_yaml(library_root("imported") / frame / PRIZES_MANIFEST)
    rows = manifest.get("subjects", []) + manifest.get("prizes", [])
    stem = next((row["stem"] for row in rows if row["stem"].startswith(f"{IMPORT_STEM_PREFIX}_{name}_")), None)
    assert stem, "The importer returned no certified subject for this frame."
    pin = {**resolve_input(data), "subject_stem": stem, "subject_library": "imported",
           "subject_length_bars": brief.subject_length_bars}
    DcpSubjectSource().generate(brief=_resolve(pin))
    return {"import_token": token, "filename": filename, "frame": frame, "stem": stem, "key": brief.home_key}
