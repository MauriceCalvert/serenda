"""Render one selected subject audition from an atomic sweep receipt."""
import logging
import re
from fractions import Fraction
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

import yaml

from output.subject_demo_score_midi import write_timeline_midi
from subject_generator.subject_dcp_audition_choice import ordered_auditions
from subject_generator import subject_dcp_clean_audition
from subject_generator.subject_dcp_clean_audition import CleanAudition, has_varied_counterlines, prepare_clean_audition
from subject_generator.subject_dcp_brief import sweep_key
from subject_generator.subject_dcp_mapping import fits_frame
from subject_generator.subject_dcp_pitch_variety import varied_pitches

_LOG = logging.getLogger("dcp_watch_samples")
_AUDITIONS_DIR: Path = Path("auditions", "clean")
_FILE_STEM = re.compile(r"[A-Za-z0-9_-]+")


def render_receipt(*, receipt: Path, revision: int, frame: dict, tempo: int, device: str | None) -> int:
    payload = yaml.safe_load(receipt.read_text(encoding="utf-8"))
    rows = payload.get("combinations") if isinstance(payload, dict) else None
    if rows == [] and payload.get("subject"):
        durations = tuple(Fraction(value) for value in payload["subject"]["durations"])
        return int(device is None and fits_frame(durations, metre=tuple(frame["metre"]), bars=frame["bars"])
                   and _publish_solo(receipt))
    assert isinstance(rows, list) and rows and all(isinstance(row, dict) for row in rows), (
        f"{receipt} needs a nonempty list of combination mappings")
    folder = receipt.parent.parent / _AUDITIONS_DIR / (device or "general")
    path = folder / receipt.with_suffix(".mid").name
    revision = max(revision, Path(__file__).stat().st_mtime_ns,
                   Path(subject_dcp_clean_audition.__file__).stat().st_mtime_ns)
    if path.is_file() and path.stat().st_mtime_ns >= revision:
        return 0
    eligible = [row for row in rows if _varied(row) and has_varied_counterlines(row)]
    for row in ordered_auditions(eligible, frame=frame, device=device):
        sample = prepare_clean_audition(row, frame=frame, device=device)
        if sample is not None:
            _write_sample(row=row, receipt=receipt, sample=sample, path=path, tempo=tempo)
            return 1
    if path.is_file() and path.stat().st_mtime_ns < revision:
        path.replace(path.with_suffix(".rejected"))
    return 0


def _publish_solo(receipt: Path) -> bool:
    folder = receipt.parent.parent / _AUDITIONS_DIR / "general"
    folder.mkdir(parents=True, exist_ok=True)
    dest = folder / receipt.with_suffix(".mid").name
    if dest.exists():
        return False
    with TemporaryDirectory(dir=folder) as work:
        staged = Path(work) / dest.name
        copyfile(receipt.with_suffix(".mid"), staged)
        staged.replace(dest)
    return True


def _varied(row: dict) -> bool:
    for voice in ("cs", "cs2"):
        degrees = row.get(f"{voice}_degrees")
        if degrees and not varied_pitches(degrees=degrees,
                key=sweep_key(row["home_mode"]), alterations=row.get(f"{voice}_alteration")):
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
