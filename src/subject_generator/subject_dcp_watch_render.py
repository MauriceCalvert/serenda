"""Render one selected subject audition from an atomic sweep receipt."""
import logging
import re
import sys
from fractions import Fraction
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

import yaml

from counterpoint import stretto_truncate
from midi import subject_demo, subject_demo_devices
from output.subject_demo_score_midi import write_timeline_midi
from subject_generator.subject_dcp_audition_choice import ordered_auditions
from subject_generator import subject_dcp_audition_name
from subject_generator.subject_dcp_audition_name import (
    AUDITIONS_DIR, audition_prefix, device_tail, has_prefix, reserve, row_prefix)
from subject_generator import subject_dcp_clean_audition
from subject_generator.subject_dcp_clean_audition import CleanAudition, has_varied_counterlines, prepare_clean_audition
from subject_generator.subject_dcp_brief import sweep_key
from subject_generator.subject_dcp_mapping import fits_frame
from subject_generator.subject_dcp_pitch_variety import MIN_COUNTERSUBJECT_NOTES, varied_pitches
from theory.harmony_scale import parse_key

_LOG = logging.getLogger("dcp_watch_samples")
_RENDER_MODULES = (sys.modules[__name__], subject_dcp_clean_audition, subject_demo, subject_demo_devices, stretto_truncate,
                   subject_dcp_audition_name)
_FILE_STEM = re.compile(r"[A-Za-z0-9_-]+")


def _folder(receipt: Path) -> Path:
    """The run's single first-level audition folder: the receipt sits in <run>/<frame>/candidates."""
    return receipt.parent.parent.parent / AUDITIONS_DIR


def _claim(receipt: Path) -> Path:
    """The file this receipt's last audition went to, kept beside the receipt so a re-render replaces it."""
    return receipt.with_suffix(".audition")


def _existing(receipt: Path, *, device: str | None) -> Path | None:
    names = yaml.safe_load(_claim(receipt).read_text(encoding="utf-8")) if _claim(receipt).is_file() else {}
    name = names.get(device or "general")
    return None if name is None else _folder(receipt) / name


def _place(receipt: Path, *, prefix: str, device: str | None) -> Path:
    """The audition path for *prefix*: the one this receipt already holds when its fields still match, else a
    fresh claim on the next free sequence number (the old file goes, so one receipt keeps one audition)."""
    held = _existing(receipt, device=device)
    tail = device_tail(device)
    if held is not None and has_prefix(held.name, prefix=prefix, tail=tail):
        return held
    if held is not None:
        held.unlink(missing_ok=True)
    path = reserve(_folder(receipt), prefix=prefix, tail=tail)
    names = yaml.safe_load(_claim(receipt).read_text(encoding="utf-8")) if _claim(receipt).is_file() else {}
    _claim(receipt).write_text(yaml.safe_dump({**names, device or "general": path.name}), encoding="utf-8")
    return path


def render_receipt(*, receipt: Path, revision: int, frame: dict, tempo: int, device: str | None) -> int:
    payload = yaml.safe_load(receipt.read_text(encoding="utf-8"))
    rows = payload.get("combinations") if isinstance(payload, dict) else None
    if rows == [] and payload.get("subject"):
        durations = tuple(Fraction(value) for value in payload["subject"]["durations"])
        return int(device is None and fits_frame(durations, metre=tuple(frame["metre"]), bars=frame["bars"])
                   and _publish_solo(receipt, payload["subject"]))
    assert isinstance(rows, list) and rows and all(isinstance(row, dict) for row in rows), (
        f"{receipt} needs a nonempty list of combination mappings")
    held = _existing(receipt, device=device)
    revision = max(revision, *(Path(module.__file__).stat().st_mtime_ns for module in _RENDER_MODULES))
    if held is not None and held.is_file() and held.stat().st_mtime_ns >= revision:
        return 0
    eligible = eligible_rows(rows)
    for row in ordered_auditions(eligible, frame=frame, device=device):
        sample = prepare_clean_audition(row, frame=frame, device=device)
        if sample is not None:
            path = _place(receipt, prefix=row_prefix(row, devices=len(sample.devices)), device=device)
            _write_sample(row=row, receipt=receipt, sample=sample, path=path, tempo=tempo)
            return 1
    if held is not None and held.is_file():
        held.replace(held.with_suffix(".rejected"))
    return 0


def _publish_solo(receipt: Path, subject: dict) -> bool:
    """A subject swept without countersubjects: named by its mode and note count alone."""
    prefix = audition_prefix(mode=parse_key(subject["home_key"])[1], subject_notes=len(subject["degrees"]),
                             cs_notes=0, cs2_notes=0, strettos=0, invertible=0, devices=0)
    if _existing(receipt, device=None) is not None:
        return False
    path = _place(receipt, prefix=prefix, device=None)
    with TemporaryDirectory(dir=path.parent) as work:
        staged = Path(work) / path.name
        copyfile(receipt.with_suffix(".mid"), staged)
        staged.replace(path)
    return True


def eligible_rows(rows: list[dict]) -> list[dict]:
    """The combinations a sweep may audition: every countersubject varied in pitch and in rhythm."""
    return [row for row in rows if _varied(row) and has_varied_counterlines(row)]


def _varied(row: dict) -> bool:
    for voice in ("cs", "cs2"):
        degrees = row.get(f"{voice}_degrees")
        if degrees and (len(degrees) < MIN_COUNTERSUBJECT_NOTES or not varied_pitches(degrees=degrees,
                key=sweep_key(row["home_mode"]), alterations=row.get(f"{voice}_alteration"))):
            return False
    return True


def _write_sample(*, row: dict, receipt: Path, sample: CleanAudition, path: Path, tempo: int) -> None:
    stem = row.get("stem") if isinstance(row, dict) else None
    assert isinstance(stem, str) and stem.startswith(f"{receipt.stem}_") and _FILE_STEM.fullmatch(stem), (
        f"{receipt} has an invalid combination stem {stem!r}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as work:
        staged = Path(work) / "sample.mid"
        write_timeline_midi(sample.timeline, path=staged, tempo=tempo, selected=sample.sections)
        staged.replace(path)
    _LOG.info("Wrote %s (combination %s)", path, stem.removeprefix(f"{receipt.stem}_"))
