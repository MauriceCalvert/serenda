"""`data/selection/formations.yaml` -> `Formations`: exact keys, every refusal naming the file and the key.

External data is faulty until proven otherwise (CLAUDE.md, Coding): an unknown key is refused as loudly
as a missing one (`nvoice_data_read.exact`), an instrument must name a file in `data/instruments/` (and
an actuator that file declares), and a member names movements by catalogue, by legacy file or by a
pinned population -- never by id and never by an instrument row.

The census's thresholds come from TWO files since the parts core's K9d: the fusion and collision DEFINITIONS
(`coincidence_tolerance`, `doubling_pc_share`, `proximity_semitones`, the three `fused_*` shares and
`sustained_fusion_bars`) from the production `data/formations/_pair_relations.yaml`, read through its src loader
(`common.pair_relations_load`) so the census and the checker's part kinds read one copy; every other threshold from
this file's `census:` block, which may not restate a moved key (an unknown key there is refused).
"""
from __future__ import annotations

from dataclasses import fields
from pathlib import Path

import nvoice_data_read as rd
from common.constants_cadence import INSTRUMENTS_DIR
from common.pair_relations_load import PairRelations, load_pair_relations
from nvoice_formation import (BINDS, TOPOLOGIES, CensusParams, FormationClass, FormationMember, Formations,
                              PartTemplate)
from nvoice_movement_key import MovementKey
from nvoice_parts_address import CANONICAL_DB, PartsAddress, assert_db_name
from nvoice_settings import population
from playability.playability_schema_loader import load_instrument_data

SCHEMA = "nvoice_formations/1"
FORMATIONS_FILE = rd.SELECTION_DIR / "formations.yaml"
_INT_PARAMS = frozenset(f.name for f in fields(CensusParams) if f.type in ("int", int))
# The CensusParams fields the pair relations own (moved at K9d): read from its loader, never from `census:`.
_MOVED = frozenset(f.name for f in fields(CensusParams)) & frozenset(f.name for f in fields(PairRelations))
assert all(str(f.type) == next(g.type.__name__ for g in fields(PairRelations) if g.name == f.name)
           for f in fields(CensusParams) if f.name in _MOVED), (
    "CensusParams and common.pair_relations_load.PairRelations type a moved key differently; the census's echo would "
    "change its bytes -- give the two dataclasses one type per key")


def _params(raw: object, source: str) -> CensusParams:
    keys = frozenset(f.name for f in fields(CensusParams)) - _MOVED
    block = rd.exact(raw, keys, source=source)
    relations = load_pair_relations()
    return CensusParams(**{k: (rd.counting(v, source=f"{source}.{k}") if k in _INT_PARAMS
                              else rd.number(v, source=f"{source}.{k}")) for k, v in block.items()},
                        **{k: getattr(relations, k) for k in _MOVED})


def _template(raw: object, source: str) -> tuple[PartTemplate, ...]:
    assert isinstance(raw, list) and raw, f"{source}: a template is a non-empty list of parts"
    out = []
    for i, p in enumerate(raw):
        where = f"{source}[{i}]"
        block = rd.exact(p, frozenset({"name", "bind", "body"}), source=where, optional=frozenset({"division"}))
        out.append(PartTemplate(rd.text(block["name"], source=f"{where}.name"),
                                rd.one_of(block["bind"], BINDS, source=f"{where}.bind"),
                                rd.text(block["body"], source=f"{where}.body"), str(block.get("division", ""))))
    names = [t.name for t in out]
    assert len(set(names)) == len(names), f"{source}: duplicate part names {names}"
    return tuple(out)


def _instrument(spec: object, source: str) -> str:
    """`stem` or `stem:actuator`; the stem must be a file in data/instruments and the actuator one it declares."""
    value = rd.text(spec, source=source)
    stem, _, actuator = value.partition(":")
    assert_db_name(stem, source=source)
    data = load_instrument_data(Path(INSTRUMENTS_DIR) / f"{stem}.yaml")
    declared = [a["name"] for a in data["actuators"]]
    assert not actuator or actuator in declared, f"{source}: {stem} declares actuators {declared}, not {actuator!r}"
    return value


def _addresses(block: dict, source: str) -> tuple[PartsAddress, ...]:
    kinds = [k for k in (CANONICAL_DB, "legacy", "population") if k in block]
    assert len(kinds) == 1, f"{source}: a member names exactly one of canonical / legacy / population, got {kinds}"
    if kinds[0] == "population":
        return tuple(PartsAddress(CANONICAL_DB, k, "") for k in population(rd.text(block["population"], source=source)).members)
    if kinds[0] == "legacy":
        db = rd.text(block["legacy"], source=f"{source}.legacy")
        return tuple(PartsAddress(db, None, f) for f in rd.texts(block["files"], source=f"{source}.files"))
    catalog, number = rd.texts(block[CANONICAL_DB], source=f"{source}.canonical")
    ordinals = block["ordinals"]
    assert isinstance(ordinals, list) and ordinals, f"{source}.ordinals: a non-empty list of movement ordinals"
    return tuple(PartsAddress(CANONICAL_DB, MovementKey(catalog, number, int(o)), "") for o in ordinals)


def _member(raw: object, source: str, names: set[str]) -> FormationMember:
    block = rd.exact(raw, frozenset(), source=source, optional=frozenset(
        {CANONICAL_DB, "ordinals", "legacy", "files", "population", "instruments", "parts", "scored_parts", "note"}))
    parts = _template(block["parts"], f"{source}.parts") if "parts" in block else None
    legal = {t.name for t in parts} if parts is not None else names
    instruments = block.get("instruments", {})
    assert isinstance(instruments, dict), f"{source}.instruments: a mapping part -> instrument"
    stray = sorted(set(instruments) - legal)
    assert not stray, f"{source}.instruments names parts {stray} the template does not declare ({sorted(legal)})"
    return FormationMember(_addresses(block, source), {k: _instrument(v, f"{source}.instruments.{k}")
                                                       for k, v in instruments.items()}, parts,
                            rd.counting(block.get("scored_parts", 0), source=f"{source}.scored_parts"), str(block.get("note", "")))


def _class(name: str, raw: object, source: str) -> FormationClass:
    block = rd.exact(raw, frozenset({"why", "topology", "continuo_keyboard", "members"}), source=source,
                     optional=frozenset({"parts", "bind_all"}))
    assert ("parts" in block) != ("bind_all" in block), f"{source}: declare a `parts:` template OR `bind_all:`, one"
    parts = _template(block["parts"], f"{source}.parts") if "parts" in block else ()
    assert isinstance(block["continuo_keyboard"], bool), f"{source}.continuo_keyboard: true or false"
    members = block["members"]
    assert isinstance(members, list) and members, f"{source}.members: a non-empty list"
    names = {t.name for t in parts}
    return FormationClass(name, rd.text(block["why"], source=f"{source}.why"),
                          rd.one_of(block["topology"], TOPOLOGIES, source=f"{source}.topology"),
                          block["continuo_keyboard"], str(block.get("bind_all", "")), parts,
                          tuple(_member(m, f"{source}.members[{i}]", names) for i, m in enumerate(members)))


def load_formations(path: Path = FORMATIONS_FILE) -> Formations:
    data = rd.read_yaml(path, schema=SCHEMA)
    rd.exact(data, frozenset({"schema", "census", "keyboard_program_hints", "classes"}), source=str(path))
    classes = data["classes"]
    assert isinstance(classes, dict) and classes, f"{path}: classes is a non-empty mapping"
    hints = tuple(h.lower() for h in rd.texts(data["keyboard_program_hints"], source=f"{path}: keyboard_program_hints"))
    formations = Formations(_params(data["census"], f"{path}: census"), hints,
                            {n: _class(n, c, f"{path}: classes.{n}") for n, c in classes.items()})
    formations.membership()
    return formations
