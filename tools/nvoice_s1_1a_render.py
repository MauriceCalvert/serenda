"""nvoice_s1_1a_render -- S1.1a's dark reporter, the RENDER layer: the legacy piece (A) and the piece on the register
plan (B) composed in process, and their notes compared per (bar, voice) (prelude_voices.md sec 10 S1.1a).

The plan layer alone cannot list S1.1a's notes: the peer ranks the lane on every spun bar and a changed note carries
into the next bar, so the reporter RENDERS (build plan, "Commit R"). `render` is `driver.compose` itself, in process:
no output folder (nothing is written), no trace, no performance render. A render the engine refuses (an
AssertionError raised in src/, L030) is RECORDED with its raising line (`nvoice_plan_read.raised_at`); any other
exception propagates. Each composed plan must BE the plan layer's -- its figuration specs, lanes included
(`assert_plays`) -- or the per-bar seats would describe a plan the render did not play.

NOTES are compared as multisets of (onset, pitch, duration) per (bar, voice): a cell's CHANGED count (`changed`) is
the larger of the notes A has that B lacks and the notes B has that A lacks, so a moved note counts once and an added
or dropped one counts too. A note's bar is its onset over the plan's bar length, 1-based (no note before 0,
asserted). E010 counts the checker's error faults (`checker.audition_gate.error_faults`, the one error idiom). The
planned staff homes are `output.staff_home_planned.planned_homes` over the composed plan: A's are the frameless
branch's rank order, so `staff_homes_rank_order` says whether B's frame keeps them. PRE-S1.1a: S1.1a deleted that
branch (a frameless texture plan is refused) and the lane-less A it composed; the reporter's preconditions refuse
before this layer runs on any checkout where S1.1a has landed.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from typing import Iterable, Mapping

from checker.audition_gate import error_faults
from common.domain import FormalPlan, Note
from driver import compose
from nvoice_plan_read import raised_at
from output.staff_home_planned import planned_homes
from output.staff_layout import config_for

Cell = Counter   # (onset, pitch, duration) -> occurrences, one (bar, voice) of one piece
NOTE_COLUMNS = ("notes_changed", "walk_notes_changed", "fig_notes_changed", "peer_notes_before", "peer_notes_after",
                "peer_in_lane_before", "peer_in_lane_after")
_EMPTY: Cell = Counter()


@dataclass(frozen=True)
class Rendered:
    """One composed piece, reduced to what the reporter reads; every field but `refusal` None when refused."""
    cells: Mapping[tuple[int, int], Cell]      # (bar, voice) -> its notes
    notes: int | None
    errors: int | None                         # E010: the checker's error faults
    homes: Mapping[int, int] | None            # voice -> planned staff home
    plan: FormalPlan | None
    refusal: Mapping[str, str] | None          # type, message_first_line, raised_at


def cells(notes: Iterable[Note], bar_length: Fraction) -> dict[tuple[int, int], Cell]:
    """Every note in its (bar, voice) cell."""
    out: dict[tuple[int, int], Cell] = {}
    for note in notes:
        assert note.onset >= 0, f"S1.1a render: a note at {note.onset}, before bar 1 -- the arch has no anacrusis"
        out.setdefault((int(note.onset // bar_length) + 1, note.voice), Counter())[
            (note.onset, note.pitch, note.duration)] += 1
    return out


def changed(before: Cell, after: Cell) -> int:
    """The notes that differ between two cells: the larger of the two one-sided differences."""
    return max(sum((before - after).values()), sum((after - before).values()))


def in_lane(cell: Cell, lo: int, hi: int) -> int:
    """How many of the cell's notes sound inside [lo, hi]."""
    return sum(count for (_onset, pitch, _duration), count in cell.items() if lo <= pitch <= hi)


def render(request: Mapping[str, object]) -> Rendered:
    """Compose one piece in process, writing nothing; an engine refusal is recorded, not raised."""
    try:  # lawcheck: L001 a render refusal (L030) on one seed is a measured outcome of the reporter, recorded with its raising line; every other exception type propagates
        result = compose(dict(request), output_dir=None, trace=False, humanise_profile=None)
    except AssertionError as exc:
        return Rendered(cells={}, notes=None, errors=None, homes=None, plan=None, refusal={
            "type": type(exc).__name__, "message_first_line": (str(exc).splitlines() or [""])[0],
            "raised_at": raised_at(exc)})
    assert result.brief is not None and result.scoring is not None, "compose returns the brief and scoring it used"
    homes = planned_homes(plan=result.plan, brief=result.brief, scoring=result.scoring,
                          config=config_for(result.scoring))
    return Rendered(cells=cells(result.notes, result.plan.bar_length), notes=len(result.notes),
                    errors=len(error_faults(faults=result.faults)), homes=homes, plan=result.plan, refusal=None)


def assert_plays(rendered: Rendered, planned: FormalPlan, *, which: str) -> None:
    """A composed plan's specs are the plan layer's, lanes included (a refused render played nothing)."""
    assert rendered.plan is None or list(rendered.plan.figurations) == list(planned.figurations), (
        f"S1.1a render: piece {which} composed figuration specs that differ from the plan layer's -- plan_read no "
        f"longer mirrors compose's plan prefix, so its per-bar seats are not the ones this piece played")


def bar_notes(row: Mapping[str, object], a: Rendered, b: Rendered) -> dict[str, object]:
    """One bar's note columns: what changed in every voice, the walk and the figure; on a spun bar, how many of
    the walk's notes (the peer's) sound inside its lane, before and after."""
    if a.refusal is not None or b.refusal is not None:
        return dict.fromkeys(NOTE_COLUMNS)
    bar, walk, fig = int(row["bar"]), int(row["walk_voice"]), int(row["fig_voice"])
    voices = sorted({voice for cell_bar, voice in (*a.cells, *b.cells) if cell_bar == bar})
    was, now = a.cells.get((bar, walk), _EMPTY), b.cells.get((bar, walk), _EMPTY)
    out: dict[str, object] = {
        "notes_changed": sum(changed(a.cells.get((bar, v), _EMPTY), b.cells.get((bar, v), _EMPTY)) for v in voices),
        "walk_notes_changed": changed(was, now),
        "fig_notes_changed": changed(a.cells.get((bar, fig), _EMPTY), b.cells.get((bar, fig), _EMPTY)),
        "peer_notes_before": sum(was.values()), "peer_notes_after": sum(now.values())}
    if not row["rendered"]:
        return {**out, "peer_in_lane_before": None, "peer_in_lane_after": None}
    lo, hi = int(row["lane_lo"]), int(row["lane_hi"])
    return {**out, "peer_in_lane_before": in_lane(was, lo, hi), "peer_in_lane_after": in_lane(now, lo, hi)}


def seed_render(a: Rendered, b: Rendered, *, body_end: int) -> dict[str, object]:
    """The seed's render outcome: each refusal, E010 on each, the notes that moved and where."""
    refusals = {"a_refusal": None if a.refusal is None else dict(a.refusal),
                "b_refusal": None if b.refusal is None else dict(b.refusal)}
    if a.refusal is not None or b.refusal is not None or a.notes is None:
        return {**refusals, "e010_a": a.errors, "e010_b": b.errors}
    moved = {key: changed(a.cells.get(key, _EMPTY), b.cells.get(key, _EMPTY)) for key in {*a.cells, *b.cells}}
    total = sum(moved.values())
    return {**refusals, "e010_a": a.errors, "e010_b": b.errors, "notes_a": a.notes, "notes_b": b.notes,
            "notes_changed": total, "moved_note_share": round(total / a.notes, 4),
            "bars_changed": len({bar for (bar, _voice), count in moved.items() if count}),
            "close_identical": not any(count for (bar, _voice), count in moved.items() if bar > body_end),
            "staff_homes_a": None if a.homes is None else dict(a.homes),
            "staff_homes_b": None if b.homes is None else dict(b.homes), "staff_homes_rank_order": a.homes == b.homes}
