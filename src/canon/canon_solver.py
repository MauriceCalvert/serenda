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
from canon.canon_rhythm import leading_fast, trailing_fast
from canon.canon_solution import CanonSolution
from weave.weave_line import WeaveLine


def _breathes(*, ctx: SolveCtx, gen: Generator, cell: WeaveLine) -> bool:
    """True iff appending `cell` keeps the dux's fast run within the breathing cap (design 11.5): a
    run of more than `max_fast_run` consecutive fast notes across the seam is refused, so a longer
    note must break every fast passage and the offset voices attack apart (Bach's staggered canon
    surface). `max_fast_run` 0 disables it (the octave canon, byte-unchanged)."""
    cap: int = ctx.spec.solver.max_fast_run
    if not cap:
        return True
    return trailing_fast(gen.durations) + leading_fast(cell.durations) <= cap


def _within_arch(*, ctx: SolveCtx, gen: Generator, cell: WeaveLine, step: int) -> bool:
    """True iff appending `cell` a diatonic `step` on keeps the dux inside its register ARCH (design
    section 6): no note drifts beyond +-arch_span of the target register. Without it the cell-walk
    wanders monotonically to the compass extreme -- and, mirrored, drives an inversion follower to the
    instrument's shrill top (the root of the too-high follower, not a post-hoc clamp)."""
    off: int = gen.pitch_levels[-1] + step
    lo: int = off + min(cell.pitch_levels)
    hi: int = off + max(cell.pitch_levels)
    return ctx.target_pl - ctx.arch_span <= lo and hi <= ctx.target_pl + ctx.arch_span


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
        if not _within_arch(ctx=ctx, gen=gen, cell=cell, step=step):
            continue
        if not _breathes(ctx=ctx, gen=gen, cell=cell):
            continue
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
