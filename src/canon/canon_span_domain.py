# Degree convention: 1-based. Duration convention: whole-note units.

"""One SPAN's candidate domain (design section 4.2, spec section 7) -- the cells that fill a
scheduled span, each ordered by its true cost.

The variable is a cell transport: a cell of the vocabulary, a diatonic `step` from the generator's
last note, and -- when one link note would exactly complete the span -- that link (design section
4.2: "a cell may be padded with one link note, never truncated mid-note"). A cell that OVERRUNS the
span is not in the domain; a cell that merely falls short is, and the span takes another after it
(a span is a region, not a one-cell slot -- `canon_span_plan.span_at` carries the measurement).
The domain itself, a phrased canon's role spans included, is `canon_span_lines.domain`.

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
from canon.canon_schedule import SpanSlot
from canon.canon_span_lines import breathes, domain, linked, within_arch  # noqa: F401  (re-exported)
from canon.canon_span_order import ordered_candidates

Candidate = tuple[float, WeaveLine, int, list[Placed]]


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
    entries: list[tuple[float, str, int, tuple]] = [
        (candidate_bound(weights=ctx.weights, seat_distance=seat, in_family=in_family),
         line.name, step, (line, step, seat, in_family))
        for line, step, seat, in_family in domain(ctx=ctx, gen=gen, span=span, budget=budget)]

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
