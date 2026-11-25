# Degree convention: 1-based. Duration convention: whole-note units.

"""One span's DOMAIN -- every `(line, step)` that may fill it, before any cost is measured
(design section 4.2; section 11.14 for the role spans).

A drawn span takes any cell of the vocabulary, bare or padded by one link note to the span's
end. A ROLE span of a phrased canon takes a fixed domain instead, because the plan has already
decided what sounds there:

  * `subject`: the whole subject, restated at a station arrival on its own opening degree.
  * `head`: a head-family cell opening an interior phrase on a stable degree at its target.
  * `cadence`: one cell followed by a held arrival of at least `cadence_hold` of the bar,
    reached by a link step and landing on a `stable_degrees` degree of the local key.

The two ENTRY roles (`subject`, `head`) are placed by the plan, not stepped from the previous note:
the plan decides where a phrase begins, and the line between entries flows by step as before.

The register arch and the seat both read the span's own target (`SpanSlot.target_pl`, offset
from the context's), so a phrased canon moves its register by phrase while a drawn schedule,
whose targets are all 0, reads the fixed target it always did. Pure.
"""

from fractions import Fraction
from typing import Iterator

from canon.canon_candidate import SolveCtx
from canon.canon_generator import Generator
from canon.canon_rhythm import leading_fast, trailing_fast
from canon.canon_schedule import SpanSlot
from canon.canon_vocab import cell_family
from common.constants import NOTE_LETTERS
from theory.chord_letters import letter_degree
from weave.weave_line import WeaveLine

_DEGREES_PER_OCTAVE: int = 7
# A subject return offers its two nearest octaves of the entry degree, the near one first.
_SUBJECT_OCTAVES: int = 2

# (line, step, seat distance, in family) -- one domain entry, its cost not yet measured.
Entry = tuple[WeaveLine, int, int, bool]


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


def within_arch(*, ctx: SolveCtx, gen: Generator, cell: WeaveLine, step: int, target: int) -> bool:
    """True iff appending `cell` a diatonic `step` on keeps the dux inside its register ARCH (design
    section 6): no note drifts beyond +-arch_span of the span's target. Without it the cell-walk
    wanders monotonically to the compass extreme -- and, mirrored, drives an inversion follower to
    the instrument's shrill top (the root of the too-high follower, not a post-hoc clamp)."""
    off: int = gen.pitch_levels[-1] + step
    return (target - ctx.arch_span <= off + min(cell.pitch_levels)
            and off + max(cell.pitch_levels) <= target + ctx.arch_span)


def breathes(*, ctx: SolveCtx, gen: Generator, cell: WeaveLine) -> bool:
    """True iff appending `cell` keeps the dux's fast run within the breathing cap (design 11.5): a
    run of more than `max_fast_run` consecutive fast notes across the seam is refused, so a longer
    note must break every fast passage and the offset voices attack apart. Cap 0 disables it."""
    cap: int = ctx.spec.solver.max_fast_run
    return not cap or trailing_fast(gen.durations) + leading_fast(cell.durations) <= cap


def _drawn(*, ctx: SolveCtx, span: SpanSlot, budget: Fraction) -> Iterator[tuple[WeaveLine, bool]]:
    """A drawn span's lines: every cell bare whenever it fits, ALSO padded by one link note per
    admissible link step when the link is exactly what completes the span (design section 4.2:
    "a cell may be padded with one link note, never truncated mid-note")."""
    for cell in ctx.vocab:
        in_family: bool = cell_family(cell.name) == span.family
        pad: Fraction = budget - cell.total
        if pad < 0:
            continue
        yield cell, in_family
        if 0 < pad <= ctx.link_max:
            for s in ctx.link_steps:
                yield linked(cell=cell, step=s, pad=pad), in_family


def _cadence(*, ctx: SolveCtx, span: SpanSlot, budget: Fraction) -> Iterator[tuple[WeaveLine, bool]]:
    """A cadence bar's lines: a cell, then a held arrival of at least the phrasing's hold."""
    assert ctx.spec.phrasing is not None, "a cadence span needs the preset's phrasing"
    hold: Fraction = ctx.spec.phrasing.cadence_hold * (span.end - span.start)
    for cell in ctx.vocab:
        pad: Fraction = budget - cell.total
        if pad >= hold:
            for s in ctx.link_steps:
                yield linked(cell=cell, step=s, pad=pad), True


def _lines(*, ctx: SolveCtx, span: SpanSlot, budget: Fraction) -> Iterator[tuple[WeaveLine, bool]]:
    """The span's lines by its role."""
    if span.role == "subject":
        assert ctx.subject is not None and ctx.subject.total == budget, (
            f"a subject span of {budget} whole notes must restate the whole subject "
            f"({None if ctx.subject is None else ctx.subject.total})")
        return iter(((ctx.subject, True),))
    if span.role == "cadence":
        return _cadence(ctx=ctx, span=span, budget=budget)
    if span.role == "head":
        return ((line, True) for line, in_family in _drawn(ctx=ctx, span=span, budget=budget)
                if in_family)
    assert not span.role, f"unknown canon span role {span.role!r}"
    return _drawn(ctx=ctx, span=span, budget=budget)


def _degree(*, ctx: SolveCtx, gen: Generator, span: SpanSlot, pl: int) -> int:
    """The degree an absolute pitch level sounds in the span's LOCAL key.

    The dux's degrees are HOME-lattice degrees: a journey station inflects the home lattice with
    the local key's accidentals and never re-roots it (`canon_image._region_tables`). So in a
    B-flat station over G minor, home degree 1 is still G. The local degree is therefore counted
    from the station tonic's own home degree. The first build counted from the home tonic, and
    its B-flat return restated the subject in G minor (canon_engine.md section 11.14)."""
    home: int = ((gen.degrees[0] - 1 + pl) % _DEGREES_PER_OCTAVE) + 1
    tonic: int = letter_degree(letter=NOTE_LETTERS.index(span.key[0]), local_key=ctx.key)
    return (home - tonic) % _DEGREES_PER_OCTAVE + 1  # lawcheck: L028 a diatonic-degree wrap


def _steps(*, ctx: SolveCtx, gen: Generator, span: SpanSlot, target: int) -> tuple[int, ...]:
    """The steps a span's first note may take from the dux's last note. A drawn or cadence span
    moves by the context's steps. A planned ENTRY is placed by the plan instead (section 11.14):
    a subject return on the subject's own opening degree, at the octave nearest the target and then
    the other side's; a phrase head on a stable degree within `entry_reach` of the target, nearest
    first. The step is whatever interval reaches it; the arch and the gate still judge it."""
    if span.role not in ("subject", "head"):
        return ctx.steps
    assert ctx.spec.phrasing is not None, "a planned entry needs the preset's phrasing"
    if span.role == "subject":
        # The subject opens on home degree `gen.degrees[0]`, which is that same degree of the home
        # key; its return sounds the same degree of the local key.
        reach, wanted = _DEGREES_PER_OCTAVE, (gen.degrees[0],)
    else:
        reach, wanted = ctx.spec.phrasing.entry_reach, ctx.spec.phrasing.stable_degrees
    entries = sorted((pl for pl in range(target - reach, target + reach + 1)
                      if _degree(ctx=ctx, gen=gen, span=span, pl=pl) in wanted),
                     key=lambda pl: (abs(pl - target), pl))
    if span.role == "subject":
        entries = entries[:_SUBJECT_OCTAVES]
    return tuple(pl - gen.pitch_levels[-1] for pl in entries)


def _lands(*, ctx: SolveCtx, gen: Generator, line: WeaveLine, step: int, span: SpanSlot) -> bool:
    """True unless a cadence's held arrival would sound off the stable degrees."""
    if span.role != "cadence":
        return True
    assert ctx.spec.phrasing is not None, "a cadence span needs the preset's phrasing"
    pl: int = gen.pitch_levels[-1] + step + line.pitch_levels[-1]
    return _degree(ctx=ctx, gen=gen, span=span, pl=pl) in ctx.spec.phrasing.stable_degrees


def domain(*, ctx: SolveCtx, gen: Generator, span: SpanSlot, budget: Fraction) -> list[Entry]:
    """Every entry filling `budget` of `span` that keeps the arch, breathes and lands."""
    target: int = ctx.target_pl + span.target_pl
    out: list[Entry] = []
    steps: tuple[int, ...] = _steps(ctx=ctx, gen=gen, span=span, target=target)
    for line, in_family in _lines(ctx=ctx, span=span, budget=budget):
        for step in steps:
            if not within_arch(ctx=ctx, gen=gen, cell=line, step=step, target=target):
                continue
            if not breathes(ctx=ctx, gen=gen, cell=line):
                continue
            if not _lands(ctx=ctx, gen=gen, line=line, step=step, span=span):
                continue
            out.append((line, step, abs(gen.pitch_levels[-1] + step - target), in_family))
    return out
