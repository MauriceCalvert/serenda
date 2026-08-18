"""Read a `.note` file into the harness's `Piece`/`Row` -- the COMPOSED-OUTPUT path.

`corpus_reader` and `canonical_reader` read the two corpus schemas. This reads a `.note`
text file, so every digest in the harness can be pointed at what the composer just
emitted rather than only at Bach. That is the acceptance question the rate-band digest
exists to ask: are OUR slow bands flat while our note band is busy? (#0207.)

Both dialects, distinguished by whether a `## key value` header is present:

  samples     `## sourceFile ...` + `## timenum` / `## timeden`, columns
              offset,midi,duration,track,length,bar,beat,pitch,lyric
  engine      no header at all, columns offset,midi,duration,track,bar,beat,pitch

The metre comes from the first source that has it: the caller's explicit `metre`, then
the header, then `note_metre.recover` off the bar/beat columns. Whichever supplied it,
it is VERIFIED against every row before the piece is returned -- so a caller who passes
the wrong metre is told, rather than silently analysing mis-barred music.

DRY debt, filed rather than hidden: this is the FOURTH `.note` parser in the tree
(`corpus/pipeline/notesload._parse_note`, `subject_mining/note_parse.parse_note`, which
`checker/note_stream_reader` uses, and this). The harness already owns the `.note`
WRITER (`corpus_reader.note_text`), so the parser belongs beside it and the other three
should converge here. Importing one of the existing parsers instead would make the
UPSTREAM harness depend on downstream engine code, which A009 exists to prevent.
"""
from __future__ import annotations

import os
from fractions import Fraction

from analysis.io.corpus_reader import Piece, Row, pitch_name
from analysis.io.note_metre import Mark, Metre, recover, verify

_REQUIRED = ("offset", "midi", "duration", "track", "bar", "beat")


def parse_text(text: str) -> tuple[dict[str, str], list[dict[str, str]]]:
    """(header, rows) from `.note` text: `## key value` lines, then a CSV table."""
    header: dict[str, str] = {}
    rows: list[dict[str, str]] = []
    columns: list[str] | None = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("##"):
            parts = line[2:].strip().split(" ", 1)
            header[parts[0]] = parts[1] if len(parts) > 1 else ""
        elif columns is None:
            columns = line.split(",")
        else:
            rows.append(dict(zip(columns, line.split(","))))
    return header, rows


def _header_metre(header: dict[str, str]) -> Metre | None:
    """The metre the header states, or None where it states none or states it empty."""
    num, den = header.get("timenum", ""), header.get("timeden", "")
    if not (num.isdigit() and den.isdigit() and int(num) > 0 and int(den) > 0):
        return None
    return Metre(num=int(num), den=int(den))


def _marks(rows: list[dict[str, str]]) -> list[Mark]:
    """(offset, bar, beat) per row. Offsets are exact Fractions of the written text."""
    return [(Fraction(r["offset"]), int(r["bar"]), float(r["beat"])) for r in rows]


def load_note(path: str, *, metre: tuple[int, int] | None = None) -> Piece:
    """One `.note` file as a `Piece`, its metre resolved and then verified."""
    assert os.path.isfile(path), f"load_note: {path!r} is not a file -- pass a .note path"
    with open(path, encoding="utf-8-sig") as handle:
        header, rows = parse_text(handle.read())
    assert rows, f"load_note: {path!r} holds no note rows -- regenerate it"
    missing = [c for c in _REQUIRED if c not in rows[0]]
    assert not missing, (
        f"load_note: {path!r} lacks columns {missing}; expected a .note CSV per "
        f"corpus/samples/README.md (samples dialect) or the engine's headerless dialect.")
    marks = _marks(rows)
    chosen = (Metre(num=metre[0], den=metre[1]) if metre is not None
              else _header_metre(header) or recover(marks))
    verify(marks, chosen)
    return Piece(piece_id=0, header=_piece_header(header, path, chosen, len(rows)),
                 rows=[_row(r) for r in rows])


def _row(raw: dict[str, str]) -> Row:
    midi = int(raw["midi"])
    return Row(offset=float(Fraction(raw["offset"])), midi=midi,
               duration=float(Fraction(raw["duration"])), track=str(raw["track"]),
               bar=int(raw["bar"]), beat=float(raw["beat"]), pitch=pitch_name(midi))


def _piece_header(header: dict[str, str], path: str, metre: Metre,
                  notes: int) -> dict[str, str]:
    """The harness header, with the RESOLVED metre overriding whatever the file said."""
    out = {k.lower(): v for k, v in header.items()}
    out.update({"sourcefile": out.get("sourcefile", "") or path,
                "movementtitle": os.path.basename(path), "notes": str(notes),
                "timenum": str(metre.num), "timeden": str(metre.den)})
    return out
