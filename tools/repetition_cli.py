"""Pre-audition repetition gate: warn when a piece collapses into a literal
loop (operator ruling 2026-07-04).

Run it on a rendered piece (or a folder of them) before auditioning. Accepts a
.note or a .mid (the render-to-Downloads hook, `warn_repetition`, gates the .mid
it just wrote):

    python tools/repetition_cli.py D:/Downloads/full_prelude_suspend_C.mid
    python tools/repetition_cli.py D:/Downloads/full_prelude_suspend_C.note
    python tools/repetition_cli.py D:/Downloads            # every .note in the dir

Prints one WARNING line per looping span. Exit code is the number of files that
warned (0 = all clear), so it drops into a pre-audition step. This is a
diagnostic, not a hard gate -- it informs the ear, it does not block.
"""

import logging
import sys
from csv import DictReader
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from common.domain import Note                                   # noqa: E402
from checker.repetition import RepetitionWarning, find_loops_in_notes  # noqa: E402

_logger: logging.Logger = logging.getLogger("repetition_cli")
_DEFAULT_METRE: tuple[int, int] = (4, 4)


def _parse_duration(raw: str) -> Fraction:
    """Durations are fractions ('1/16') in MIDI-derived dumps, decimals
    ('0.0625') in corpus dumps. Fraction parses both exactly."""
    return Fraction(raw)


def load_note(path: Path) -> tuple[list[Note], tuple[int, int]]:
    """Load a .note file to (notes, metre), tolerant of both header dialects:
    `midi`/`pitch` (corpus) and `midinote`/`notename` (MIDI-derived), and of a
    `## key value` metadata block that carries the metre (absent in MIDI dumps,
    where 4/4 was assumed at conversion)."""
    text: str = path.read_text(encoding="utf-8")
    metre: tuple[int, int] = _read_metre(text=text)
    body: list[str] = [ln for ln in text.splitlines() if ln and not ln.startswith("##")]
    assert body, f"repetition_cli: no CSV rows in {path}"
    rows: list[dict[str, str]] = list(DictReader(body))
    assert rows, f"repetition_cli: empty note table in {path}"
    midi_col: str = "midi" if "midi" in rows[0] else "midinote"
    assert midi_col in rows[0], (
        f"repetition_cli: {path} header has neither 'midi' nor 'midinote'"
    )
    notes: list[Note] = [
        Note(
            pitch=int(row[midi_col]),
            onset=Fraction(row["offset"]),
            duration=_parse_duration(row["duration"]),
            voice=int(row["track"]),
            degree=1,
        )
        for row in rows
    ]
    return notes, metre


def _read_metre(text: str) -> tuple[int, int]:
    """Metre from the `## timenum` / `## timeden` header, else the 4/4 default
    (MIDI-derived dumps carry no header and were converted as 4/4)."""
    num: int | None = None
    den: int | None = None
    for line in text.splitlines():
        if line.startswith("## timenum "):
            num = _as_positive_int(line.split()[-1])
        elif line.startswith("## timeden "):
            den = _as_positive_int(line.split()[-1])
    if num is None or den is None:
        return _DEFAULT_METRE
    return (num, den)


def _as_positive_int(token: str) -> int | None:
    """A positive int, or None -- corpus metadata may be absent ('missing')."""
    if not token.isdigit():
        return None
    value: int = int(token)
    return value if value > 0 else None


def load_midi(path: Path) -> tuple[list[Note], tuple[int, int]]:
    """Load a rendered .mid to (notes, metre) for the pre-audition gate, so a
    render step can gate exactly the bytes it just wrote. Durations are kept in
    raw ticks (as exact Fractions of a whole note, 4/4 as the render assumes) --
    no quantisation is needed to detect a literal loop, whose copies carry
    identical ticks. `mido` is imported lazily so a .note-only run needs it not."""
    from mido import MidiFile

    mid: MidiFile = MidiFile(str(path))
    ticks_per_whole: int = mid.ticks_per_beat * _DEFAULT_METRE[0]
    assert ticks_per_whole > 0, f"repetition_cli: bad ticks_per_beat in {path}"
    notes: list[Note] = []
    for track_index, track in enumerate(mid.tracks):
        now: int = 0
        onset_of: dict[int, int] = {}
        for msg in track:
            now += msg.time
            if msg.type == "note_on" and msg.velocity > 0:
                onset_of[msg.note] = now
                continue
            if msg.type == "note_off" or (msg.type == "note_on" and msg.velocity == 0):
                start: int | None = onset_of.pop(msg.note, None)
                if start is None or now <= start:
                    continue
                notes.append(Note(
                    pitch=msg.note,
                    onset=Fraction(start, ticks_per_whole),
                    duration=Fraction(now - start, ticks_per_whole),
                    voice=track_index,
                    degree=1,
                ))
    return notes, _DEFAULT_METRE


def check_file(path: Path) -> list[RepetitionWarning]:
    if path.suffix.lower() in (".mid", ".midi"):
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
