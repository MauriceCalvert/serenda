"""`data/selection/part_map.yaml` -> `PartMapEntry` per movement, exact keys, every refusal naming the entry.

The file is the REVIEWED part map (`nvoice_part_map`): the proposer writes a draft under
`data/mined/nvoice/parts_census/`, a reviewer edits it into this file, and the census reads only this.
"""
from __future__ import annotations

from pathlib import Path
from typing import Mapping

import nvoice_data_read as rd
from nvoice_part_map import DROP_KINDS, REVIEWS, DroppedActuator, MappedPart, PartMapEntry
from nvoice_parts_address import PartsAddress, address_from

SCHEMA = "nvoice_part_map/1"
PART_MAP_FILE = rd.SELECTION_DIR / "part_map.yaml"
_PART_KEYS = frozenset({"name", "actuator", "body", "division", "instrument", "aux"})
_DROP_KEYS = frozenset({"actuator", "kind", "of", "evidence"})
_ENTRY_KEYS = frozenset({"address", "formation", "review", "parts", "dropped", "refused", "flags", "note"})


def _part(raw: object, source: str) -> MappedPart:
    b = rd.exact(raw, _PART_KEYS, source=source)
    assert isinstance(b["aux"], bool), f"{source}.aux: true or false"
    return MappedPart(rd.text(b["name"], source=f"{source}.name"), rd.counting(b["actuator"], source=f"{source}.actuator"),
                      rd.text(b["body"], source=f"{source}.body"), str(b["division"] or ""), str(b["instrument"] or ""),
                      b["aux"])


def _dropped(raw: object, source: str) -> DroppedActuator:
    b = rd.exact(raw, _DROP_KEYS, source=source)
    return DroppedActuator(rd.counting(b["actuator"], source=f"{source}.actuator"),
                           rd.one_of(b["kind"], DROP_KINDS, source=f"{source}.kind"), str(b["of"] or ""),
                           str(b["evidence"] or ""))


def entry_from(raw: object, source: str) -> PartMapEntry:
    b = rd.exact(raw, _ENTRY_KEYS, source=source)
    parts, dropped, flags = b["parts"] or [], b["dropped"] or [], b["flags"] or []
    assert isinstance(parts, list) and isinstance(dropped, list) and isinstance(flags, list), (
        f"{source}: parts, dropped and flags are lists")
    return PartMapEntry(address_from(b["address"], source=f"{source}.address"),
                        rd.text(b["formation"], source=f"{source}.formation"),
                        rd.one_of(b["review"], REVIEWS, source=f"{source}.review"),
                        tuple(_part(p, f"{source}.parts[{i}]") for i, p in enumerate(parts)),
                        tuple(_dropped(d, f"{source}.dropped[{i}]") for i, d in enumerate(dropped)),
                        str(b["refused"] or ""), tuple(str(f) for f in flags), str(b["note"] or ""))


def load_part_map(path: Path = PART_MAP_FILE) -> Mapping[PartsAddress, PartMapEntry]:
    data = rd.read_yaml(path, schema=SCHEMA)
    rd.exact(data, frozenset({"schema", "movements"}), source=str(path))
    rows = data["movements"]
    assert isinstance(rows, list) and rows, f"{path}: movements is a non-empty list"
    entries = [entry_from(r, f"{path}: movements[{i}]") for i, r in enumerate(rows)]
    by_address = {e.address: e for e in entries}
    assert len(by_address) == len(entries), f"{path}: a movement is mapped twice"
    return by_address
