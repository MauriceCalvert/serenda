"""Run the piece-level checker over .note CSV files.

Usage:
    python tools/check_piece_cli.py --metre 3/8 output/episodes/Freude_C_45729.note ...

`--metre N/D` is REQUIRED: the .note CSV carries no metre, and every metric arm of the checker
(W4's beat octaves, the metric parallels, the strong-beat rules) reads the piece's beats from it.
It used to be hard-coded to 4/4, which judged every 3/8, 6/8 or 2/2 file on the wrong beats.

Exit status is 0 when no file carries an ERROR (the D012 tier E010 gates on) and 1 when any does;
the error count itself is logged. The count is never the status: a shell reads a status modulo 256,
so 256 errors would read clean, and argparse's usage error (2) and an assert (1) would read as
counts. Warnings are logged and never counted.

A `.note` beside its `<stem>.lines` sidecar (G3d design S7.1) is read through `output.note_lines.mark_lines`, so a
same-track chord's line note is the one the compose gate read (the scarlatti right hand's TOP, which the line rule
could not tell from the rows alone). PARITY (design S4.6): for any argument set A this CLI passes, `check_piece` on the
in-memory notes and on their re-read `.note` + `.lines` give the same faults. The CLI has never passed the compose
gate's own arguments (no grid, no spans, `PAIR_DEFAULT`, default ranges), and `Note.degree` reads back as 1 (no
checker kind reads it).
"""

import argparse
import logging
import sys
from csv import DictReader
from fractions import Fraction
from pathlib import Path


from common.domain import Note
from checker.pair_scope import PAIR_DEFAULT
from driver_capability import default_voice_ranges
from checker.piece_checker import PieceFault, check_piece, report_faults
from output.note_lines import mark_lines

logging.basicConfig(level=logging.INFO, format="%(message)s")
_logger: logging.Logger = logging.getLogger("check_piece_cli")


def load_note_csv(path: Path) -> list[Note]:
    """Load a .note CSV (offset,midi,duration,track,bar,beat,pitch).

    Offsets/durations are 4-decimal strings of dyadic values; Fraction
    parses them exactly. The CSV carries no degree information; the
    checker does not consult Note.degree, so it is filled with 1. Its
    same-track chords are marked by the `<stem>.lines` beside it
    (`output.note_lines.mark_lines`; no sidecar: each chord's line is its lowest).
    """
    notes: list[Note] = []
    text: str = path.read_text(encoding="ascii")
    for row in DictReader(text.strip().splitlines()):
        notes.append(Note(
            pitch=int(row["midi"]),
            onset=Fraction(row["offset"]),
            duration=Fraction(row["duration"]),
            voice=int(row["track"]),
            degree=1,
        ))
    return mark_lines(notes=notes, lines_path=path.with_suffix(".lines"))


def parse_metre(text: str) -> tuple[int, int]:
    """`N/D` -> (N, D). Anything else is refused: a guessed metre judges every beat wrongly."""
    num, sep, den = text.partition("/")
    assert sep == "/" and num.isdigit() and den.isdigit() and int(num) > 0, (
        f"--metre {text!r}: expected N/D with positive whole numbers, e.g. 4/4, 3/8 or 12/8")
    return int(num), int(den)


def main(argv: list[str]) -> int:
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--metre", required=True, type=parse_metre,
                        help="the files' metre as N/D (4/4, 3/8, 12/8 ...)")
    parser.add_argument("notes", nargs="+", type=Path, help=".note CSV files")
    args: argparse.Namespace = parser.parse_args(argv)
    total: int = 0
    for path in args.notes:
        notes: list[Note] = load_note_csv(path=path)
        # A .note file carries no scoring: the scoring-free pair input (every pair one keyboard body, index order,
        # the rank names; checker.pair_scope), every voice bounded by the default binding's body compass.
        faults: list[PieceFault] = check_piece(
            notes=notes, metre=args.metre, voice_ranges=default_voice_ranges(notes), pairs=PAIR_DEFAULT)
        # check_piece no longer logs; a display site reports the final list itself.
        report_faults(faults=faults, metre=args.metre,
                      names=PAIR_DEFAULT.names(present={n.voice for n in notes}))
        errors: int = sum(1 for f in faults if f.severity == "error")
        _logger.info("%s: %d error(s), %d warning(s)", path.name, errors, len(faults) - errors)
        total += errors
    _logger.info("%d error(s) in all", total)
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(argv=sys.argv[1:]))
