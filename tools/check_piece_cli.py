"""Run the piece-level checker over .note CSV files.

Usage:
    python tools/check_piece_cli.py output/episodes/Freude_C_45729.note ...

Exit code is the total hard-fault count (0 = clean).
"""

import logging
import sys
from csv import DictReader
from fractions import Fraction
from pathlib import Path


from common.domain import Note
from checker.piece_checker import PieceFault, check_piece, report_faults
from common import voice_layout

logging.basicConfig(level=logging.INFO, format="%(message)s")
_logger: logging.Logger = logging.getLogger("check_piece_cli")


def load_note_csv(path: Path) -> list[Note]:
    """Load a .note CSV (offset,midi,duration,track,bar,beat,pitch).

    Offsets/durations are 4-decimal strings of dyadic values; Fraction
    parses them exactly. The CSV carries no degree information; the
    checker does not consult Note.degree, so it is filled with 1.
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
    return notes


def main(argv: list[str]) -> int:
    assert len(argv) >= 1, "usage: check_piece_cli.py <file.note> [...]"
    total: int = 0
    for arg in argv:
        path: Path = Path(arg)
        notes: list[Note] = load_note_csv(path=path)
        faults: list[PieceFault] = check_piece(notes=notes, metre=(4, 4))
        # check_piece no longer logs; a display site reports the final list itself.
        report_faults(faults=faults, metre=(4, 4), layout=voice_layout.from_present(indices={n.voice for n in notes}))
        _logger.info("%s: %d hard fault(s)", path.name, len(faults))
        total += len(faults)
    return total


if __name__ == "__main__":
    sys.exit(main(argv=sys.argv[1:]))
