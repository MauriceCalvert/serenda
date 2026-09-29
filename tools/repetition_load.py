"""File adapters for the repetition gate: a .note or a .mid -> (notes, metre).

Split from repetition_cli.py (finding #0216, M008): the CLI keeps the gate run
and its reporting, the two format readers -- and the header dialects each has to
tolerate -- live here. Behaviour-preserving: the CLI imports these unchanged.

Imported by repetition_cli.py as a flat sibling: a script's own directory is
sys.path[0], so `import repetition_load` needs no path setup. The engine import
below resolves from the checkout's editable install (pyproject.toml).
"""

from csv import DictReader
from fractions import Fraction
from pathlib import Path

from common.domain import Note

# What a dump without a metre header was converted as, so what it must be read
# back as. Shared by both readers, hence module scope rather than per-function.
DEFAULT_METRE: tuple[int, int] = (4, 4)


def _parse_duration(raw: str) -> Fraction:
    """Durations are fractions ('1/16') in MIDI-derived dumps, decimals
    ('0.0625') in corpus dumps. Fraction parses both exactly."""
    return Fraction(raw)


def _as_positive_int(token: str) -> int | None:
    """A positive int, or None -- corpus metadata may be absent ('missing')."""
    if not token.isdigit():
        return None
    value: int = int(token)
    return value if value > 0 else None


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
        return DEFAULT_METRE
    return (num, den)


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


def load_midi(path: Path) -> tuple[list[Note], tuple[int, int]]:
    """Load a rendered .mid to (notes, metre) for the pre-audition gate, so a
    render step can gate exactly the bytes it just wrote. Durations are kept in
    raw ticks (as exact Fractions of a whole note, 4/4 as the render assumes) --
    no quantisation is needed to detect a literal loop, whose copies carry
    identical ticks. `mido` is imported lazily so a .note-only run needs it not.
    A keyswitch arm (the writer's reserved velocity, `midi.midi_played`) selects a
    sample and never sounds, so it is not read as a note."""
    from mido import MidiFile

    from midi.midi_played import is_played_note_on

    mid: MidiFile = MidiFile(str(path))
    ticks_per_whole: int = mid.ticks_per_beat * DEFAULT_METRE[0]
    assert ticks_per_whole > 0, f"repetition_cli: bad ticks_per_beat in {path}"
    notes: list[Note] = []
    for track_index, track in enumerate(mid.tracks):
        now: int = 0
        onset_of: dict[int, int] = {}
        for msg in track:
            now += msg.time
            if is_played_note_on(msg):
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
    return notes, DEFAULT_METRE
