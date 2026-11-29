"""Pre-audition repetition gate: warn when a piece collapses into a literal
loop (operator ruling 2026-07-04).

Run it on a rendered piece (or a folder of them) before auditioning. Accepts a
.note or a .mid (the render-to-Downloads hook, `warn_repetition`, gates the .mid
it just wrote):

    python tools/research/repetition_cli.py D:/Downloads/full_prelude_suspend_C.mid
    python tools/research/repetition_cli.py D:/Downloads/full_prelude_suspend_C.note
    python tools/research/repetition_cli.py D:/Downloads            # every .note in the dir

Prints one WARNING line per looping span. Exit code is the number of files that
warned (0 = all clear), so it drops into a pre-audition step. This is a
diagnostic, not a hard gate -- it informs the ear, it does not block.

It applies no P1 (the open-string pedal exemption, `checker.repetition_pedal`): a
.note or .mid names no instrument, so no open string is known, and a bowed
bariolage over an open-string pedal is reported here although `check_piece`
spares it in an unaccompanied bowed line.

The two file readers live in repetition_load.py, imported as a flat sibling (a
script's own directory is sys.path[0], so no path setup is needed).
"""

import logging
import sys
from pathlib import Path

from checker.repetition import RepetitionWarning, find_loops_in_notes

from repetition_load import load_midi, load_note

_logger: logging.Logger = logging.getLogger("repetition_cli")
_MIDI_SUFFIXES: tuple[str, ...] = (".mid", ".midi")


def check_file(path: Path) -> list[RepetitionWarning]:
    if path.suffix.lower() in _MIDI_SUFFIXES:
        notes, metre = load_midi(path=path)
    else:
        notes, metre = load_note(path=path)
    return find_loops_in_notes(notes=notes, metre=metre)


def warn_repetition(path: Path) -> list[RepetitionWarning]:
    """Run the gate on one rendered piece and log a WARNING per looping span.
    The hook a render-to-Downloads step calls to gate the file it just wrote."""
    warnings: list[RepetitionWarning] = check_file(path=path)
    for w in warnings:
        _logger.warning("WARNING %s: %s", path.name, w.detail)
    return warnings


def _targets(argv: list[str]) -> list[Path]:
    paths: list[Path] = []
    for arg in argv:
        p: Path = Path(arg)
        if p.is_dir():
            paths.extend(sorted(p.glob("*.note")))
            continue
        paths.append(p)
    return paths


def main(argv: list[str]) -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    assert argv, "usage: repetition_cli.py <file.note | dir> [...]"
    targets: list[Path] = _targets(argv=argv)
    assert targets, "repetition_cli: no .note files found"
    flagged: int = 0
    for path in targets:
        if warn_repetition(path=path):
            flagged += 1
    _logger.info(
        "repetition gate: %d/%d file(s) warned (0 = all clear)",
        flagged, len(targets),
    )
    return flagged


if __name__ == "__main__":
    sys.exit(main(argv=sys.argv[1:]))
