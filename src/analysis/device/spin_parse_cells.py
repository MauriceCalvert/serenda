"""The spin parser's CELL operations: the head's cell stated again, and a fresh cell stated in sequence
(subject_quality_first.md P4; operator ruling R4, 2026-09-29). The figure operations are `spin_parse_figures`;
the segmentation that chooses among both is `spin_parse`.

The head's CELL is its intervals (zeros kept: this reads what Bach wrote). "Stated in sequence" is
theory.cell_sequence's one rule, so the parser, the listener-fault ledger and the library composer's refusal
cannot disagree about it: consecutive blocks at one constant transposition, a block whose seam continues a
stepwise cell in its own direction being RUN continuation, never a statement. A restatement of the head's
material is refused on that same test at its own entry seam: C D E then F G A is a scale going on.

- seq / inv: the head cell, or its mirror, stated once or more (an all-zero cell has no mirror);
- retro: the head's notes backwards (retrograde) or backwards and mirrored (retro_inversion), for a head
  that is not its own retrograde;
- seq_mod: the head cell or its mirror with its contour kept and ONE interval moved a step, or every
  interval doubled -- the two modifications the library composer authors (the design probe also took x3
  and halving, which read BWV 786's F# B F#, a leap to a fourth and back, as its neighbour head x3);
- frag: a sub-cell of the head cell (2 intervals or more, shorter than the head's, not all zeros), stated
  once or more;
- seq_new: a FRESH cell of 2 to 4 intervals (never the head's cell or its mirror, never containing a zero)
  stated twice or more. Its KIND is what the composer can author: run, neighbour (2 intervals, turning),
  turn (stepwise, turning, spanning a third) -- or other, measured and never authored.
"""
from collections.abc import Sequence

from analysis.device.spin_parse_figures import Candidate, Params
from theory.cell_sequence import CELL_SIZES, chained_statements, continues_run, diffs, statements_in_sequence

_STRETCH: int = 2   # the factor a scaled restatement stretches the cell by
_STEP: int = 1
_TURN_SPAN: int = 2


def _mirror(cell: Sequence[int]) -> list[int]:
    return [-x for x in cell]


def _restatements(p: Sequence[int], i: int, cell: Sequence[int]) -> int:
    """How many consecutive statements of *cell* begin at note *i*, none if its entry seam continues it."""
    return 0 if continues_run(cell, p[i] - p[i - 1]) else statements_in_sequence(p, i, cell)


def _statement_params(p: Sequence[int], i: int, width: int, n: int) -> Params:
    """A restatement's count and its transposition from the head; past one statement, the constant
    transposition between its statements too."""
    params: Params = {"statements": n, "step": p[i] - p[0]}
    return params if n == 1 else {**params, "then": p[i + width] - p[i]}


def _restated(p: Sequence[int], i: int, head: list[int]) -> list[Candidate]:
    """seq and inv segments starting on note *i*, one per number of statements (an all-zero head has no
    mirror)."""
    width: int = len(head) + 1
    cells: list[tuple[str, list[int]]] = [("seq", head), ("inv", _mirror(head))] if any(head) else [("seq", head)]
    return [(operation, i + n * width - 1, _statement_params(p, i, width, n))
            for operation, cell in cells for n in range(1, _restatements(p, i, cell) + 1)]


def _modified(segment: list[int], head: list[int]) -> Params | None:
    """How *segment* restates the head cell or its mirror with one interval moved a step, or scaled; None
    when it does neither."""
    for of, ref in (("seq", head), ("inv", _mirror(head))):
        moved: list[int] = [a - b for a, b in zip(segment, ref)]
        contour: bool = any(ref) and all((a > 0) - (a < 0) == (b > 0) - (b < 0) for a, b in zip(segment, ref))
        one: bool = sum(1 for m in moved if m) == 1 and max(abs(m) for m in moved) == _STEP
        scaled: bool = segment == [_STRETCH * b for b in ref]
        if contour and (one or scaled):
            return {"of": of, "how": "one" if one else "scaled"}
    return None


def _retro_or_modified(p: Sequence[int], i: int, head: list[int]) -> list[Candidate]:
    """The retro or seq_mod segment of the head's length starting on note *i*, if there is one."""
    last: int = i + len(head)
    segment: list[int] = diffs(p[i:last + 1])
    backwards: list[int] = head[::-1]
    if last >= len(p) or segment in (head, _mirror(head)):
        return []
    if backwards != head and segment in (_mirror(backwards), backwards):
        return [("retro", last, {"form": "retrograde" if segment == _mirror(backwards) else "retro_inversion"})]
    how: Params | None = _modified(segment, head)
    return [] if how is None else [("seq_mod", last, how)]


def _fragments(p: Sequence[int], i: int, head: list[int]) -> list[Candidate]:
    """frag segments starting on note *i*: every sub-cell of the head cell, stated once or more."""
    subs = [(at, head[at:at + size]) for size in range(min(CELL_SIZES), len(head))
            for at in range(len(head) - size + 1) if any(head[at:at + size])]
    return [("frag", i + n * (len(sub) + 1) - 1, {"length": len(sub), "at": at, "statements": n})
            for at, sub in subs for n in range(1, _restatements(p, i, sub) + 1)]


def _kind(cell: list[int]) -> str:
    """What the composer could author the fresh cell as: run, neighbour, turn, or other."""
    levels: list[int] = [sum(cell[:k]) for k in range(len(cell) + 1)]
    stepwise: bool = all(abs(x) == _STEP for x in cell)
    if stepwise and len(set(cell)) == 1:
        return "run"
    if stepwise and len(cell) == min(CELL_SIZES):
        return "neighbour"
    return "turn" if stepwise and max(levels) - min(levels) == _TURN_SPAN else "other"


def _fresh(p: Sequence[int], i: int, head: list[int]) -> list[Candidate]:
    """seq_new segments starting on note *i*: every fresh cell stated twice or more."""
    blocks: list[list[int]] = [diffs(p[i:i + size + 1]) for size in CELL_SIZES if i + size < len(p)]
    cells: list[list[int]] = [c for c in blocks if 0 not in c and c not in (head, _mirror(head))]
    return [("seq_new", i + n * (len(cell) + 1) - 1,
             {"length": len(cell), "step": p[i + len(cell) + 1] - p[i], "statements": n, "kind": _kind(cell)})
            for cell in cells for n in range(2, chained_statements(p, i, cell) + 1)]


def cell_candidates(p: Sequence[int], h: int, i: int) -> list[Candidate]:
    """Every cell-operation segment starting on note *i* after an *h*-note head, in the parser's tie order."""
    head: list[int] = diffs(p[:h])
    return _restated(p, i, head) + _retro_or_modified(p, i, head) + _fragments(p, i, head) + _fresh(p, i, head)
