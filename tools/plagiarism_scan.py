"""Anti-plagiarism gate: scan generated .note files against the Bach witness
corpus (docs/Tier3_Design/bwv1054_genre.md section 7). Pre-audition gate, an
error tier -- a finding here blocks the audition, it is not a warning.

Usage:
    python tools/plagiarism_scan.py <piece.note> [...] [--witnesses DIR]

Calibration (2026-07-09, falsified on real 146-bar bwv1054 output): a window
FAILS only when it matches exactly ONE witness group (a unique-source quote).
Scanning Bach against Bach showed the same interval string recurring across
independent pieces (e.g. one window matching both BWV1054 and BWV1052) --
shared baroque lingua franca, not a quote -- so >=2-group windows are logged
at INFO as generic. BWV1054 (1256_*) and BWV1042 (1697_*) are one group: the
same movement, Bach's own transcription. And a uniform-rhythm window (every
duration ratio 1 -- the all-16th concerto surface) carries zero rhythmic
information, so its melodic bar is 12 intervals (13 notes) instead of 8. The
head rule (>=6 identical intervals, bars 1-2 vs witness bars 1-2) fails
regardless of group count.

The default witness directory is the MAIN checkout's samples_full/bach; if it
is missing or empty the gate THROWS (L021, never silently skips) with the
build_samples command that creates the extracts.

Exit code 0 = clean, 1 = plagiarism found. Every failure is logged with the
generated voice and window position (bar + offset in whole notes) and the
witness file, voice, and location matched.
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from checker.interval_ngram import (  # noqa: E402
    ScanReport, WindowMatch, WitnessIndexes, build_witness_indexes,
    find_head_quotes, find_window_matches,
)
from checker.note_stream_reader import VoiceRows, read_voices  # noqa: E402

_DEFAULT_WITNESSES: Path = Path(
    r"D:\projects\Barok\barok\source\serenda\samples_full\bach")
_EXIT_CLEAN: int = 0
_EXIT_PLAGIARISM: int = 1

_logger: logging.Logger = logging.getLogger("plagiarism_scan")


def load_witnesses(directory: Path) -> dict[str, VoiceRows]:
    """Every witness .note in *directory*, keyed by file stem. Throws if the
    directory is missing or holds no .note files (L021)."""
    fix: str = (
        "run src/corpus/tools/build_samples.py --full --piece <id> bach to build "
        "the witness extracts; the gate never silently skips (L021)")
    assert directory.is_dir(), (
        f"plagiarism_scan: witness directory {directory} is missing -- {fix}")
    files: list[Path] = sorted(directory.glob("*.note"))
    assert files, (
        f"plagiarism_scan: witness directory {directory} has no .note files -- {fix}")
    return {f.stem: read_voices(path=f) for f in files}


def _report_failures(kind: str, piece: Path, matches: list[WindowMatch]) -> None:
    """Log one error line per failure: generated position + witness location."""
    for m in matches:
        _logger.error(
            "%s: %s (%d pairs) in voice %d at bar %d (offset %s) matches "
            "witness %s voice %d bar %d (offset %s)",
            piece.name, kind, m.pairs, m.voice, m.bar, m.onset,
            m.location.witness, m.location.voice, m.location.bar, m.location.onset)


def scan_piece(piece: Path, indexes: WitnessIndexes) -> int:
    """Scan one generated .note against both rules; return the FAILURE count.

    Generic windows (matching >=2 witness groups) are logged at INFO and do
    not count as failures."""
    voices: VoiceRows = read_voices(path=piece)
    report: ScanReport = find_window_matches(voices=voices, indexes=indexes)
    heads: list[WindowMatch] = find_head_quotes(voices=voices, indexes=indexes)
    _report_failures(kind="unique-source melodic quote", piece=piece,
                     matches=list(report.quotes))
    _report_failures(kind="head quote (>=6 identical intervals in bars 1-2)",
                     piece=piece, matches=heads)
    for g in report.generics:
        _logger.info(
            "%s: generic (%d groups) %d-pair window in voice %d at bar %d (offset %s)",
            piece.name, len(g.groups), g.pairs, g.voice, g.bar, g.onset)
    if not report.quotes and not heads:
        _logger.info("%s: clean (%d generic windows)", piece.name, len(report.generics))
    return len(report.quotes) + len(heads)


def main(argv: list[str]) -> int:
    """CLI entry: build the witness indexes once, scan every piece."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("pieces", nargs="+", type=Path,
                        help="generated .note files to scan")
    parser.add_argument("--witnesses", type=Path, default=_DEFAULT_WITNESSES,
                        help="witness .note directory (default: main checkout "
                             "samples_full/bach)")
    args: argparse.Namespace = parser.parse_args(args=argv)
    indexes: WitnessIndexes = build_witness_indexes(
        witnesses=load_witnesses(directory=args.witnesses))
    total: int = sum(scan_piece(piece=piece, indexes=indexes) for piece in args.pieces)
    return _EXIT_PLAGIARISM if total > 0 else _EXIT_CLEAN


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    sys.exit(main(argv=sys.argv[1:]))
