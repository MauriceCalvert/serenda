"""Where a parts-census movement lives: a canonical catalogue triple, or one file of a legacy DB.

Canonical movements are addressed by CATALOGUE, never by id (`nvoice_movement_key`: every id above
about 375 moved in the #0461 rebuild). A legacy DB is frozen and per composer, and it has no
catalogue: a legacy piece is addressed by its `tPiece.file`, which names the music, never by its
autoincrement id.

A legacy DB name is a NAME, not a path: separators and dot names are refused explicitly, because
`os.sep` alone is the backslash on Windows and a forward-slashed `../` would escape the corpus folder
(CLAUDE.md, Coding).
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from nvoice_movement_key import MovementKey, key_from_triple

CANONICAL_DB = "canonical"
_SEPARATORS = ("/", "\\")
_NOT_NAMES = (".", "..")


def assert_db_name(db: str, *, source: str) -> None:
    """A corpus DB stem: a flat name, never a path."""
    assert isinstance(db, str) and db, f"{source}: a corpus DB needs a name, got {db!r}"
    assert not any(s in db for s in _SEPARATORS), f"{source}: {db!r} is a path, not a DB name"
    assert db not in _NOT_NAMES, f"{source}: {db!r} names a folder, not a DB"


@dataclass(frozen=True, order=True)
class PartsAddress:
    """One movement of the census: `db` is `canonical` (with `key`) or a legacy DB stem (with `file`)."""
    db: str
    key: MovementKey | None
    file: str

    def __post_init__(self) -> None:
        assert_db_name(self.db, source="PartsAddress")
        canonical = self.db == CANONICAL_DB
        assert canonical == (self.key is not None), f"a canonical address carries a catalogue key, a legacy one none: {self!r}"
        assert canonical != bool(self.file), f"a legacy address carries its tPiece.file, a canonical one none: {self!r}"

    @property
    def is_canonical(self) -> bool:
        return self.db == CANONICAL_DB

    @property
    def label(self) -> str:
        return self.key.label if self.key is not None else f"{self.db}: {self.file}"

    def db_path(self, corpus_root: Path) -> Path:
        return corpus_root / f"{self.db}.db"

    def as_record(self) -> dict[str, object]:
        return {CANONICAL_DB: self.key.as_triple()} if self.key is not None else {"legacy": [self.db, self.file]}


def address_from(raw: object, *, source: str) -> PartsAddress:
    """`{canonical: [BWV, '1039', 1]}` or `{legacy: [corelli, '<tPiece.file>']}`; nothing else."""
    assert isinstance(raw, dict) and len(raw) == 1, (
        f"{source}: an address is ONE of {{canonical: [catalog, number, ordinal]}} or {{legacy: [db, file]}}, got {raw!r}")
    kind, value = next(iter(raw.items()))
    assert kind in (CANONICAL_DB, "legacy"), f"{source}: address kind {kind!r} is neither canonical nor legacy"
    if kind == CANONICAL_DB:
        return PartsAddress(CANONICAL_DB, key_from_triple(value, source=source), "")
    assert isinstance(value, list) and len(value) == 2 and all(isinstance(v, str) and v for v in value), (
        f"{source}: a legacy address is [db, file] (two non-empty strings), got {value!r}")
    assert value[0] != CANONICAL_DB, f"{source}: {value[0]!r} is the canonical corpus; address it by catalogue"
    return PartsAddress(value[0], None, value[1])
