"""Promote a formation class's PER-MOVEMENT part homes into a schema-gated artefact
(docs/Tier3_Design/nvoice_parts.md S3.1; stage O, output/nvoice_parts/o/design.md S3).

The composer never reads the census file (it stores only p10/p50/p90 per class, which cannot drive an inverse-CDF).
This tool re-runs the census MEASURE (`nvoice_parts_census._measure`, the census's own function, on the reviewed
part map and the census's own refusal gate) over the class's STRICT scope -- one composer, minus the works
`data/selection/mined_scope.yaml` excludes -- and writes `data/mined/nvoice/part_homes/<class>.yaml`, read by
`planner.part_homes_load` for the `mined` home and gap sources of `planner.part_home_draw`:

  per movement: each part's home (time-weighted median, MIDI) and compass position on the class's instrument; the
  |home gap| of every pair (keyed `a~b` in the class's part order); the lengths of its TENURE turns (turns of at
  least the census's `tenure_bars`); its hand-off count and the INCIDENCE of each PALETTE mark over them
  (multi-label, NPC S5; `cross` is in no palette, S4.3, so it is not promoted).

Refuses: a class with no scope entry; a member the reviewed map no longer matches (the census's own drift test); a
part with no compass figure (a mined home is a POSITION); a scope under the census's floor. No module here names an
instrument, a class or a composer (M010, M011): all three are data.

  .venv\\Scripts\\python.exe tools\\research\\promote_part_homes.py two_manual --corpus D:\\projects\\serenda\\corpus
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

import yaml

from analysis.io.corpus_provenance import stamp_of, to_json
from analysis.io.corpus_reader import open_ro
from common.artefact_gates import exact_keys, unique_yaml
from nvoice_formation_load import FORMATIONS_FILE, load_formations
from common.constants_texture import HANDOFF_MARKS
from nvoice_part_map_load import PART_MAP_FILE, load_part_map
from nvoice_parts_address import CANONICAL_DB
from nvoice_parts_census import MovementResult, _connections, _measure, drifted, movement_refusal
from nvoice_parts_source import read_source
from nvoice_provenance import staged_dir, write_provenance

SCOPE_FILE = Path(__file__).resolve().parents[2] / "data" / "selection" / "mined_scope.yaml"
SCOPE_SCHEMA = "nvoice_mined_scope/1"
ARTEFACT_SCHEMA = "part_homes/1"
TOPIC = "part_homes"
PAIR_JOIN = "~"
_EXCLUDE_KEYS = frozenset({"catalog", "number", "why"})


def load_scope(path: Path, cls: str) -> tuple[str, dict[tuple[str, str], str]]:
    """(composer, {(catalog, number): why}) of *cls*'s strict scope; refused when the class has no entry."""
    raw = exact_keys(raw=unique_yaml(text=path.read_text(encoding="utf-8"), source=str(path)),
                     keys=frozenset({"schema", "classes"}), source=str(path))
    assert raw["schema"] == SCOPE_SCHEMA, f"{path}: schema {raw['schema']!r}, expected {SCOPE_SCHEMA!r}"
    classes = raw["classes"]
    assert isinstance(classes, dict) and cls in classes, (
        f"{path}: no strict scope for class {cls!r} (have {sorted(classes or {})}); a mined class states its "
        f"composer and its excluded works there before it is promoted")
    entry = exact_keys(raw=classes[cls], keys=frozenset({"composer", "exclude"}), source=f"{path} {cls}")
    assert isinstance(entry["composer"], str) and entry["composer"], f"{path} {cls}: composer must be a name"
    assert isinstance(entry["exclude"], list), f"{path} {cls}: exclude must be a list"
    excluded: dict[tuple[str, str], str] = {}
    for i, row in enumerate(entry["exclude"]):
        e = exact_keys(raw=row, keys=_EXCLUDE_KEYS, source=f"{path} {cls} exclude[{i}]")
        assert all(isinstance(e[k], str) and e[k] for k in _EXCLUDE_KEYS), f"{path} {cls} exclude[{i}]: {e!r}"
        excluded[(e["catalog"], e["number"])] = e["why"]
    return entry["composer"], excluded


def pair_key(a: str, b: str, order: Sequence[str]) -> str:
    """`a~b` with the two names in the class's part order."""
    first, second = sorted((a, b), key=order.index)
    return f"{first}{PAIR_JOIN}{second}"


def movement_record(m: MovementResult, order: Sequence[str], tenure_bars: int) -> dict[str, object]:
    """One movement's row of the artefact (module docstring)."""
    assert all(h.position is not None for h in m.homes), (
        f"{m.address.label}: a part has no compass figure ({[h.name for h in m.homes if h.position is None]}); a "
        f"mined home is a compass POSITION -- bind the part's instrument in data/selection/formations.yaml")
    homes = {h.name: {"home": h.home, "position": round(float(h.position), 4)}
             for h in sorted(m.homes, key=lambda h: order.index(h.name))}
    gaps = {pair_key(r.stats.a, r.stats.b, order): r.home_gap
            for r in sorted(m.pairs, key=lambda r: pair_key(r.stats.a, r.stats.b, order))}
    lengths = [t.last_bar - t.first_bar + 1 for t in m.lead.turns]
    marks = {mark: sum(1 for h in m.lead.handoffs if mark in h.marks) for mark in sorted(HANDOFF_MARKS)}
    return {"movement": m.address.label, "bars": m.bars, "homes": homes, "gaps": gaps,
            "tenures": [n for n in lengths if n >= tenure_bars], "handoffs": len(m.lead.handoffs), "marks": marks}


def promote(cls_name: str, corpus: Path) -> tuple[dict[str, object], list[MovementResult]]:
    """The artefact payload of *cls_name* and the movements it measured."""
    formations = load_formations(FORMATIONS_FILE)
    part_map = load_part_map(PART_MAP_FILE)
    composer, excluded = load_scope(SCOPE_FILE, cls_name)
    members = {a: cm for a, cm in formations.membership().items() if cm[0].name == cls_name}
    assert members, f"class {cls_name!r} has no members in {FORMATIONS_FILE}"
    conns = _connections(corpus, members)
    measured: list[MovementResult] = []
    for address, (cls, member) in sorted(members.items(), key=lambda kv: kv[0].label):
        if address.db != CANONICAL_DB or (address.key.catalog, address.key.number) in excluded:
            continue
        source = read_source(conns, address)
        assert not drifted(part_map[address], source, cls, member, formations), (
            f"{address.label}: the reviewed part map no longer matches a fresh proposal; re-run "
            f"`nvoice_parts_census.py propose` and review before promoting")
        if movement_refusal(part_map[address], source, formations.params) or source.composer != composer:
            continue
        measured.append(_measure(part_map[address], source, cls, formations.params))
    floor = formations.params.floor_movements
    assert len(measured) >= floor, (
        f"class {cls_name!r}: {len(measured)} movements in its strict scope, under the mining floor {floor}; an "
        f"authored bound, not a mined home, is the source below the floor (nvoice_parts.md S3.1)")
    cls = formations.classes[cls_name]
    order = [p.name for p in cls.parts]
    instruments = {p: measured[0].homes[[h.name for h in measured[0].homes].index(p)] for p in order}
    payload: dict[str, object] = {
        "schema": ARTEFACT_SCHEMA, "class": cls_name, "composer": composer,
        "corpus_stamp": to_json(stamp_of(conns[CANONICAL_DB], str(corpus / f"{CANONICAL_DB}.db"))),
        "excluded": [{"work": f"{c} {n}", "why": why} for (c, n), why in sorted(excluded.items())],
        "tenure_bars": formations.params.tenure_bars,
        "parts": {p: {"instrument": h.instrument, "compass": list(h.compass)} for p, h in instruments.items()},
        "movements": [movement_record(m, order, formations.params.tenure_bars) for m in measured]}
    return payload, measured


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description="Promote a formation class's per-movement part homes (S3.1).")
    ap.add_argument("cls", help="the formation class in data/selection/formations.yaml")
    ap.add_argument("--corpus", required=True, help="the MAIN checkout's corpus folder (the DBs are gitignored)")
    ns = ap.parse_args(argv)
    corpus = Path(ns.corpus)
    payload, measured = promote(ns.cls, corpus)
    out = staged_dir(TOPIC)
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{ns.cls}.yaml"
    path.write_text(yaml.safe_dump(payload, sort_keys=False, width=120, allow_unicode=False), encoding="utf-8")
    write_provenance(out / ns.cls, conn=open_ro(str(corpus / f"{CANONICAL_DB}.db")), db_path=str(corpus / f"{CANONICAL_DB}.db"),
                     tool="tools/research/promote_part_homes.py", populations={ns.cls: [m.address.key for m in measured]})
    print(f"{ns.cls}: {len(measured)} movements -> {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
