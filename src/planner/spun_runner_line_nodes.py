"""LINE's NODES (docs/Tier3_Design/figure_memory.md S3.2; A.0 R13, R14, R32; stage M1c, ported from attempt 1):
one part's statements in time order, each a node of candidates for `planner.spun_runner_solve.solve`.

- A window's FIRST statement takes exactly the approved candidates: each member of its row (data order) at each shift
  the bar admits, opened on today's rotation for that member at the shifted seat; a develop window is ONE node of all
  its statements (the rosalia marches; its later statements are not choices), built by the approved raw builder.
- Its LATER statements take today's kept rungs, today's rotation order first, per (member, shift) of the window's
  first statement.
- The shift is the BAR's (R14): every window of a bar holds one, admitted where `admitted_shifts` admits it on the
  bar's `BarSeat` -- shift 0 only on the `zero` bars (`planner.spun_runner_pins`) --
  and every window of the bar has a first-statement candidate at it.
- R32: no NEW altered-fifth opening -- a fifth member sounding a diminished or augmented fifth over the window's root
  opens a window only where b0 (`approved_line`) opens that bar on it at that shift.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from fractions import Fraction

from common.constants_piece import PIECE_OCTAVE_SEMITONES
from planner.figure_register_trajectory import BarSeat, admitted_shifts
from planner.spun_runner_geometry import RunnerWindow, rotation, seat
from realizer.spun_cell import chord_anchor_positions
from planner.spun_runner_line import FIFTH, MEMBER_TIE, SHIFT_TIE, WINDOW_MEMORY, approved_heads, as_cost, line_step
from planner.spun_runner_raw import node_raw
from planner.spun_runner_solve import Choice, choice, node_of, solve
from register.chord_snap import sounding_pc

_ALTERED_FIFTHS = frozenset({6, 8})       # semitones over the root of a diminished and an augmented fifth (R32)


def heads(*, bar_rws: tuple[RunnerWindow, ...], rw: RunnerWindow, row: tuple[int, ...],
          shifts: tuple[int, ...]) -> list[Choice | None]:
    """A window's first-statement candidates, members outer and shifts inner (the approved tie order); None where the
    compass refuses one. A develop window is one node of all its statements (the approved raw builder's)."""
    if rw.frame.spec.spun_develop is not None:
        return approved_heads(rw=rw, row=row, shifts=shifts)
    out: list[Choice | None] = []
    for m, h in ((m, h) for m in row for h in shifts):
        anchor = rotation(rw, h, m)[0]
        raw = node_raw(bar_rws=bar_rws, w=rw.w, shift=h, starts=rw.starts[:1], anchors=(anchor,))
        out.append(choice(rw=rw, head=True, member=m, shift=h, anchors=(anchor,), raw=raw,
                          own=MEMBER_TIE * (m != row[0]) + SHIFT_TIE * (h != 0 and rw.w == 0)))
    return out


def later(*, bar_rws: tuple[RunnerWindow, ...], rw: RunnerWindow, firsts: tuple[Choice, ...],
          s: int) -> list[Choice | None]:
    """Statement *s*'s candidates: per (member, shift) of the window's first statement, today's kept rungs in its
    rotation order from today's anchor for *s*. A short ladder also offers the chord tones
    in the same octave envelope, checked on the actual statement and its continuation."""
    out: list[Choice | None] = []
    for m, h in dict.fromkeys((c.member, c.shift) for c in firsts):
        rot = rotation(rw, h, m)
        anchors = rot[s % len(rot):] + rot[:s % len(rot)]  # lawcheck: L028 cycle the statement's rungs
        if len(rot) < min(len(rw.starts), WINDOW_MEMORY + 1):
            base = seat(rw, h)
            positions = chord_anchor_positions(base_pos=base, pos_midi=rw.frame.pos_midi,
                                               slot=rw.windows[rw.w].slot)
            anchors.extend(sorted(set(positions) - set(rot), key=lambda pos: (abs(pos - base), pos)))
        for a in anchors:
            raw = node_raw(bar_rws=bar_rws, w=rw.w, shift=h, starts=(rw.starts[s],), anchors=(a,))
            out.append(choice(rw=rw, head=False, member=m, shift=h, anchors=(a,), raw=raw, own=0))
    return out


def altered_fifth(rw: RunnerWindow, c: Choice) -> bool:
    """Whether *c* opens its window on a fifth member sounding a diminished or augmented fifth over the window's root
    (the slot's raised pitch classes applied, as the render spells them)."""
    slot, m = rw.windows[rw.w].slot, c.raw[0][2]
    pc = sounding_pc(natural_midi=m, slot=slot)
    return c.member == FIFTH and (pc - slot.root_pc) % PIECE_OCTAVE_SEMITONES in _ALTERED_FIFTHS


def admitted(rw: RunnerWindow, c: Choice | None, approved: Mapping[int, tuple[int, int]]) -> bool:
    """R32 (planner_authority.md S12.6): no altered-fifth opening, except where b0 opens that bar on it."""
    return c is not None and (not altered_fifth(rw, c) or approved.get(rw.bar) == (FIFTH, c.shift))


def _live(rw: RunnerWindow, cuts: Mapping[tuple[int, int], Fraction]) -> tuple[Fraction, ...]:
    """The window's statements LINE plans: those starting before a breath's P (BR builds the rest), all without one."""
    cut: Fraction = cuts.get((rw.bar, rw.w), rw.bar_end)
    return tuple(s for s in rw.starts if s < cut)


def _holds_p(rw: RunnerWindow, cuts: Mapping[tuple[int, int], Fraction]) -> bool:
    """An APPROACH window with no statement before P (the fold's build M3: 43 of 47 breaths put P on a downbeat)."""
    cut = cuts.get((rw.bar, rw.w))
    return bool(rw.starts) and not _live(rw, cuts) and cut is not None and rw.bounds[0] <= cut < rw.bounds[1]


def _offer(rw: RunnerWindow, row_of: Callable[[RunnerWindow], tuple[int, ...]],
           cuts: Mapping[tuple[int, int], Fraction], pinned: Mapping[tuple[int, int], tuple[int, int]],
           shifts: tuple[int, ...]) -> dict[str, tuple[int, ...]]:
    """The (row, shifts) a window's first statement is offered: a pinned window its pin alone; an approach window
    with no statement before P its row's first member at shift 0; else its row at the bar's shifts."""
    pin = pinned.get((rw.bar, rw.w))
    if pin is not None:
        return {"row": (pin[0],), "shifts": (pin[1],)}
    if _holds_p(rw, cuts):
        return {"row": row_of(rw)[:1], "shifts": (0,)}
    return {"row": row_of(rw), "shifts": shifts}


def _today(rw: RunnerWindow, c: Choice, s: int) -> bool:
    """Whether later statement *c* (the *s*-th) is today's: its window's rotation anchor for *s*."""
    rot = rotation(rw, c.shift, c.member)
    return c.anchors[0] == rot[s % len(rot)]  # lawcheck: L028 a statement index cycling the rotation's rungs


def line_nodes(*, rws: Sequence[RunnerWindow], row_of: Callable[[RunnerWindow], tuple[int, ...]],
               seats: Mapping[int, BarSeat], zero: frozenset[int], approved: Mapping[int, tuple[int, int]],
               cuts: Mapping[tuple[int, int], Fraction],
               pinned: Mapping[tuple[int, int], tuple[int, int]]) -> list[tuple[Choice, ...]]:
    """One part's LINE nodes in time order (its runner windows, every window of each bar). Under a phrase breath
    (*cuts*: each touched window's P) only the statements starting before P are nodes (design A2 S4.2); an approach
    window with none is ONE candidate, its row's first member at shift 0 (BR.1b's one-seat value, a0's tie-break),
    so the barline into it is priced and the bar keeps one shift (the fold's build M3). A *pinned* window (each
    window a breath touches, until BR's builder filters the candidates: design A2 S10 build M4 (b)) holds today's
    (member, shift) and today's rotation: its node is one candidate per statement, its seams still priced."""
    nodes: list[tuple[Choice, ...]] = []
    for bar in dict.fromkeys(rw.bar for rw in rws):
        bar_rws = tuple(rw for rw in rws if rw.bar == bar)
        assert [rw.w for rw in bar_rws] == list(range(len(bar_rws))), f"runner bar {bar}: windows out of order"
        pins = {pinned[(bar, rw.w)][1] for rw in bar_rws if (bar, rw.w) in pinned}
        shifts: tuple[int, ...] = tuple(pins) if pins else (0,) if bar in zero else admitted_shifts(seat=seats[bar])
        planned = [rw for rw in bar_rws if _live(rw, cuts) or _holds_p(rw, cuts)]
        built = {rw.w: [c if admitted(rw, c, approved) or (bar, rw.w) in pinned else None
                        for c in heads(bar_rws=bar_rws, rw=rw, **_offer(rw, row_of, cuts, pinned, shifts))]
                 for rw in planned}
        held = set.intersection(*({c.shift for c in found if c is not None} for found in built.values())) \
            if built else set()
        for rw in planned:
            first = node_of(rw=rw, s=0, found=[c for c in built[rw.w] if c is not None and c.shift in held])
            nodes.append(first)
            nodes.extend(node_of(rw=rw, s=s, found=[c for c in later(bar_rws=bar_rws, rw=rw, firsts=first, s=s)
                                                    if (bar, rw.w) not in pinned or c is None or _today(rw, c, s)])
                         for s in range(1, len(_live(rw, cuts))) if rw.frame.spec.spun_develop is None)
    return nodes


def plan_line(*, rws: Sequence[RunnerWindow], row_of: Callable[[RunnerWindow], tuple[int, ...]],
              seats: Mapping[int, BarSeat], zero: frozenset[int],
              metre: tuple[int, int], free: frozenset[int], approved: Mapping[int, tuple[int, int]],
              cuts: Mapping[tuple[int, int], Fraction],
              pinned: Mapping[tuple[int, int], tuple[int, int]]) -> list[Choice]:
    """One part's LINE: every statement seam priced, gaps included (S3.2), a breath's free bar joining nothing; altered-
    fifth openings only where b0 (*approved*, the piece's `approved_line`) chooses them (R32)."""
    nodes = line_nodes(rws=rws, row_of=row_of, seats=seats, zero=zero, approved=approved, cuts=cuts, pinned=pinned)
    return solve(nodes=nodes, part=rws[0].part, step=lambda pp, p, c: as_cost(line_step(
        pp, p, c, gap_seams=True, metre=metre, memory=WINDOW_MEMORY, free=free)))

