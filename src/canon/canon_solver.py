# Duration convention: whole-note units.

"""The canon search (spec section 10, design section 4.4): depth-first over the generator's
SCHEDULED SPANS, one cell transport per span, candidates by ascending cost, forward-checked by the
window gate, backtracking on an empty domain, bounded by the node budget (an honest refusal ->
None, the caller redraws). Deterministic (the one RNG is the planner's span schedule and the
subject draw, A005). The solver never edits a pitch: every image is minted by `canon_image` (D008),
so the derivation invariant holds by construction.

The span walk is the whole point. The Stage-2 engine deferred the span schedule and grew the
generator cell by cell until the body was full, ordering candidates by a cost that read one integer
over a constraint field periodic in the canon distance -- a memoryless walk over a periodic field,
hence a finite-state machine, hence a limit cycle, and the dux repeated itself verbatim (design
section 11.7, finding #0349). Walking the schedule makes the search's state include WHERE in the
body it stands, which is what a cost alone can never supply.
"""

from canon.canon_candidate import SolveCtx, candidate_faults, image_notes
from canon.canon_generator import Generator
from canon.canon_solution import CanonSolution
from canon.canon_span_domain import span_candidates
from canon.canon_span_plan import span_at
from weave.weave_line import WeaveLine


def _extend(*, ctx: SolveCtx, gen: Generator, counter: list[int]) -> bool:
    """Grow the generator through its scheduled spans until it fills the body; True on success,
    False on a dead end or an exhausted budget. Forward-checking DFS: the current span's candidates
    in true-cost order, the gate run lazily on each until one is clean and leads to a full
    solution. A span is a REGION -- one or more cells fill it, the last optionally link-padded to
    its end -- so the schedule adds no length equality to satisfy, only a preferred family that
    changes with position."""
    if gen.total() >= ctx.body_end:
        return True
    if counter[0] >= ctx.node_budget:
        return False
    counter[0] += 1
    fixed = image_notes(ctx=ctx, gen_line=gen.line(), body_end=None)
    span = span_at(schedule=ctx.schedule, onset=gen.total())
    for _cost, line, step, images in span_candidates(ctx=ctx, gen=gen, span=span, fixed=fixed):
        if candidate_faults(ctx=ctx, gen=gen, images=images, fixed=fixed):
            continue
        added = gen.append_cell(cell=line, step=step)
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
