"""Reading a staged PRE-REGISTRATION: the S0 tools' predicted bands and quoted design values, as DATA.

The operator's 2026-09-18 ruling -- *"this must be yaml data, not code"* -- was implemented for which
movements a measurement reads (`data/selection/`). This module is the other half: a design PREDICTION is
data too, so editing `prelude_voices.md` sec 10 S0's bands is no longer a code change.

ONE file per staged topic, `data/mined/nvoice/<topic>/preregistration.yaml`, following the pattern
`tools/mine_quote_class.py` set: the registration is authored beside the result it governs, and the tool
REFUSES one it does not implement rather than improvising a default. Each file is the COMPLETE
registration of one run, so a value two runs share is stated in both -- each run reads only its own.

WHAT STAYS CODE, and why this is not half a job. A pre-registration holds the design's CHOICES: the
predicted bands, and the values the design quotes with no band. It does not hold the RULES THE CODE
EXECUTES -- the class tokens the staged tables are keyed by, the backoff multiple, the verdict rule, the
device list -- because every reader switches on those and a YAML re-spelling could only drift
(`nvoice_rank`'s own statement of the same boundary). `mine_quote_class` draws the line in the same
place: its `IMPLEMENTED` table is code and its registered choices are the file.

EXTERNAL DATA, SO EVERY READ THROWS. A missing file, an empty one, an unknown key, a missing key, a
wrong type or a schema this tool does not implement stops the run and names the fix. There is no
default: a registration that cannot be read is a registration that was not honoured.
"""
from __future__ import annotations

from pathlib import Path
from typing import Mapping, Sequence

import yaml

REGISTRATION_FILE = "preregistration.yaml"
SCHEMA_KEY = "schema"
VERSION_KEY = "version"


def read(directory: Path, *, schema: str, version: int, keys: Sequence[str],
         file_name: str = REGISTRATION_FILE) -> dict[str, object]:
    """The registration in `<directory>/<file_name>`, key-checked against `keys` (which must include
    `schema` and `version`). Refuses a schema or version this caller does not implement."""
    path = directory / file_name
    assert path.is_file(), (
        f"{path}: no pre-registration. The predicted bands are DATA (finding #0524); write the file, "
        f"never re-inline the table the tool used to carry")
    text = path.read_text(encoding="utf-8")
    assert text.strip(), f"{path}: the pre-registration is empty"
    raw = yaml.safe_load(text)
    body = exact(raw, keys, where=str(path))
    got_schema, got_version = body[SCHEMA_KEY], body[VERSION_KEY]
    assert got_schema == schema and got_version == version, (
        f"{path}: registration is {got_schema!r} v{got_version!r}; this tool implements {schema!r} "
        f"v{version}. Never run a registration the code does not implement -- stop and report")
    return body


def exact(raw: object, keys: Sequence[str], *, where: str) -> dict[str, object]:
    """`raw` as a mapping whose keys are EXACTLY `keys`. Both directions: a missing key is an
    unhonoured registration, an unknown one is a registration nothing reads."""
    assert isinstance(raw, dict), f"{where}: expected a mapping, got {type(raw).__name__}"
    missing = sorted(set(keys) - set(raw))
    unknown = sorted(set(raw) - set(keys))
    assert not missing and not unknown, (
        f"{where}: missing keys {missing}, unknown keys {unknown}. A registration is read whole; add the "
        f"key the code reads, or the code that reads the key")
    return dict(raw)


def rows(body: Mapping[str, object], key: str, *, keys: Sequence[str], where: str) -> list[dict[str, object]]:
    """An ORDERED block: a list of mappings, each key-checked. A list, not a mapping, wherever the staged
    row order is the file's order."""
    got = body[key]
    assert isinstance(got, list), f"{where}: `{key}` must be a list of rows, got {type(got).__name__}"
    return [exact(row, keys, where=f"{where}: {key}[{i}]") for i, row in enumerate(got)]


def mapping(body: Mapping[str, object], key: str, *, where: str) -> dict[str, object]:
    """A non-empty mapping block. Empty is refused: a registration states its bands, or has no such block."""
    got = body[key]
    assert isinstance(got, dict) and got, f"{where}: `{key}` must be a non-empty mapping, got {got!r}"
    return dict(got)


def strings(body: Mapping[str, object], key: str, *, where: str) -> dict[str, str]:
    """A block of quoted design values: every value a string, because a design citation is quoted text
    (`.09/.32/.65, 5.38`) and never a number this tool could compare."""
    got = body[key]
    assert isinstance(got, dict), f"{where}: `{key}` must be a mapping, got {type(got).__name__}"
    wrong = sorted(k for k, v in got.items() if not isinstance(v, str))
    assert not wrong, f"{where}: `{key}` values {wrong} are not text; a quoted design value is written as the design writes it"
    return dict(got)


def number(body: Mapping[str, object], key: str, *, where: str) -> float:
    got = body[key]
    assert isinstance(got, (int, float)) and not isinstance(got, bool), (
        f"{where}: `{key}` must be a number, got {got!r}")
    return float(got)


def bound(row: Mapping[str, object], key: str, *, where: str) -> float | None:
    """One side of a band. `null` is the ONE-SIDED band the design writes (`<= .02`), never a missing value."""
    got = row[key]
    assert got is None or (isinstance(got, (int, float)) and not isinstance(got, bool)), (
        f"{where}: `{key}` must be a number or null (a one-sided band), got {got!r}")
    return None if got is None else float(got)


def text(row: Mapping[str, object], key: str, *, where: str) -> str:
    got = row[key]
    assert isinstance(got, str) and got, f"{where}: `{key}` must be non-empty text, got {got!r}"
    return got


def one_of(row: Mapping[str, object], key: str, *, allowed: Sequence[str], where: str) -> str:
    """A token the CODE switches on, named by the registration: it must be one the code implements."""
    got = text(row, key, where=where)
    assert got in allowed, f"{where}: `{key}` is {got!r}; this tool implements {sorted(allowed)}"
    return got
