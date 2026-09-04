# Degree convention: 1-based. Duration convention: whole-note units.

"""The solve CONTEXT and image minting for the canon solver (design section 4.2-4.3).

A candidate extends the generator by one cell placed a diatonic `step` from its last note, padded
by a link note to the end of its scheduled span. Its images are minted directly (the
anchor-corrected fast path, byte-equal to minting the whole generator) so the gate sees exactly
what the render and the invariant will (D008, L017). The candidates for one span, ordered by their
true cost, are `canon_span_domain.span_candidates`; the expensive hard gate stays lazy here.
"""

import dataclasses
from dataclasses import dataclass
from fractions import Fraction

from weave.weave_gate import Band
from weave.weave_note import Placed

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
    schedule: tuple[SpanSlot, ...]   # the MATERIAL span schedule the solver walks (spec section 7):
    #                         one slot per span, carrying its station's key and its drawn cell family
    link_max: Fraction      # the longest LINK note that may pad a cell to its span's end (4.2)
    link_steps: tuple[int, ...]      # the diatonic steps a link may take from the cell's last note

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


def candidate_faults(
    *, ctx: SolveCtx, gen: Generator, images: list[Placed], fixed: list[Placed],
) -> list:
    """The hard faults a candidate's already-minted `images` would make against the fixed notes.
    The images come from `canon_span_domain`, which minted them to cost the candidate, so the gate
    never mints twice."""
    return window_faults(
        fixed=fixed, candidate=images, key=ctx.key_at(gen.total()), metre=ctx.metre,
        compass=ctx.compass, lookback=ctx.lookback)
