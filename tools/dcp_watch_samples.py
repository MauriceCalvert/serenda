"""Render Composer-style sample MIDIs as subject sweep receipts arrive."""
import argparse
import logging
import time
from pathlib import Path

import yaml

from subject_generator.subject_dcp_audition_choice import DEVICE_CHOICES
from subject_generator.subject_dcp_sweep_records import CANDIDATE_DIR, SWEEP_RECORD, resume_sweep
from subject_generator.subject_dcp_watch_render import render_receipt

_LOG = logging.getLogger(__name__)
_POLL_SECONDS: float = 2.0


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
                written += render_receipt(receipt=receipt, revision=revision, frame=frame, tempo=tempo, device=device)
            except OSError as exc:
                _LOG.error("Could not read or write files for %s (%s)", receipt, exc)
                failed += 1
                continue
            except (AssertionError, IndexError, KeyError, TypeError, ValueError, yaml.YAMLError) as exc:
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
