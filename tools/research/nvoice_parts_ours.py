"""The parts census's ruler laid on OUR plans: the every-part and mark REPORT (docs/Tier3_Design/nvoice_parts.md
S4.2-S4.3; the parts core's K2 deliverable). For Chaz and the operator -- never Bob, and nothing enters a `.trace`.

    .venv\\Scripts\\python.exe tools\\research\\nvoice_parts_ours.py <report.yaml> <piece.note> [<piece.note> ...]

For each composed `.note` (its `.brief` and `.trace` beside it) the piece's PLAN is rebuilt through the plan mirror
(`nvoice_plan_read.plan_read`: the brief's genre, seed, consort and key, drawn when the draw gives the brief's key,
else forced), and proved to be the composed plan: its owner turns must be the `.trace`'s turn lines, start, end,
runner and cause. The owner schedule is read as PART RUNS (a maximal run of one owner part, whatever its cause), and
every planned HAND-OFF (an owner change) is measured on the composed notes with the census's own ruler
(`nvoice_parts_lead.handoff_marks`: entry, yield, cross, echo). A Form that plans no owner schedule (the imitative
and woven Forms, until T1 and W: the imitative owner turns moved to T1, nvoice_parts.md S10.6 item 117) is reported
as such.

Per piece: each part's TENURE runs (at least the census's tenure bars, NPC S5) and whether one of them is ENTERED by
a marked hand-off: the `every_part_turn` guarantee of S4.2, `report` at the pre-core genres -- measured here, never
required. The onset-density census reads a lead; this reads the PLANNED lead, so its hand-offs are the plan's.
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path
from typing import Sequence

import yaml

from common.constants_texture import OWNER_CAUSE_ENTRY, OWNER_CAUSE_EPISODE
from common.domain_owner_schedule import OwnerSchedule
from nvoice_formation import CensusParams
from nvoice_formation_load import FORMATIONS_FILE, load_formations
from nvoice_movement_key import MovementKey
from nvoice_part_map import REVIEW_AUTO, MappedPart, PartMapEntry
from nvoice_parts_address import CANONICAL_DB, PartsAddress
from nvoice_parts_lead import MARKS, Turn, handoff_marks
from nvoice_parts_piece import PartsPiece, build_piece
from nvoice_plan_read import DONE, PlanRead, plan_read
from nvoice_settings import EPS
from nvoice_stream_read import TickNote

PPQ = 480
WHOLE = 4 * PPQ
_TURN_LINE = re.compile(r"turn b(\d+)-(\d+)\s+runner v(\d+) \((\w+)\)")
# An imitative plan's entries as its `.trace` states them (`tracer_plan_lines`): bar and lead voice.
_ENTRY_LINE = re.compile(r"L2 Entry\s+bar (\d+) \S+ \S+ voice=(\d+)")


def _piece(note: Path, metre: tuple[int, int]) -> PartsPiece:
    """The composed notes as the census reads a movement: one part per track, bars from bar 1."""
    rows: dict[int, list[TickNote]] = {}
    with note.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            o, d = float(r["offset"]), float(r["duration"])
            rows.setdefault(int(r["track"]) + 1, []).append(
                TickNote(o, round(o * WHOLE), round((o + d) * WHOLE), int(r["midi"]), None))
    parts = tuple(MappedPart(f"part{t - 1}", t, f"part{t - 1}", "", "", False) for t in sorted(rows))
    entry = PartMapEntry(PartsAddress(CANONICAL_DB, MovementKey("OURS", note.stem, 1), ""), "ours", REVIEW_AUTO,
                         parts, (), "", (), "")
    return build_piece(entry, rows, PPQ, metre, (), "ours", "bodies")


def traced_turns(trace: str) -> list[tuple[int, int, int, str]]:
    """The composed plan's owner turns as its `.trace` states them: (start, end, runner part, cause)."""
    return [(int(a), int(b), int(v), c) for a, b, v, c in _TURN_LINE.findall(trace)]


def proved_against_trace(schedule: OwnerSchedule, trace: str) -> bool:
    """The plan mirror's turns are the composed piece's. A spun Form prints its turns; an imitative plan's turns are
    emitted from its entries (T1a), so each `entry` turn must open on a traced entry of the same lead voice, and its
    `episode` turns are LABELS the trace cannot prove (`L2 Episode` prints no lead voice)."""
    imitative: bool = any(t.cause in (OWNER_CAUSE_ENTRY, OWNER_CAUSE_EPISODE) for t in schedule.turns)
    if not imitative:
        return [(t.start, t.start + t.bars - 1, t.owner, t.cause) for t in schedule.turns] == traced_turns(trace)
    entries = {(int(b), int(v)) for b, v in _ENTRY_LINE.findall(trace)}
    return {(t.start, t.owner) for t in schedule.turns if t.cause == OWNER_CAUSE_ENTRY} <= entries


def _plan(note: Path, brief: dict) -> PlanRead:
    """The composed piece's plan through the plan mirror: the drawn key when it is the brief's, else forced."""
    overlay = {"consort": brief["consort"]} if brief.get("consort") else None
    read = plan_read(str(brief["genre"]), int(brief["seed"]), None, overlay=overlay)
    if read.brief is None or read.brief.home_key != brief["home_key"]:
        read = plan_read(str(brief["genre"]), int(brief["seed"]), str(brief["home_key"]), overlay=overlay)
    assert read.stage_reached == DONE and read.plan is not None, (
        f"{note.name}: the plan mirror did not rebuild the plan ({read.stage_reached}: {read.refusal})")
    return read


def part_runs(schedule: OwnerSchedule) -> list[Turn]:
    """The schedule as maximal runs of one owner part (0-based bars, the census's clock), whatever each turn's cause."""
    runs: list[Turn] = []
    for t in schedule.turns:
        first, last = t.start - 1, t.start + t.bars - 2
        if runs and runs[-1].part == t.owner:
            runs[-1] = Turn(t.owner, runs[-1].first_bar, last)
            continue
        runs.append(Turn(t.owner, first, last))
    return runs


def summarise(runs: Sequence[Turn], marks: Sequence[tuple[str, ...]], parts: int, tenure: int) -> dict[str, object]:
    """One piece's report row from its part runs and each hand-off's marks (marks[i] enters runs[i + 1])."""
    long_ = [r.last_bar - r.first_bar + 1 >= tenure for r in runs]
    held = sorted({r.part for r, ok in zip(runs, long_) if ok})
    entered = sorted({runs[i].part for i in range(1, len(runs)) if long_[i] and marks[i - 1]})
    return {"parts": parts, "runs": len(runs), "handoffs": len(marks), "unmarked": sum(1 for m in marks if not m),
            "marks": {k: sum(1 for m in marks if k in m) for k in MARKS}, "tenure_parts": held,
            "marked_entry_parts": entered, "every_part_tenure": len(held) == parts,
            "every_part_marked_entry": len(entered) == parts}


def measure(note: Path, p: CensusParams) -> dict[str, object]:
    """The report row of one composed piece (module docstring)."""
    brief = yaml.safe_load(note.with_suffix(".brief").read_text(encoding="utf-8"))
    read = _plan(note, brief)
    schedule = read.plan.owner_schedule
    if schedule is None:
        return {"piece": note.stem, "owner_schedule": "none: the Form plans no owner schedule before T1 / W"}
    assert proved_against_trace(schedule, note.with_suffix(".trace").read_text(encoding="utf-8")), (
        f"{note.name}: the plan mirror's owner turns are not the composed .trace's; the report would measure "
        f"another plan")
    parts = len(read.scoring.formation.parts)
    piece = _piece(note, tuple(brief["metre"]))
    assert len(piece.parts) == parts and abs(piece.bar_start(0)) < EPS and piece.n_bars >= schedule.end_bar - 1, (
        f"{note.name}: the composed notes do not sit on the plan's bar clock ({len(piece.parts)} parts, bar 1 at "
        f"{piece.bar_start(0)}, {piece.n_bars} bars)")
    runs = part_runs(schedule)
    marks = [handoff_marks(piece, x, y, p) for x, y in zip(runs, runs[1:])]
    return {"piece": note.stem, **summarise(runs, marks, parts, p.tenure_bars)}


def main(argv: Sequence[str]) -> int:
    assert len(argv) >= 2, "usage: nvoice_parts_ours.py <report.yaml> <piece.note> [<piece.note> ...]"
    p = load_formations(FORMATIONS_FILE).params
    rows = [measure(Path(n), p) for n in argv[1:]]
    planned = [r for r in rows if "parts" in r]
    totals = {"pieces": len(rows), "with_owner_schedule": len(planned),
              "every_part_tenure": sum(1 for r in planned if r["every_part_tenure"]),
              "every_part_marked_entry": sum(1 for r in planned if r["every_part_marked_entry"]),
              "handoffs": sum(int(r["handoffs"]) for r in planned), "unmarked": sum(int(r["unmarked"]) for r in planned),
              "marks": {k: sum(int(r["marks"][k]) for r in planned) for k in MARKS}}
    Path(argv[0]).write_text(yaml.safe_dump({"totals": totals, "pieces": rows}, sort_keys=False), encoding="utf-8")
    print(yaml.safe_dump(totals, sort_keys=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
