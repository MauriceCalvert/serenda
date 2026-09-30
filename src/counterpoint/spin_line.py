"""The LINE operations of a library subject's spin: RUN, LEAP_FILL and SEQ_NEW (subject_quality_first.md P5, amended
by addendum A3, 2026-09-29; operator ruling R4). The figure operations are spin_figure, the head's
restatements spin_restate; the chain that draws among them is spin_chain.

Every operation takes (*, incoming, rng, ctx) -- the incoming note's pitch LEVEL (level 0 = the head's first note,
counterpoint.spin_seam), the draft's stream and the operation context -- and returns the operation's own levels, the
incoming note excluded, or None when its own minimum cannot be met (its restricted parameter set is empty),
and the caller redraws or strikes the kind (L021: no fallback). Each keeps P5's contract by construction: its
first note differs from the incoming one (an entry drawn by spin_seam.draw_entry never offers the unison, and
a seam-form leap is a fourth or wider) and it holds no zero interval. It draws its parameters from Bach's spin
table at h (ctx.table), restricted to what P5 authors and renormalised over the rest (a restriction of the
mined distribution, never a new number); it lays no duration (spin_lay does) and leaves the ENTRY seam to the
caller's spin_seam.admissible, which also judges D006, the ambitus, the re-strike count and the leading-note
duty over the whole candidate.

- RUN: monotone steps of a drawn length (notes) and direction, entered by a drawn entry.
- LEAP_FILL: a drawn leap, a fourth to an octave (P5), in a drawn direction, answered by 2-4 drawn steps back,
  in the drawn form. SEAM form: the leap IS the entry, off the incoming note -- the caller judges it with
  admissible(leap_fill_seam=True) (`leap_fill_seam_form` tells the two forms apart), and A3 admits a RISING
  seventh or an octave there, never a FALLING seventh (Bob: "figures restarted by a drop of a seventh"), which
  is never drawn; augmented and diminished seams are the caller's predicate. INSIDE form: a drawn entry, then
  the leap inside the figure, uncapped by A3 (Bach: a seventh or more in 35.8% of subjects).
- SEQ_NEW: a FRESH authored cell -- a run of steps, a neighbour (out and back) or a turn about the entered
  axis (a, a+d, a, a-d; NEIGH's turn4) -- of 2-3 intervals and no zero, stated in exactly
  SEQUENCE_STATEMENTS_MAX blocks at one step s. Kind, length and first direction are drawn jointly: the kind at
  Bach's seq_new.kind share (the unauthored 'other' never offered), its length from seq_new.length over the
  lengths the kind has, its direction from its figure's own mined direction (run.direction for a run,
  neigh.direction for a neighbour or turn: the census has no seq_new direction), the product restricted to
  cells that are FRESH -- never the head's cell or its mirror, the spin parser's definition of seq_new
  (analysis.device.spin_parse_cells), so the operation cannot restate the head. The step is drawn from
  seq_new.step over the steps that pass every exclusion (A3): s is not net(cell) (the block seam would
  re-strike), the block seam does not continue a run cell (theory.cell_sequence: that is a RUN), a neighbour
  kind takes no step 0 (for the 2-interval neighbour this is s == net itself), and every block seam is CLEAN
  as a restatement entry (spin_seam.clean_seam: an octave refused, "falls off a ledge to start again lower").
  None is left: None. The block seams are realised on the operation's own notes, which spell them exactly: a note's
  leading-tone raise reads only the two notes after it (theory.leading_tone), and a block holds three or more.
"""
import random
from collections.abc import Mapping, Sequence
from typing import TypeVar

from common.constants import SEQUENCE_STATEMENTS_MAX
from counterpoint.gesture_spin import weighted_key
from counterpoint.spin_seam import SpinContext, clean_seam, draw_entry
from theory.cell_sequence import continues_run, diffs
from theory.melodic_leap import FOURTH, OCTAVE, SECOND, SEVENTH

_K = TypeVar("_K")

_SIGN: dict[str, int] = {"up": 1, "down": -1}
_DOWN: str = "down"
_SEAM, _INSIDE = "seam", "inside"
# P5: a leap-fill leaps a fourth to an octave and answers it with 2 to 4 steps back.
_LEAPS: range = range(FOURTH, OCTAVE + 1)
_FILL_STEPS: range = range(2, 5)
# P5: a fresh cell of 2-3 intervals, by the lengths each authored kind has (a neighbour goes out and back, a
# turn about its axis spans a third in three steps), and the figure operation whose mined direction each kind reads.
_RUN, _NEIGHBOUR, _TURN = "run", "neighbour", "turn"
_CELL_LENGTHS: dict[str, tuple[int, ...]] = {_RUN: (2, 3), _NEIGHBOUR: (2,), _TURN: (3,)}
_KIND_FIGURE: dict[str, str] = {_RUN: "run", _NEIGHBOUR: "neigh", _TURN: "neigh"}


def _drawn(counts: Mapping[_K, float], rng: random.Random) -> _K | None:
    """One key of *counts* drawn by its weight, over the keys that carry any; None when none does."""
    keys: list[_K] = sorted(key for key, count in counts.items() if count > 0)
    return weighted_key(counts, keys, rng) if keys else None


def _sign(way: object) -> int:
    """+1 up, -1 down, for a mined direction."""
    assert way in _SIGN, f"direction {way!r} is not one of {sorted(_SIGN)}: regenerate the spin table"
    return _SIGN[str(way)]


def run_levels(*, incoming: int, rng: random.Random, ctx: SpinContext) -> list[int] | None:
    """RUN: monotone steps of a drawn length and direction off a drawn entry; None when the table offers no
    length or direction."""
    length = _drawn(ctx.table.offered("run", "length"), rng)
    way = _drawn(ctx.table.offered("run", "direction"), rng)
    if length is None or way is None:
        return None
    assert isinstance(length, int) and length > 1, (
        f"run.length {length!r} at h = {ctx.h}: a run of fewer than two notes takes no step; regenerate the "
        f"spin table")
    first: int = incoming + draw_entry(operation="run", ctx=ctx, rng=rng)
    return [first + _sign(way) * k for k in range(length)]


def _leaps(ctx: SpinContext, *, seam: bool) -> dict[tuple[int, str], int]:
    """(leap in levels, direction) -> Bach's count product over P5's leaps, a falling seventh left out of the
    seam form (A3)."""
    leaps: dict[object, int] = ctx.table.offered("leap_fill", "leap")
    ways: dict[object, int] = ctx.table.offered("leap_fill", "direction")
    return {(leap, way): leaps[leap] * ways[way] for leap in leaps if leap in _LEAPS for way in ways
            if not (seam and leap == SEVENTH and way == _DOWN)}


def leap_fill_levels(*, incoming: int, rng: random.Random, ctx: SpinContext) -> list[int] | None:
    """LEAP_FILL: a drawn leap answered by drawn steps back, seam or inside form; None when the table offers
    no form, no fill of 2-4 steps or no leap its form admits."""
    at = _drawn(ctx.table.offered("leap_fill", "at"), rng)
    fill = _drawn({n: c for n, c in ctx.table.offered("leap_fill", "fill").items() if n in _FILL_STEPS}, rng)
    if at is None or fill is None:
        return None
    assert at in (_SEAM, _INSIDE), f"leap_fill.at {at!r} is not {_SEAM!r} or {_INSIDE!r}: regenerate the spin table"
    pick = _drawn(_leaps(ctx, seam=at == _SEAM), rng)
    if pick is None:
        return None
    leap: int = _sign(pick[1]) * pick[0]
    entered: int = incoming if at == _SEAM else incoming + draw_entry(operation="leap_fill", ctx=ctx, rng=rng)
    start: list[int] = [entered + leap] if at == _SEAM else [entered, entered + leap]
    return start + [start[-1] - _sign(pick[1]) * k for k in range(1, fill + 1)]


def leap_fill_seam_form(levels: Sequence[int]) -> bool:
    """Whether a `leap_fill_levels` output is the SEAM form -- its leap entered it, so its second note is a
    fill step -- which the caller judges with admissible(leap_fill_seam=True); the inside form's second note is
    its leap, a fourth or wider."""
    assert len(levels) > _FILL_STEPS.start, f"{list(levels)} is no leap-fill: a leap answered by 2 steps or more"
    return abs(levels[1] - levels[0]) == SECOND


def _cell(kind: str, length: int, sign: int) -> tuple[int, ...]:
    """The authored cell of *kind* and *length* intervals whose first step goes *sign*."""
    cell: tuple[int, ...] = {_RUN: (sign,) * length, _NEIGHBOUR: (sign, -sign), _TURN: (sign, -sign, -sign)}[kind]
    assert len(cell) == length, f"a {kind} cell has {len(cell)} intervals, not {length}"
    return cell


def _fresh_cells(ctx: SpinContext) -> dict[tuple[str, int, str], float]:
    """(kind, length, direction) -> the kind's share x its length's share among the kind's lengths x its
    figure's direction share, over the cells that are neither the head's cell nor its mirror."""
    kinds: dict[object, int] = ctx.table.offered("seq_new", "kind")
    lengths: dict[object, int] = ctx.table.offered("seq_new", "length")
    assert set(kinds) <= set(_CELL_LENGTHS), (
        f"seq_new.kind offers {sorted(map(str, kinds))}, not only the authored kinds {sorted(_CELL_LENGTHS)}: "
        f"regenerate the spin table")
    head: tuple[int, ...] = tuple(diffs(ctx.head_levels))
    stale: set[tuple[int, ...]] = {head, tuple(-x for x in head)}
    out: dict[tuple[str, int, str], float] = {}
    for kind, share in kinds.items():
        own: dict[int, int] = {n: lengths.get(n, 0) for n in _CELL_LENGTHS[str(kind)]}
        ways: dict[object, int] = ctx.table.offered(_KIND_FIGURE[str(kind)], "direction")
        out |= {(str(kind), n, str(way)): share * count * w / (sum(own.values()) * sum(ways.values()))
                for n, count in own.items() for way, w in ways.items()
                if count * w > 0 and _cell(str(kind), n, _sign(way)) not in stale}
    return out


def _blocks(block: Sequence[int], step: int) -> list[int]:
    """SEQUENCE_STATEMENTS_MAX statements of *block*, each *step* levels from the one before."""
    return [level + j * step for j in range(SEQUENCE_STATEMENTS_MAX) for level in block]


def block_seams(notes: int) -> range:
    """The offsets, inside a SEQ_NEW of *notes* notes, of each later block's first note: its RESTATEMENT seams,
    each judged by spin_seam.clean_seam (A3) -- here, and again wherever the operation's notes are moved or closed."""
    assert notes % SEQUENCE_STATEMENTS_MAX == 0, (
        f"a SEQ_NEW of {notes} notes is not {SEQUENCE_STATEMENTS_MAX} whole blocks: it states its cell exactly "
        f"SEQUENCE_STATEMENTS_MAX times")
    return range(notes // SEQUENCE_STATEMENTS_MAX, notes, notes // SEQUENCE_STATEMENTS_MAX)


def _restates(*, block: Sequence[int], cell: tuple[int, ...], kind: str, step: int, ctx: SpinContext) -> bool:
    """Whether *block* may be stated again at *step*: A3's exclusions and a clean restatement seam."""
    seam: int = step - sum(cell)
    if seam == 0 or continues_run(cell, seam) or (kind == _NEIGHBOUR and step == 0):
        return False
    levels: list[int] = _blocks(block, step)
    return all(clean_seam(levels=levels, at=at, ctx=ctx, restatement=True, leap_fill_seam=False)
               for at in block_seams(len(levels)))


def fresh_sequence_levels(*, incoming: int, rng: random.Random, ctx: SpinContext) -> list[int] | None:
    """SEQ_NEW: a fresh authored cell stated in exactly SEQUENCE_STATEMENTS_MAX blocks; None when no fresh
    cell or no step passes."""
    pick = _drawn(_fresh_cells(ctx), rng)
    if pick is None:
        return None
    kind, length, way = pick
    cell: tuple[int, ...] = _cell(kind, length, _sign(way))
    first: int = incoming + draw_entry(operation="seq_new", ctx=ctx, rng=rng)
    block: list[int] = [first + sum(cell[:k]) for k in range(len(cell) + 1)]
    step = _drawn({s: c for s, c in ctx.table.offered("seq_new", "step").items()
                   if _restates(block=block, cell=cell, kind=kind, step=int(s), ctx=ctx)}, rng)
    return None if step is None else _blocks(block, int(step))
