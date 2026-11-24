# Degree convention: 1-based. Duration convention: whole-note units.

"""One SPAN's candidate domain (design section 4.2, spec section 7) -- the cells that fill a
scheduled span, each ordered by its true cost.

The variable is a cell transport: a cell of the vocabulary, a diatonic `step` from the generator's
last note, and -- when one link note would exactly complete the span -- that link (design section
4.2: "a cell may be padded with one link note, never truncated mid-note"). A cell that OVERRUNS the
span is not in the domain; a cell that merely falls short is, and the span takes another after it
(a span is a region, not a one-cell slot -- `canon_span_plan.span_at` carries the measurement).

Cost is the spec's own (`canon_cost.candidate_cost`) with its soft counts actually measured, which
the Stage-2 engine hardcoded to zero -- so `w_clash`, the largest weight, ordered nothing. Ordering
is by TRUE cost; the expensive hard gate stays lazy in the solver, run in that order, which is
design section 4.4's "candidates by ascending cost, forward-checked".

The COSTING is lazy too (`canon_span_order`). Only the clash term needs the minted images; the arch
and fidelity terms are a lower bound on the total, so a candidate waits in a heap under that bound
and is minted and measured only when the bound alone brings it to the front. The search takes the
first clean candidate almost always, so a few dozen of the one-to-three thousand are ever evaluated.
The yielded ORDER is identical to the full sort, ties included -- which is what makes this a
determinism change and not a musical one.
"""

from fractions import Fraction
from itertools import combinations
from typing import Iterator

from checker.piece_checker_parallels import find_pair_parallels
from common.domain import Note
from weave.weave_line import WeaveLine
from weave.weave_note import Placed, to_notes

from canon.canon_candidate import GenAnchor, SolveCtx, anchor_of, cell_images
from canon.canon_cost import candidate_bound, candidate_cost
from canon.canon_gate import VerticalWindow, soft_counts, vertical_window
from canon.canon_generator import Generator
from canon.canon_rhythm import leading_fast, trailing_fast
from canon.canon_schedule import SpanSlot
from canon.canon_span_order import ordered_candidates
from canon.canon_vocab import cell_family

_DEGREES_PER_OCTAVE: int = 7

Candidate = tuple[float, WeaveLine, int, list[Placed]]


def linked(*, cell: WeaveLine, step: int, pad: Fraction) -> WeaveLine:
    """`cell` extended by one link note a diatonic `step` from its last, lasting `pad`. The link is
    what lets a repeated cell re-enter at a NEW pitch level next span -- a figure SEQUENCED rather
    than merely restated, which is what the corpus separates a real canon leader by (11.7)."""
    pl: int = cell.pitch_levels[-1] + step
    # The link note itself is LEGATO -- it exists to carry the line into the next span, and a link
    # that stopped short would put a rest where the cell's own breath is not (Stage A2).
    sounding = None if cell.sounding is None else cell.sounding + (pad,)
    return WeaveLine(
        cell.degrees + (((cell.degrees[0] - 1 + pl) % _DEGREES_PER_OCTAVE) + 1,),
        cell.durations + (pad,), cell.pitch_levels + (pl,), f"{cell.name}~{step:+d}", sounding)


def within_arch(*, ctx: SolveCtx, gen: Generator, cell: WeaveLine, step: int) -> bool:
    """True iff appending `cell` a diatonic `step` on keeps the dux inside its register ARCH (design
    section 6): no note drifts beyond +-arch_span of the target register. Without it the cell-walk
    wanders monotonically to the compass extreme -- and, mirrored, drives an inversion follower to
    the instrument's shrill top (the root of the too-high follower, not a post-hoc clamp)."""
    off: int = gen.pitch_levels[-1] + step
    return (ctx.target_pl - ctx.arch_span <= off + min(cell.pitch_levels)
            and off + max(cell.pitch_levels) <= ctx.target_pl + ctx.arch_span)


def breathes(*, ctx: SolveCtx, gen: Generator, cell: WeaveLine) -> bool:
    """True iff appending `cell` keeps the dux's fast run within the breathing cap (design 11.5): a
    run of more than `max_fast_run` consecutive fast notes across the seam is refused, so a longer
    note must break every fast passage and the offset voices attack apart. Cap 0 disables it."""
    cap: int = ctx.spec.solver.max_fast_run
    return not cap or trailing_fast(gen.durations) + leading_fast(cell.durations) <= cap


def _lines_for(*, ctx: SolveCtx, cell: WeaveLine, budget: Fraction) -> list[WeaveLine]:
    """The cell as it may fill `budget`, the room left in its span. Bare whenever it fits; ALSO
    padded by one link note per admissible link step when the link is exactly what completes the
    span (design section 4.2: "a cell may be padded with one link note, never truncated
    mid-note"). Empty when the cell overruns the span."""
    pad: Fraction = budget - cell.total
    if pad < 0:
        return []
    if pad == 0 or pad > ctx.link_max:
        return [cell]
    return [cell, *(linked(cell=cell, step=s, pad=pad) for s in ctx.link_steps)]


def _parallel_cost(
    *, ctx: SolveCtx, fixed: list[Placed], images: list[Placed],
) -> int:
    """Count realised perfect parallels in an accompanied canon's local window."""
    if not any(voice.kind == "free" for voice in ctx.spec.voices) or not images:
        return 0
    start: Fraction = min(note.onset for note in images) - ctx.lookback
    end: Fraction = max(note.off for note in images)
    notes = to_notes(
        [note for note in fixed if note.off > start and note.onset < end] + images,
        ctx.key,
    )
    by_voice: dict[int, list[Note]] = {}
    for note in notes:
        by_voice.setdefault(note.voice, []).append(note)
    return sum(
        len(find_pair_parallels(a_notes=left, b_notes=right))
        for left, right in combinations(by_voice.values(), 2)
    )


def span_candidates(
    *, ctx: SolveCtx, gen: Generator, span: SpanSlot, fixed: list[Placed],
) -> Iterator[Candidate]:
    """Every `(cost, line, step, images)` filling `span`, yielded by ascending true cost.

    The domain (which cells, which links, which steps survive the arch and breathing filters) is
    built eagerly -- those tests are arithmetic on the line. The COST is not: minting a candidate's
    images and counting its soft clashes against the fixed notes is the expensive part, and the
    search takes the first clean candidate almost always. So each candidate is queued under
    `candidate_bound` and evaluated only when that bound brings it to the front; the order is the
    full sort's, exactly (`canon_span_order`). The minted images ride along so the solver's gate
    never re-mints them."""
    anchor: GenAnchor = anchor_of(gen)
    budget: Fraction = span.end - anchor.onset
    # Indexed ONCE for the whole span, then bisected per candidate note: `soft_counts` is the
    # solve's hot loop and it used to walk this whole list twice for every note of every
    # candidate (canon_breathing P3b). The notes are the minted `Placed` themselves -- the gate
    # reads only pitch/onset/duration/voice, so converting each candidate to `Note` first bought
    # nothing and allocated per image note per node.
    near: VerticalWindow = vertical_window(
        _near(ctx=ctx, fixed=fixed, start=anchor.onset, end=span.end))
    entries: list[tuple[float, str, int, tuple]] = []
    for cell in ctx.vocab:
        in_family: bool = cell_family(cell.name) == span.family
        for line in _lines_for(ctx=ctx, cell=cell, budget=budget):
            for step in ctx.steps:
                if not within_arch(ctx=ctx, gen=gen, cell=line, step=step):
                    continue
                if not breathes(ctx=ctx, gen=gen, cell=line):
                    continue
                seat: int = abs(anchor.last_pl + step - ctx.target_pl)
                entries.append((
                    candidate_bound(weights=ctx.weights, seat_distance=seat, in_family=in_family),
                    line.name, step, (line, step, seat, in_family)))

    def _evaluate(payload: tuple) -> tuple[float, list[Placed]]:
        line, step, seat, in_family = payload
        images = cell_images(ctx=ctx, anchor=anchor, cell=line, step=step)
        soft, unisons = soft_counts(candidate=images, window=near, metre=ctx.metre)
        return candidate_cost(
            weights=ctx.weights, soft_clashes=soft, unisons=unisons, seat_distance=seat,
            in_family=in_family), images

    for cost, payload, images in ordered_candidates(entries=entries, evaluate=_evaluate):
        if not _parallel_cost(ctx=ctx, fixed=fixed, images=images):
            yield cost, payload[0], payload[1], images


def _near(*, ctx: SolveCtx, fixed: list[Placed], start: Fraction, end: Fraction) -> list[Placed]:
    """The fixed notes sounding anywhere under this span's candidates. Every candidate starts at
    `start` and none may pass `end`, so `[start + min delay, end + max delay)` covers every one of
    their images -- a superset of any single candidate's own window, and `_clashes` filters again
    per note, so the counts are identical to windowing each candidate exactly. Computed once per
    span instead of once per candidate: the same answer, a fraction of the work."""
    delays = [v.map.delay for v in ctx.spec.voices if v.kind == "image"]
    lo: Fraction = start + min(delays)
    hi: Fraction = end + max(delays)
    return [p for p in fixed if p.off > lo and p.onset < hi]
