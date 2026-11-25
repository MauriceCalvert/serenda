"""LINE mode of the runner plan (docs/Tier3_Design/figure_memory.md S3.2; A.0 R13-R15; stage M1c, design A2 S2, S10):
the ear-approved entry programme generalised to every statement of a part.

A develop window's candidates (`approved_heads`) are each member of its row at each shift the bar's `BarSeat` admits,
built by the approved raw builder (`realizer.spun_bar.bar_raw_figure`, opened by `entry_opening`); a candidate with a
note outside the compass is none.

`line_step`, the hard rules and the cost every LINE layer shares:
- the window's member and the bar's shift carried to every later statement of the window (a shift is the BAR's, R14);
- no restatement among three consecutive statements of a window (`WINDOW_MEMORY`);
- no HARD literal loop over three consecutive joined statements (the checker's scanner);
- a FREE bar (one whose downbeat a phrase breath frees, `planner.spun_runner_entry.free_bars`) joins nothing across
  its barline: no seam and no loop window there (the fold's build M2: a0's rule verbatim);
- cost `1000 * SEAM + 10 * MEMBER + 1 * SHIFT` (D016: the approved build's own weights), the seam priced
  across every statement seam, gaps included (`spun_runner_line_nodes`).

The voice-led layer b0 (`approved_line`) and its fifth rules (no fifth after a fifth, R32's altered fifth) went with
the praeludium, the one texture whose rows opened on a fifth (operator 2026-11-25): every row now opens on the window's
own rule, the root or the third.
"""
from __future__ import annotations

from checker.repetition import find_loops_in_notes
from planner.spun_runner_geometry import RunnerWindow, seat
from planner.spun_runner_solve import Choice, choice
from realizer.spun_bar import bar_raw_figure, entry_opening

_SEAM = 1000                              # the approved programme's own integer weights (D016: inherited)
MEMBER_TIE, SHIFT_TIE = 10, 1             # its tie weights, LINE's nodes' too
_JOINED: tuple[int, ...] = (0, 1)         # bars apart for two statements to be joined
WINDOW_MEMORY: int = 2                    # LINE: no restatement among three consecutive statements of a window


def _joined(p: Choice, c: Choice, free: frozenset[int]) -> bool:
    """Whether *c* joins *p*: the same bar, or the next one when a breath does not free its barline."""
    return c.bar == p.bar or (c.bar - p.bar == 1 and c.bar not in free)


def line_step(pp: Choice | None, p: Choice | None, c: Choice, *, metre: tuple[int, int],
              memory: int, free: frozenset[int]) -> int | str:
    """The integer cost *c* adds after *p* (and *pp*), or the hard rule the transition breaks."""
    before: tuple[Choice | None, Choice | None] = (p, pp)
    assert 0 < memory <= len(before), f"line_step: the state holds the {len(before)} statements before, not {memory}"
    if p is None:
        return c.own
    joined, same = _joined(p, c, free), (p.bar, p.w) == (c.bar, c.w)
    if (same and (p.member, p.shift) != (c.member, c.shift)) or (p.bar == c.bar and p.shift != c.shift):
        return "shift"
    if c.anchors in [q.anchors for q in before[:memory] if q is not None and (q.bar, q.w) == (c.bar, c.w)]:
        return "restatement"
    earlier = ((pp.notes if pp is not None and _joined(pp, p, free) else ()) + p.notes) if joined else ()
    if earlier and find_loops_in_notes([*earlier, *c.notes], metre, hard=True):
        return "loop"
    return _SEAM * abs(c.raw[0][2] - p.raw[-1][2]) + c.own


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
        out.append(choice(rw=rw, head=True, member=m, shift=h, anchors=(), raw=raw,
                          own=MEMBER_TIE * (m != row[0]) + SHIFT_TIE * (h != 0)))
    return out


def as_cost(got: int | str) -> tuple[int] | str:
    """*got*, a step's integer cost, as the solver's cost tuple (a refusal passes through)."""
    return got if isinstance(got, str) else (got,)
