"""The `.note` serialisation format: header lines + the note-per-row CSV.

Split out of `build_samples` (M008) at its natural seam -- this half is PURE. It turns
already-loaded rows into text and touches no database, so the format is testable without
a corpus and cannot drift with how the notes were queried.

A `.note` file is a piece as legible text: `## key value` header lines carrying the vPiece
metadata, then one row per note (offset/duration in whole notes, bar, beat, pitch). The
reader's guide is `corpus/samples/README.md`; `analysis/io/corpus_reader.note_text` mirrors this
serialisation for the analysis side (converging the two is DRY debt in workflow/todo.md).
"""
import re
from fractions import Fraction
from pathlib import Path

from common.constants import PITCH_CLASS_NAMES

# vPiece columns emitted as ## header lines, in the order the operator asked for.
META_FIELDS = ("Notes", "Polyphony", "InferPitch", "InferMode",
               "TimeNum", "TimeDen", "Tempo", "Tracks", "NumInstruments", "Instruments")
HEADER = "offset,midi,duration,track,length,bar,beat,pitch,lyric"
_STEM_CAP = 60          # keep a generated filename inside every filesystem's path budget


def pitch_name(midi: int) -> str:
    """MIDI number -> scientific pitch name in the internal sharp default (C#, never Db)."""
    return f"{PITCH_CLASS_NAMES[midi % 12]}{midi // 12 - 1}"


def safe_stem(piece_id: int, source_file: str) -> str:
    """`<id>_<slug>` filename stem: the source's basename reduced to alphanumerics, so the
    name is stable per piece and safe on any filesystem."""
    stem = Path(source_file.replace("\\", "/")).stem
    slug = re.sub(r"[^A-Za-z0-9]+", "_", stem).strip("_")[:_STEM_CAP]
    return f"{piece_id}_{slug}" if slug else str(piece_id)


def header_lines(row) -> list[str]:
    """The `## key value` header block for a piece, from its vPiece row."""
    lines = [f"## sourceFile {row['sourceFile']}"]
    lines.extend(f"## {field.lower()} {row[field]}" for field in META_FIELDS)
    return lines


def _time(value: Fraction | float) -> str:
    """A time in whole notes as written: an EXACT value (a Fraction, the canonical reader's) in lowest terms
    ('3', '1711/480'), so a reader's `Fraction(text)` gets back the very position the corpus holds; a legacy float
    as its decimal (`:g`). `:g` keeps six significant digits, so it cannot carry an exact position -- a canonical
    offset written so (3.56458 for 1711/480) fell off the engine's tick grid when read back."""
    if isinstance(value, Fraction):
        return str(value)
    assert isinstance(value, float), f"a .note time is a Fraction or a float, got {type(value).__name__} {value!r}"
    return f"{value:g}"


def data_lines(notes: list) -> list[str]:
    """One CSV row per note: (offset, duration, track, bar, beat, midi) -> the .note row."""
    return [
        f"{_time(offset)},{midi},{_time(duration)},{track},,{bar},{beat:g},{pitch_name(midi)},"
        for offset, duration, track, bar, beat, midi in notes
    ]
