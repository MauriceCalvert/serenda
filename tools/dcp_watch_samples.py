"""Render Composer-style sample MIDIs as subject sweep receipts arrive."""
import argparse
import logging
import re
import time
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml

from output.subject_demo_score_midi import write_score_demo_midi
from subject_generator.subject_dcp_audition_choice import DEVICE_CHOICES, choose_audition
from subject_generator.subject_dcp_render import pair_from_survivor
from subject_generator.subject_dcp_sweep_records import CANDIDATE_DIR, SWEEP_RECORD, resume_sweep

_LOG = logging.getLogger(__name__)
_POLL_SECONDS: float = 2.0
_AUDITIONS_DIR: str = "auditions"
_FILE_STEM = re.compile(r"[A-Za-z0-9_-]+")


def _render_receipt(*, receipt: Path, revision: int, frame: dict, tempo: int, device: str | None) -> int:
    payload = yaml.safe_load(receipt.read_text(encoding="utf-8"))
    rows = payload.get("combinations") if isinstance(payload, dict) else None
    assert isinstance(rows, list) and rows and all(isinstance(row, dict) for row in rows), (
        f"{receipt} needs a nonempty list of combination mappings")
    row = choose_audition(rows, frame=frame, device=device)
    if row is None:
        return 0
    folder = receipt.parent.parent / _AUDITIONS_DIR / (device or "general")
    return int(_write_sample(row=row, receipt=receipt, revision=revision,
                             frame=frame, samples=folder, tempo=tempo))


def _write_sample(*, row: dict, receipt: Path, revision: int, frame: dict,
                  samples: Path, tempo: int) -> bool:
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
        write_score_demo_midi(pair=pair, brief=brief, path=staged, tempo=tempo)
        staged.replace(path)
    _LOG.info("Wrote %s (combination %s)", path, stem.removeprefix(f"{receipt.stem}_"))
    return True


def scan_run(*, run: Path, tempo: int, seen: dict[Path, int], device: str | None = None) -> tuple[int, int]:
    """Render a pass of new receipts. A failed receipt leaves other receipts eligible."""
    written = failed = 0
    for record in sorted(run.glob(f"*/{SWEEP_RECORD}")):
        try:  # lawcheck: L001 a failed frame read must not stop the other frames
            frame = yaml.safe_load(record.read_text(encoding="utf-8"))["frame"]
        except (KeyError, OSError, TypeError, yaml.YAMLError) as exc:
            _LOG.error("Could not read %s (%s)", record, exc)
            failed += 1
            continue
        receipts = record.parent / CANDIDATE_DIR
        for receipt in sorted(receipts.glob("candidate_*.yaml")):
            try:  # lawcheck: L001 a locked or invalid receipt must not stop other audition files
                revision = receipt.stat().st_mtime_ns
                if seen.get(receipt) == revision:
                    continue
                written += _render_receipt(receipt=receipt, revision=revision, frame=frame, tempo=tempo, device=device)
            except OSError as exc:
                _LOG.error("Could not read or write files for %s (%s)", receipt, exc)
                failed += 1
                continue
            except (AssertionError, KeyError, TypeError, ValueError, yaml.YAMLError) as exc:
                _LOG.error("Could not render %s (%s)", receipt, exc)
                failed += 1
            seen[receipt] = revision
    return written, failed


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, help="Run directory printed by dcp_subject_search.py")
    parser.add_argument("--device", choices=DEVICE_CHOICES, help="Choose the device each sample must demonstrate")
    parser.add_argument("--once", action="store_true", help="Render currently available receipts and exit")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    run: Path = args.run.resolve()
    tempo = resume_sweep(run).tempo
    seen: dict[Path, int] = {}
    if args.once:
        count, failed = scan_run(run=run, tempo=tempo, seen=seen, device=args.device)
        _LOG.info("Wrote %d sample(s)", count)
        raise SystemExit(int(bool(failed)))
    _LOG.info("Watching %s for subject receipts", run)
    try:  # lawcheck: L001 Ctrl+C is the normal shutdown for a foreground watcher
        while True:
            scan_run(run=run, tempo=tempo, seen=seen, device=args.device)
            time.sleep(_POLL_SECONDS)
    except KeyboardInterrupt:
        _LOG.info("Stopped watching %s", run)


if __name__ == "__main__":
    main()
