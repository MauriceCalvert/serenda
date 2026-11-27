"""Render Composer-style sample MIDIs as subject sweep receipts arrive."""
import argparse
import logging
import time
from pathlib import Path

import psutil
import yaml

from subject_generator.subject_dcp_audition_choice import DEVICE_CHOICES
from subject_generator.subject_dcp_sweep_records import CANDIDATE_DIR, SWEEP_RECORD, resume_sweep
from subject_generator.subject_dcp_watch_render import render_receipt

_LOG = logging.getLogger(__name__)
_POLL_SECONDS: float = 2.0


def scan_run(*, run: Path, tempo: int, seen: dict[Path, int], device: str | None = None,
             single_frame: bool = False, errors: set[Path] | None = None) -> tuple[int, int]:
    """Render a pass of new receipts. A failed receipt leaves other receipts eligible."""
    outstanding = set() if errors is None else errors
    written = failed = 0
    records = sorted(run.glob(SWEEP_RECORD if single_frame else f"*/{SWEEP_RECORD}"))
    for record in records:
        try:  # lawcheck: L001 a failed frame read must not stop the other frames
            frame = yaml.safe_load(record.read_text(encoding="utf-8"))["frame"]
        except (KeyError, OSError, TypeError, yaml.YAMLError) as exc:
            _LOG.error("Could not read %s (%s)", record, exc)
            outstanding.add(record)
            failed += 1
            continue
        outstanding.discard(record)
        count, misses = _scan_receipts(record.parent / CANDIDATE_DIR, frame=frame, tempo=tempo,
                                       seen=seen, device=device, outstanding=outstanding)
        written += count
        failed += misses
    return written, failed


def _scan_receipts(folder: Path, *, frame: dict, tempo: int, seen: dict[Path, int],
                   device: str | None, outstanding: set[Path]) -> tuple[int, int]:
    written = failed = 0
    for receipt in sorted(folder.glob("candidate_*.yaml")):
        try:  # lawcheck: L001 a locked or invalid receipt must not stop other audition files
            revision = receipt.stat().st_mtime_ns
            if seen.get(receipt) == revision:
                continue
            written += render_receipt(receipt=receipt, revision=revision, frame=frame, tempo=tempo, device=device)
            outstanding.discard(receipt)
        except OSError as exc:
            outstanding.add(receipt)
            _LOG.error("Could not read or write files for %s (%s)", receipt, exc)
            failed += 1
            continue
        except (AssertionError, IndexError, KeyError, TypeError, ValueError, yaml.YAMLError) as exc:
            outstanding.add(receipt)
            _LOG.error("Could not render %s (%s)", receipt, exc)
            failed += 1
        seen[receipt] = revision
    return written, failed


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, help="Run directory printed by dcp_subject_search.py")
    parser.add_argument("--device", choices=DEVICE_CHOICES, help="Choose the device each sample must demonstrate")
    parser.add_argument("--once", action="store_true", help="Render currently available receipts and exit")
    parser.add_argument("--frame-tempo", type=int, help=argparse.SUPPRESS)
    parser.add_argument("--finish-file", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--parent-pid", type=int, help=argparse.SUPPRESS)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    run: Path = args.run.resolve()
    single = args.frame_tempo is not None
    tempo = args.frame_tempo if single else resume_sweep(run).tempo
    seen: dict[Path, int] = {}
    if args.once:
        count, failed = scan_run(run=run, tempo=tempo, seen=seen, device=args.device, single_frame=single)
        _LOG.info("Wrote %d sample(s)", count)
        raise SystemExit(int(bool(failed)))
    _LOG.info("Watching %s for subject receipts", run)
    watch(run=run, tempo=tempo, seen=seen, device=args.device, single_frame=single,
          finished=args.finish_file, parent=args.parent_pid)


def watch(*, run: Path, tempo: int, seen: dict[Path, int], device: str | None,
          single_frame: bool, finished: Path | None, parent: int | None) -> None:
    errors: set[Path] = set()
    try:  # lawcheck: L001 Ctrl+C is the normal shutdown for a foreground watcher
        while (finished is None or not finished.exists()) and (parent is None or psutil.pid_exists(parent)):
            scan_run(run=run, tempo=tempo, seen=seen, device=device, single_frame=single_frame, errors=errors)
            time.sleep(_POLL_SECONDS)
    except KeyboardInterrupt:
        _LOG.info("Stopped watching %s", run)
        return
    count, _ = scan_run(run=run, tempo=tempo, seen=seen, device=device, single_frame=single_frame, errors=errors)
    _LOG.info("Final scan wrote %d sample(s)", count)
    raise SystemExit(int(bool(errors)))


if __name__ == "__main__":
    main()
