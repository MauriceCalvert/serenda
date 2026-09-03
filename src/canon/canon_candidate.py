# Degree convention: 1-based. Duration convention: whole-note units.

"""Candidate enumeration and the window check for the canon solver (design section 4.2-4.3).

A candidate extends the generator by one cell placed a diatonic `step` from its last note.
Candidates are ordered by a CHEAP cost (register excursion, head fidelity) so the DFS
forward-checks the promising ones first and runs the gate lazily; a candidate's images are
minted directly (the anchor-corrected fast path, byte-equal to minting the whole generator)
so the gate sees exactly what the render and the invariant will (D008, L017).
"""

import dataclasses
from dataclasses import dataclass
from fractions import Fraction

from weave.weave_gate import Band
from weave.weave_note import Placed

from canon.canon_cost import candidate_cost
from canon.canon_generator import Generator
from canon.canon_image import images
from canon.canon_schedule import SpanSlot, key_at as schedule_key_at
from canon.canon_window import window_faults
from common.domain_canon import CanonSpec, SolverWeights
from weave.weave_line import WeaveLine


@dataclass(frozen=True)
class SolveCtx:
    """Everything the search reads but never mutates."""

    spec: CanonSpec
    key: str
    metre: tuple[int, int]
    compass: dict[int, Band]
    seats: dict[int, int]
    vocab: tuple[WeaveLine, ...]
    steps: tuple[int, ...]
    weights: SolverWeights
    lookback: Fraction
    body_end: Fraction
    node_budget: int
    target_pl: int
    arch_span: int          # the register ARCH: the dux stays within +-arch_span of target_pl, so it
    #                         cannot drift monotonically out of its register (design section 6)
    spans: tuple[SpanSlot, ...]   # the harmonic-journey key schedule (design 11.3); one span == single

    def key_at(self, onset: Fraction) -> str:
        """The local key minting a generator-time onset -- the journey's per-span station key, or the
        home key everywhere for a `single` (one-span) plan."""
        return schedule_key_at(spans=self.spans, onset=onset)


def image_notes(*, ctx: SolveCtx, gen_line: WeaveLine, body_end: Fraction | None) -> list[Placed]:
    """Every image voice's notes for the whole generator line (the fixed set, per node)."""
    placed: list[Placed] = []
    for v in ctx.spec.voices:
        if v.kind != "image":
            continue
        placed += images(line=gen_line, key=ctx.key, seat_octave=ctx.seats[v.voice], m=v.map,
                         voice=v.voice, span=gen_line.total, role="dux", body_end=body_end,
                         key_at=ctx.key_at)
    return placed


def cell_images(*, ctx: SolveCtx, gen: Generator, cell: WeaveLine, step: int) -> list[Placed]:
    """The images of `cell` appended at diatonic `step`, without re-minting the generator. The map
    folds the generator's onset into the delay and its contour + degree anchor into the level, so
    these notes equal the whole-generator mint. The CONTOUR anchor's sign flips under inversion (the
    mirror runs the image the other way) -- per image voice, since voices may differ in sense; the
    degree anchor (a seat-base reconciliation, outside the mirror) does not. The fast path assumes
    scale 1 and no reverse; a time map (Stage 5) must re-mint the whole line."""
    g_onset: Fraction = gen.total()
    contour_off: int = gen.pitch_levels[-1] + step
    deg_off: int = gen.degrees[0] - cell.degrees[0]
    placed: list[Placed] = []
    for v in ctx.spec.voices:
        if v.kind != "image":
            continue
        assert v.map.scale == 1 and not v.map.reverse, (
            "the cell-image fast path is exact only for a scale-1, non-reverse map; a time-scaled "
            "or crab image (Stage 5) must re-mint the whole generator line, not append a cell")
        anchor: int = deg_off + (-contour_off if v.map.inversion else contour_off)
        m = dataclasses.replace(v.map, delay=v.map.delay + g_onset, level=v.map.level + anchor)
        placed += images(line=cell, key=ctx.key, seat_octave=ctx.seats[v.voice], m=m,
                         voice=v.voice, span=cell.total, role="dux", body_end=None,
                         key_at=ctx.key_at, gen_base=g_onset)
    return placed


def ordered_candidates(*, ctx: SolveCtx, gen: Generator) -> list[tuple[float, WeaveLine, int]]:
    """Every (cell, step) by ascending cheap cost -- the order the DFS forward-checks."""
    last_pl: int = gen.pitch_levels[-1]
    out: list[tuple[float, WeaveLine, int]] = []
    for cell in ctx.vocab:
        is_head = "[0:" in cell.name
        for step in ctx.steps:
            cost = candidate_cost(
                weights=ctx.weights, soft_clashes=0, unisons=0,
                seat_distance=abs(last_pl + step - ctx.target_pl), is_head=is_head)
            out.append((cost, cell, step))
    out.sort(key=lambda t: (t[0], t[1].name, t[2]))
    return out


def cell_faults(
    *, ctx: SolveCtx, gen: Generator, cell: WeaveLine, step: int, fixed: list[Placed],
) -> list:
    """The hard faults appending `cell` at `step` would make against the fixed notes."""
    return window_faults(
        fixed=fixed, candidate=cell_images(ctx=ctx, gen=gen, cell=cell, step=step),
        key=ctx.key_at(gen.total()), metre=ctx.metre, compass=ctx.compass, lookback=ctx.lookback)
