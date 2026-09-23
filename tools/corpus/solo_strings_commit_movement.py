"""One movement through the commit: played source -> repaired -> merged -> folded -> committed bytes.

Part of `tools/corpus/solo_strings_commit.py` (violin_prelude.md S5). The order is fixed and each step
refuses what it cannot do: the played source must have the sha the table names (a violin movement's
E: file, or a cello movement re-split from its whole-suite file); repairs and ornament reductions are
keyed on the played streams, so they come before the merge; the fold compares the passes of the merged
line, so it comes after, and the fold map must unfold to the merged line note for note before anything
is written; the bytes are re-read and must hold exactly the folded notes.
"""
from __future__ import annotations

import hashlib
import os

from solo_strings_audit_midi import BarGrid, locate, read_midi
from solo_strings_audit_names import at_text
from solo_strings_commit_bars import bar_facts, committed_grid
from solo_strings_commit_cello import resplit
from solo_strings_commit_fold import fold, fold_tick, unfold
from solo_strings_commit_manifest import movement_row
from solo_strings_commit_merge import merge_streams
from solo_strings_commit_meta import conductor
from solo_strings_commit_midi import committed_bytes, read_back
from solo_strings_commit_ornament import reduce_ornaments, verify_marks
from solo_strings_commit_repair import apply_repairs
from solo_strings_commit_table import MovementPlan

_PARTS: dict[str, str] = {"violin": "Violin", "cello": "Violoncello", "none": "Solo (instrument not asserted)"}


def played_source(plan: MovementPlan, cello: dict) -> tuple[bytes, dict]:
    """(the played source's bytes, where they came from), sha-checked against the table."""
    if "suite" in plan.source:
        data, origin = resplit(suites_dir=cello["suites"], table=cello["split_table"], source=plan.source,
                               ordinal=plan.ordinal)
        superseded = plan.source["superseded"]
        return data, origin | {"superseded": dict(superseded) | {
            "identical_to_split": superseded["sha256"] == origin["split_sha256"]}}
    assert os.path.isfile(plan.source["path"]), f"{plan.label()}: source {plan.source['path']} is not on disk"
    with open(plan.source["path"], "rb") as handle:
        data = handle.read()
    sha = hashlib.sha256(data).hexdigest()
    assert sha == plan.source["sha256"], f"{plan.label()}: {plan.source['path']} is sha {sha}, the table says {plan.source['sha256']}"
    return data, {"path": plan.source["path"], "sha256": sha}


def _marks(plan: MovementPlan, grid: BarGrid) -> list[dict]:
    placed = []
    for mark in plan.marks:
        tick = fold_tick(mark["tick"], plan.sections)
        assert tick is not None, f"{plan.label()} mark {mark['id']}: write the mark on pass 1, not the dropped pass"
        bar, at = locate(grid, tick)
        placed.append({"committed_tick": tick, "bar": bar, "at": at_text(at)})
    return placed


def _provenance(plan: MovementPlan, origin: dict) -> str:
    name = os.path.basename(origin.get("path") or origin["whole_suite"])
    ids = ", ".join(op["id"] for op in plan.repairs) or "none"
    return (f"BWV {plan.number}/{plan.ordinal} ({plan.title}): committed source written by "
            f"tools/corpus/solo_strings_commit.py (violin_prelude.md S5) from {name}; repairs {ids}; "
            f"streams merged to one actuator; repeats {plan.fold_state}. Record: corpus/sources/bach/_manifest.yaml.")


def commit_movement(plan: MovementPlan, cello: dict) -> tuple[bytes, dict]:
    data, origin = played_source(plan, cello)
    source = read_midi(data)
    notes, repairs = apply_repairs(list(source.notes), plan.repairs)
    notes, reduced = reduce_ornaments(notes, plan.reduce)
    verify_marks(notes, plan.marks)
    merged, merge = merge_streams(notes)
    folded, fold_map = fold(merged, plan.sections)
    assert unfold(folded, fold_map) == merged, f"{plan.label()}: the fold map does not unfold to the played line"
    events, metre = conductor(data, plan.metre, plan.sections, source.notes[0].onset)
    out = committed_bytes(ppq=source.ppq, notes=folded, conductor=events, provenance=_provenance(plan, origin),
                          title_name=f"BWV.{plan.number}/{plan.ordinal} <{plan.title}>",
                          part_name=_PARTS[plan.instrument], program=plan.program)
    read_back(out, folded)
    grid = committed_grid(source.ppq, events)
    measured = {"notes": len(folded), "ppq": source.ppq, "metre": metre, "repairs": repairs, "reduced": reduced,
                "merge": merge | {"source_orphan_note_offs": len(source.orphan_offs)},
                "original": origin | {"notes": len(source.notes)}, "fold": fold_map,
                "bars": bar_facts(grid, merged, folded, plan.pickup, bool(plan.sections)),
                "marks": _marks(plan, grid)}
    return out, movement_row(plan, out, measured)
