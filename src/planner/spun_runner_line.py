"""LINE mode of the runner plan (docs/Tier3_Design/figure_memory.md S3.2; A.0 R13-R15; stage M1c, design A2 S2, S10):
the ear-approved entry programme (praeludium_figure_entry.md) generalised to every statement of a part.

Layer b0 -- LINE on the APPROVED rows and objective (R15). Each whole
runner-above bar of the piece, in bar order, is one node; its candidates are each member of the row (data order) at
each shift the bar's `BarSeat` admits, built by the raw builder the approved programme reads
(`realizer.spun_bar.bar_raw_figure`, opened by `entry_opening`); a candidate with a note outside the compass is none.

`line_step`, the hard rules and the cost every LINE layer shares:
- the window's member and the bar's shift carried to every later statement of the window (a shift is the BAR's, R14);
- the approved fifth rule: a fifth never follows a fifth across JOINED statements (the same or consecutive bars);
- no restatement among three consecutive statements of a window (`WINDOW_MEMORY`; CHORALE remembers one, R31);
- no HARD literal loop over three consecutive joined statements (the checker's scanner);
- a FREE bar (one whose downbeat a phrase breath frees, `planner.spun_runner_entry.free_bars`) joins nothing across
  its barline: no seam, no fifth-after-fifth, no loop window there (the fold's build M2: a0's rule verbatim);
- cost `1000 * SEAM + 10 * MEMBER + 1 * SHIFT` (D016: the approved build's own weights), the seam priced across
  joined statements (b0) or every statement seam, gaps included (the full LINE, `spun_runner_line_nodes`).

b0 EQUALLED the approved programme a0 bar for bar on every voice-led plan (201 rows; design S10, build M2: the same
candidates in the same order under the same costs and the same exact-tie rule), and a0 was deleted at M1c.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence

from checker.repetition import find_loops_in_notes
from common.domain_figure_entry import FIGURE_ENTRY_MEMBERS
from planner.figure_register_trajectory import BarSeat, admitted_shifts
from planner.spun_runner_geometry import RunnerWindow, seat
from planner.spun_runner_solve import Choice, choice, node_of, solve
from realizer.spun_bar import bar_raw_figure, entry_opening

FIFTH: int = FIGURE_ENTRY_MEMBERS[1]      # a fifth member: EXACT offset over the seat, never the -3 rung (R13)
_SEAM = 1000                              # the approved programme's own integer weights (D016: inherited)
MEMBER_TIE, SHIFT_TIE = 10, 1             # its tie weights, LINE's nodes' too
_JOINED: tuple[int, ...] = (0, 1)         # bars apart for two statements to be joined
WINDOW_MEMORY: int = 2                    # LINE: no restatement among three consecutive statements of a window


def _joined(p: Choice, c: Choice, free: frozenset[int]) -> bool:
    """Whether *c* joins *p*: the same bar, or the next one when a breath does not free its barline."""
    return c.bar == p.bar or (c.bar - p.bar == 1 and c.bar not in free)


def line_step(pp: Choice | None, p: Choice | None, c: Choice, *, gap_seams: bool, metre: tuple[int, int],
              memory: int, free: frozenset[int]) -> int | str:
    """The integer cost *c* adds after *p* (and *pp*), or the hard rule the transition breaks."""
    before: tuple[Choice | None, Choice | None] = (p, pp)
    assert 0 < memory <= len(before), f"line_step: the state holds the {len(before)} statements before, not {memory}"
    if p is None:
        return c.own
    joined, same = _joined(p, c, free), (p.bar, p.w) == (c.bar, c.w)
    if (same and (p.member, p.shift) != (c.member, c.shift)) or (p.bar == c.bar and p.shift != c.shift):
        return "shift"
    if c.head and joined and c.member == FIFTH == p.member:
        return "fifth"
    if c.anchors in [q.anchors for q in before[:memory] if q is not None and (q.bar, q.w) == (c.bar, c.w)]:
        return "restatement"
    earlier = ((pp.notes if pp is not None and _joined(pp, p, free) else ()) + p.notes) if joined else ()
    if earlier and find_loops_in_notes([*earlier, *c.notes], metre, hard=True):
        return "loop"
    return _SEAM * (abs(c.raw[0][2] - p.raw[-1][2]) if joined or gap_seams else 0) + c.own


def approved_heads(*, rw: RunnerWindow, row: tuple[int, ...], shifts: tuple[int, ...]) -> list[Choice | None]:
    """A whole bar's approved candidates, members outer and shifts inner (the approved tie order): the bar's raw
    figure opened on each member at each shifted seat; None where the compass refuses one."""
    f, out = rw.frame, []
    for m, h in ((m, h) for m in row for h in shifts):
        raw = tuple(sorted(bar_raw_figure(
            spec=f.spec, cell=f.cell, fig_base=seat(rw, h), up=f.up, down=f.down, fig_inst=f.fig_inst, bar=rw.bar,
            bar_start=rw.bar_start, bar_end=rw.bar_end, metre=f.metre, pos_midi=f.pos_midi,
            slot=rw.windows[rw.w].slot,
            opening_offset=entry_opening(runner_is_foundation=f.runner_is_foundation, opens_on_root=False, member=m))))
        out.append(choice(rw=rw, head=True, member=m, shift=h, anchors=(), raw=raw, pitches=(),
                          own=MEMBER_TIE * (m != row[0]) + SHIFT_TIE * (h != 0)))
    return out


def approved_line(*, rows: Sequence[RunnerWindow], row: tuple[int, ...], seats: Mapping[int, BarSeat],
                  metre: tuple[int, int], free: frozenset[int]) -> dict[int, tuple[int, int]]:
    """(b0, R15): LINE on the approved rows and objective -- *rows*, the piece's whole runner-above bars in bar order,
    one node each -- and its (member, shift) per bar."""
    assert all(a.bar < b.bar for a, b in zip(rows, rows[1:])), (
        f"b0 reads the approved rows in ascending bar order, one each; got {[rw.bar for rw in rows]}")
    nodes = [node_of(rw=rw, s=0, found=approved_heads(rw=rw, row=row, shifts=admitted_shifts(seat=seats[rw.bar])))
             for rw in rows]
    chosen = solve(nodes=nodes, part=-1, step=lambda pp, p, c: as_cost(line_step(
        pp, p, c, gap_seams=False, metre=metre, memory=WINDOW_MEMORY, free=free))) if nodes else []
    return {c.bar: (c.member, c.shift) for c in chosen}


def as_cost(got: int | str) -> tuple[int] | str:
    """*got*, a step's integer cost, as the solver's cost tuple (a refusal passes through)."""
    return got if isinstance(got, str) else (got,)
