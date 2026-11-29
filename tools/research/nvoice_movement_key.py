"""A movement addressed by CATALOGUE, and its resolution to a live corpus id.

`canonical.db` was rebuilt for the cello split (#0461) and every movement id above about 375
moved (#0484), so an id pins different music after the next build. Every N-voice population,
artefact and provenance record therefore addresses a movement as `[catalog, number, ordinal]`
and resolves it against the corpus in front of it, at read time.

Split out of `nvoice_corpus` so `nvoice_population_load` can build keys without importing the
reader that consumes them (M008, and the import cycle it would otherwise take).
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from typing import Sequence

BWV = "BWV"
_RESOLVE_SQL = "SELECT ID FROM vMovement WHERE catalog = ? AND catalog_number = ? AND ordinal = ?"
_KEY_SQL = "SELECT catalog, catalog_number, ordinal FROM vMovement WHERE ID = ?"


@dataclass(frozen=True, order=True)
class MovementKey:
    """A movement addressed by catalogue: survives a rebuild, unlike a movement id."""
    catalog: str
    number: str
    ordinal: int

    def __post_init__(self) -> None:
        assert isinstance(self.catalog, str) and self.catalog, f"MovementKey catalog must be a non-empty str: {self!r}"
        assert isinstance(self.number, str) and self.number, f"MovementKey number must be a non-empty str: {self!r}"
        assert isinstance(self.ordinal, int) and not isinstance(self.ordinal, bool) and self.ordinal >= 1, (
            f"MovementKey ordinal must be an int >= 1 (1 = first movement of the work): {self!r}")

    @property
    def label(self) -> str:
        return f"{self.catalog} {self.number}.{self.ordinal}"

    def as_triple(self) -> list[object]:
        return [self.catalog, self.number, self.ordinal]


def key_from_triple(raw: object, *, source: str) -> MovementKey:
    """Read a (catalog, number, ordinal) triple back off an artefact. External data: every field checked."""
    assert isinstance(raw, (list, tuple)) and len(raw) == 3, (
        f"{source}: a movement triple is [catalog, number, ordinal], got {raw!r}")
    catalog, number, ordinal = raw
    assert isinstance(catalog, str) and isinstance(number, str), (
        f"{source}: catalog and number are strings (BWV numbers carry letters, e.g. '846a'), got {raw!r}")
    assert isinstance(ordinal, int) and not isinstance(ordinal, bool), (
        f"{source}: the ordinal is an int (position of the movement in its work), got {raw!r}")
    return MovementKey(catalog, number, ordinal)


def bwv_keys(spec: str) -> tuple[MovementKey, ...]:
    """'846.1 861.1' -> BWV keys. Each token is <number>.<ordinal>; nothing else is accepted."""
    tokens = spec.split()
    assert tokens, "bwv_keys: empty specification"
    bad = [t for t in tokens if t.count(".") != 1 or not t.split(".")[1].isdigit() or not t.split(".")[0]]
    assert not bad, f"bwv_keys: tokens must read <number>.<ordinal> (e.g. 846.1), got {bad}"
    keys = tuple(MovementKey(BWV, t.split(".")[0], int(t.split(".")[1])) for t in tokens)
    assert len(set(keys)) == len(keys), f"bwv_keys: duplicate member in {spec!r}"
    return keys


def keys_from_triples(raw: object, *, source: str) -> tuple[MovementKey, ...]:
    """A list of triples off a data file, checked and de-duplicated by refusal."""
    assert isinstance(raw, list) and raw, f"{source}: expected a non-empty list of movement triples, got {raw!r}"
    keys = tuple(key_from_triple(t, source=f"{source}[{i}]") for i, t in enumerate(raw))
    assert len(set(keys)) == len(keys), f"{source}: duplicate member in {[k.label for k in keys]}"
    return keys


def resolve(conn: sqlite3.Connection, keys: Sequence[MovementKey]) -> dict[MovementKey, int]:
    """Triples -> live (preferred) movement ids. A triple that no longer resolves, or resolves twice, throws."""
    assert len(set(keys)) == len(keys), f"resolve: duplicate keys {[k.label for k in keys]}"
    found = {k: [int(r[0]) for r in conn.execute(_RESOLVE_SQL, (k.catalog, k.number, k.ordinal))] for k in keys}
    missing = [k.label for k, ids in found.items() if not ids]
    assert not missing, (
        f"resolve: {missing} name no preferred movement in this corpus. The catalogue or the build moved "
        f"them; re-derive the population (tools/research/nvoice_corpus.py), never repoint an id")
    ambiguous = {k.label: ids for k, ids in found.items() if len(ids) > 1}
    assert not ambiguous, f"resolve: {ambiguous} name more than one preferred movement; the corpus is inconsistent"
    return {k: ids[0] for k, ids in found.items()}


def key_of(conn: sqlite3.Connection, movement_id: int) -> MovementKey:
    row = conn.execute(_KEY_SQL, (movement_id,)).fetchone()
    assert row is not None, f"key_of: movement {movement_id} is not a preferred movement of this corpus"
    return MovementKey(str(row[0]), str(row[1]), int(row[2]))
