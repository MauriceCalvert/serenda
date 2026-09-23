"""One manifest row per committed movement, and the manifest around them (solo-string commit).

Part of `tools/corpus/solo_strings_commit.py` (violin_prelude.md S5.3: triple, sha256, original path +
sha, each repair with its evidence, fold map, notated facts, encoding, open bars). A row is the commit
table's row -- its authored evidence and prose -- joined to what the tool MEASURED doing it: the
committed file's sha, the notes each repair removed and added, what the merge settled, the fold map
that unfolds the file, and the bars on the committed grid. Nothing measured is typed by hand.
"""
from __future__ import annotations

import hashlib

import yaml

from solo_strings_commit_table import MovementPlan

_LAYER = "realisation_layer"


def _repairs(plan: MovementPlan, applied: list[dict]) -> list[dict]:
    by_id = {a["id"]: a for a in applied}
    return [dict(op) | {"applied": {k: v for k, v in by_id[op["id"]].items() if k != "id"}}
            for op in plan.repairs]


def _marks(plan: MovementPlan, placed: list[dict]) -> list[dict]:
    return [dict(m) | p for m, p in zip(plan.marks, placed)]


def movement_row(plan: MovementPlan, data: bytes, measured: dict) -> dict:
    record = dict(plan.record)
    return {
        "triple": {"catalog": plan.catalog, "number": plan.number, "ordinal": plan.ordinal},
        "title": plan.title,
        "status": "open items remain (see open)" if record.get("open") else "settled",
        "committed": {"file": plan.file, "sha256": hashlib.sha256(data).hexdigest(),
                      "notes": measured["notes"], "ppq": measured["ppq"]},
        "original": measured["original"],
        "instrument": {"name": plan.instrument, "gm_program": plan.program,
                       "flag": record.pop("instrument_flag", "")},
        "metre": {"notated": f"{plan.metre[0]}/{plan.metre[1]}"} | measured["metre"],
        "bars": measured["bars"] | {"pickup": record.pop("pickup", "")},
        "repairs": _repairs(plan, measured["repairs"]),
        "layers_removed": [op["id"] for op in plan.repairs if op.get("class") == _LAYER],
        "ornaments": {"reduced": [dict(op) | {"applied": r} for op, r in zip(plan.reduce, measured["reduced"])],
                      "marks": _marks(plan, measured["marks"])},
        "encoding": {"note": record.pop("encoding", "")} | measured["merge"],
        "fold": {"state": plan.fold_state, "reason": record.pop("fold_reason", ""),
                 "sections": measured["fold"]},
        "expected_disagreements": list(plan.expect),
    } | record


def manifest_document(header: dict, table_sha: str, rows: list[dict], supersedes: list[dict]) -> str:
    doc = {"manifest": "corpus/sources/bach/_manifest.yaml -- the committed source of BWV 1001-1012",
           "written_by": "tools/corpus/solo_strings_commit.py (do not edit by hand; edit the commit table and re-run)",
           "commit_table": {"path": "tools/corpus/solo_strings_commit.yaml", "sha256": table_sha}} | header
    doc |= {"movements": rows, "supersedes": supersedes}
    return yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=110)
