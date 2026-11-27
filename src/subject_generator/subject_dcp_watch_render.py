"""Render one selected subject audition from an atomic sweep receipt."""
import logging
import re
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

import yaml

from output.subject_demo_score_midi import write_score_demo_midi
from subject_generator.subject_dcp_audition_choice import choose_audition, device_sections
from subject_generator.subject_dcp_brief import sweep_key
from subject_generator.subject_dcp_pitch_variety import varied_pitches
from subject_generator.subject_dcp_render import pair_from_survivor

_LOG = logging.getLogger("dcp_watch_samples")
_AUDITIONS_DIR: str = "auditions"
_FILE_STEM = re.compile(r"[A-Za-z0-9_-]+")


def render_receipt(*, receipt: Path, revision: int, frame: dict, tempo: int, device: str | None) -> int:
    payload = yaml.safe_load(receipt.read_text(encoding="utf-8"))
    rows = payload.get("combinations") if isinstance(payload, dict) else None
    if rows == [] and payload.get("subject"):
        return int(device is None and _publish_solo(receipt))
    assert isinstance(rows, list) and rows and all(isinstance(row, dict) for row in rows), (
        f"{receipt} needs a nonempty list of combination mappings")
    row = choose_audition([row for row in rows if _varied(row)], frame=frame, device=device)
    if row is None:
        return 0
    folder = receipt.parent.parent / _AUDITIONS_DIR / (device or "general")
    return int(_write_sample(row=row, receipt=receipt, revision=revision,
                             frame=frame, samples=folder, tempo=tempo, device=device))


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


def _write_sample(*, row: dict, receipt: Path, revision: int, frame: dict,
                  samples: Path, tempo: int, device: str | None) -> bool:
    stem = row.get("stem") if isinstance(row, dict) else None
    assert isinstance(stem, str) and stem.startswith(f"{receipt.stem}_") and _FILE_STEM.fullmatch(stem), (
        f"{receipt} has an invalid combination stem {stem!r}")
    path = samples / receipt.with_suffix(".mid").name
    if path.is_file() and path.stat().st_mtime_ns >= revision:
        return False
    pair, brief = pair_from_survivor(row=row, frame=frame)
    samples.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=samples) as work:
        staged = Path(work) / "sample.mid"
        write_score_demo_midi(pair=pair, brief=brief, path=staged, tempo=tempo, sections_with=device_sections(device))
        staged.replace(path)
    _LOG.info("Wrote %s (combination %s)", path, stem.removeprefix(f"{receipt.stem}_"))
    return True
