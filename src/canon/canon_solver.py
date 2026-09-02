# Duration convention: whole-note units.

"""The canon search (spec section 10, design section 4.4): depth-first over the generator's
continuation cells, candidates by ascending cost, forward-checked by the window gate,
backtracking on an empty domain, bounded by the node budget (an honest refusal -> None, the
caller redraws). Deterministic (Stage 2 defers the span-schedule RNG). The solver never
edits a pitch: every image is minted by `canon_image` (D008), so the derivation invariant
holds by construction.
"""

from canon.canon_candidate import (
    SolveCtx, cell_faults, image_notes, ordered_candidates,
)
from canon.canon_generator import Generator
from canon.canon_solution import CanonSolution
from weave.weave_line import WeaveLine


def _extend(*, ctx: SolveCtx, gen: Generator, counter: list[int]) -> bool:
    """Grow the generator until it fills the body; True on success, False on a dead end or
    an exhausted budget. Forward-checking DFS: candidates in cheap-cost order, the gate run
    lazily on each until one is clean and leads to a full solution."""
    if gen.total() >= ctx.body_end:
        return True
    if counter[0] >= ctx.node_budget:
        return False
    counter[0] += 1
    fixed = image_notes(ctx=ctx, gen_line=gen.line(), body_end=None)
    for _cost, cell, step in ordered_candidates(ctx=ctx, gen=gen):
        if cell_faults(ctx=ctx, gen=gen, cell=cell, step=step, fixed=fixed):
            continue
        added = gen.append_cell(cell=cell, step=step)
        if _extend(ctx=ctx, gen=gen, counter=counter):
            return True
        gen.pop(added)
    return False


def solve(*, ctx: SolveCtx, subject: WeaveLine) -> CanonSolution | None:
    """The strict-body canon for `subject`, or None when the budget refuses (the draw then
    tries the next subject)."""
    gen = Generator.opening(subject)
    counter: list[int] = [0]
    if not _extend(ctx=ctx, gen=gen, counter=counter):
        return None
    gen_line: WeaveLine = gen.line("G")
    placed = image_notes(ctx=ctx, gen_line=gen_line, body_end=ctx.body_end)
    return CanonSolution(
        generators={ctx.spec.generators[0].id: gen_line}, seats=dict(ctx.seats),
        placed=tuple(placed), nodes=counter[0],
    )
