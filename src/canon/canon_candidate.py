# Degree convention: 1-based. Duration convention: whole-note units.

"""The solve CONTEXT and image minting for the canon solver (design section 4.2-4.3).

A candidate extends the generator by one cell placed a diatonic `step` from its last note, padded
by a link note to the end of its scheduled span. Its images are minted directly (the
anchor-corrected fast path, byte-equal to minting the whole generator) so the gate sees exactly
what the render and the invariant will (D008, L017). The candidates for one span, ordered by their
true cost, are `canon_span_domain.span_candidates`; the expensive hard gate stays lazy here.
"""

import dataclasses
from dataclasses import dataclass, field
from fractions import Fraction

from weave.weave_gate import Band
from weave.weave_note import Placed

from canon.canon_generator import Generator
from canon.canon_image import images
from canon.canon_image_cache import cached, local_keys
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
    # The per-solve mint cache (canon_image_cache). A mutable dict on a frozen context: it memoises
    # a pure function, so it changes no result -- only how often that function runs. Per solve, so
    # nothing leaks between two solves of different material.
    image_cache: dict = field(default_factory=dict)

    def key_at(self, onset: Fraction) -> str:
        """The local key minting a generator-time onset -- the journey's per-span station key, or the
        home key everywhere for a `single` (one-span) plan."""
        return schedule_key_at(spans=self.spans, onset=onset)


@dataclass(frozen=True)
class GenAnchor:
    """The three facts about the growing generator a candidate's images depend on, SNAPSHOT.

    The search mutates the generator inside its own candidate loop (append, recurse, pop), so a
    LAZILY evaluated candidate must not read the live object: by the time it is evaluated the
    generator has moved on and come back, and depending on that round trip to restore it exactly
    would make the ordering correct by luck rather than by construction. The snapshot also gives the
    mint cache a well-defined key, which a mutable object could not."""

    onset: Fraction        # the generator's length so far -- the candidate's own start
    last_pl: int           # the pitch level the candidate steps from
    open_degree: int       # the generator's opening degree, the images' degree anchor


def anchor_of(gen: Generator) -> GenAnchor:
    """`gen`'s current state as the frozen anchor its candidates mint from."""
    return GenAnchor(onset=gen.total(), last_pl=gen.pitch_levels[-1], open_degree=gen.degrees[0])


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


def cell_images(*, ctx: SolveCtx, anchor: GenAnchor, cell: WeaveLine, step: int) -> list[Placed]:
    """The images of `cell` appended at diatonic `step`, without re-minting the generator. The map
    folds the generator's onset into the delay and its contour + degree anchor into the level, so
    these notes equal the whole-generator mint. The CONTOUR anchor's sign flips under inversion (the
    mirror runs the image the other way) -- per image voice, since voices may differ in sense; the
    degree anchor (a seat-base reconciliation, outside the mirror) does not. The fast path assumes
    scale 1 and no reverse; a time map (Stage 5) must re-mint the whole line.

    Minted at generator base ZERO and shifted by the anchor's onset, so the same cell at the same
    offset is minted once per solve however many nodes offer it (`canon_image_cache`, keyed on the
    LINE -- a link-padded cell's pad is the span's own room, so its name does not determine its
    durations). The local KEYS each note falls in are part of the cache key, so a journey canon
    stays exact rather than merely fast."""
    contour_off: int = anchor.last_pl + step
    deg_off: int = anchor.open_degree - cell.degrees[0]
    keys: tuple[str, ...] = local_keys(cell=cell, key_at=ctx.key_at, gen_base=anchor.onset)
    at_base = lambda local: ctx.key_at(anchor.onset + local)   # noqa: E731 -- the mint's key reader
    placed: list[Placed] = []
    for v in ctx.spec.voices:
        if v.kind != "image":
            continue
        assert v.map.scale == 1 and not v.map.reverse, (
            "the cell-image fast path is exact only for a scale-1, non-reverse map; a time-scaled "
            "or crab image (Stage 5) must re-mint the whole generator line, not append a cell")
        level: int = deg_off + (-contour_off if v.map.inversion else contour_off)
        m = dataclasses.replace(v.map, level=v.map.level + level)
        placed += cached(
            store=ctx.image_cache, voice=v.voice, cell=cell, level=level, keys=keys,
            shift=anchor.onset,
            mint=lambda m=m, v=v: images(
                line=cell, key=ctx.key, seat_octave=ctx.seats[v.voice], m=m, voice=v.voice,
                span=cell.total, role="dux", body_end=None, key_at=at_base,
                gen_base=Fraction(0)))
    return placed


def candidate_faults(
    *, ctx: SolveCtx, anchor: GenAnchor, images: list[Placed], fixed: list[Placed],
) -> list:
    """The hard faults a candidate's already-minted `images` would make against the fixed notes.
    The images come from `canon_span_domain`, which minted them to cost the candidate, so the gate
    never mints twice."""
    return window_faults(
        fixed=fixed, candidate=images, key=ctx.key_at(anchor.onset), metre=ctx.metre,
        compass=ctx.compass, lookback=ctx.lookback)
