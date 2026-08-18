"""Parse a .note text file (subject_mining).

The .note format (corpus/samples/README.md) is a `## key value` metadata header then a
note-per-row CSV. This is the mined-generator's read side; musical analysis is
always on the .note, never the corpus DB.
"""

from pathlib import Path


def parse_note(path: Path) -> tuple[dict[str, str], list[dict[str, str]]]:
    """Return (header, rows) from a .note file: the `## key value` header as a
    dict and each CSV data row as a column->value dict."""
    header: dict[str, str] = {}
    rows: list[dict[str, str]] = []
    columns: list[str] | None = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line: str = raw.strip()
        if not line:
            continue
        if line.startswith("##"):
            parts: list[str] = line[2:].strip().split(" ", 1)
            header[parts[0]] = parts[1] if len(parts) > 1 else ""
        elif columns is None:
            columns = line.split(",")
        else:
            rows.append(dict(zip(columns, line.split(","))))
    return header, rows


def header_int(header: dict[str, str], key: str, default: int) -> int:
    """A header integer, treating '' / 'missing' (the vPiece COALESCE sentinel)
    as absent -> *default*."""
    value: str | None = header.get(key)
    if value in (None, "", "missing"):
        return default
    return int(value)
