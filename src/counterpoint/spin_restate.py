# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The library spin's RESTATEMENT operations: the head's own cell stated again -- at a step (SEQ), inverted (INV),
retrograded (RETRO), modified (SEQ_MOD) or in part (FRAG) (subject_quality_first.md P5, amended by addendum A3,
2026-09-29; operator ruling R4). The figure operations are spin_line / spin_figure; the contract every
operation keeps where it joins the line is counterpoint.spin_seam.

Every operation takes (*, incoming, rng, ctx) and returns the operation's pitch LEVELS (level 0 = the head's first note)
or None when its own minimum cannot be met; it never lays a duration (counterpoint.spin_lay does) and the
caller judges the joined line with spin_seam.admissible and redraws.

- THE MOTION CELL (J6) is the head's intervals with its zeros dropped: a restatement never states the head's
  repeat, so the only re-strike a library subject can carry stays the head's own (R1). A head with fewer than
  2 motion intervals has no cell (theory.cell_sequence), so no restatement operation is available for it.
- SEQ states the motion cell ONCE at a step s -- the transposition of its first note from the head's first
  note, as the census measures it (analysis.device.spin_parse_cells) -- drawn from spin[h].seq.step by Bach's
  count over the steps passing EVERY exclusion (`seq_steps`, addendum A3): s != net(cell) (J5: right after the
  head it restarts on the incoming note); not a run continuation (cell_sequence.continues_run on the seam);
  not 0 for a neighbour head (Bob's "the subject refuses to travel"); and the seam CLEAN on the realised MIDI,
  the octave refused at a restatement entry (spin_seam.clean_seam). None is left: SEQ is unavailable (None).
- INV states the cell negated; RETRO its retrograde or retrograde-inversion, the form drawn by the census's
  retro.form count over the forms that are neither the cell nor its mirror (those are SEQ and INV, as the
  parser reads them); SEQ_MOD one interval moved a step keeping its sign, or every interval doubled, the kind
  drawn by seq_mod.how, never making a 0; FRAG (h >= 4) a sub-cell of 2 intervals or more, shorter than the
  cell, stated ONCE (Bach states 98% of his fragments once: 74/77, 158/162, 191/194 at h = 4/5/6). Each
  enters off the incoming note by its own drawn entry (spin_seam.draw_entry).
- A restatement whose entry CONTINUES a stepwise shape in its own direction is a RUN going on, never a
  statement (cell_sequence's one definition, which the parser applies to every head-cell restatement): SEQ's
  step is drawn without it, and an entry-drawn operation returns None on one, so its caller redraws.
- EQUAL ODDS where the committed table measures nothing: which interval SEQ_MOD moves (and which way), and
  which sub-cell FRAG states (each distinct one once, by its first place in the cell). The census stores
  seq_mod.how only and no frag section; these draws carry no mined preference to restrict.

RHYTHM FIDELITY is the chain's (spin_lay.lay_restatement draws kept or fresh at rhythm_kept's odds);
`kept_values` names the source values a KEPT restatement reuses: the motion cell's note values in order, a
head's repeated note held (its value merged into the note it repeats), for FRAG those of its sub-cell's first
place, and for RETRO in order, not reversed, as the census compares a kept retrograde.
"""
import random
from collections.abc import Callable, Mapping, Sequence
from fractions import Fraction
from itertools import accumulate

from common.constants import LIBRARY_LINE_RESTRIKE_MAX, SPIN_RESTATEMENT_OPERATIONS
from counterpoint.gesture_source import NEIGHBOUR
from counterpoint.gesture_spin import weighted_key
from counterpoint.spin_seam import SpinContext, clean_seam, draw_entry
from theory.cell_sequence import CELL_SIZES, continues_run, diffs

SEQ, INV, RETRO, SEQ_MOD, FRAG = SPIN_RESTATEMENT_OPERATIONS
_STRETCH: int = 2   # SEQ_MOD 'scaled': every interval doubled, the one stretch the census reads
_STEP: int = 1      # SEQ_MOD 'one': one interval moved a diatonic step
_SCALED: str = "scaled"
_Shapes = dict[tuple[int, ...], float]


def motion_cell(head_levels: Sequence[int]) -> list[int]:
    """The head's MOTION cell: its intervals with the zeros dropped (J6)."""
    intervals: list[int] = diffs(head_levels)
    cell: list[int] = [x for x in intervals if x]
    assert cell and len(intervals) - len(cell) <= LIBRARY_LINE_RESTRIKE_MAX, (
        f"head {tuple(head_levels)} repeats {len(intervals) - len(cell)} times: R2's head cap admits a library "
        f"head with at most {LIBRARY_LINE_RESTRIKE_MAX} repeat (counterpoint.subject_heads_library), so this "
        f"head was never drawn from the library")
    return cell


def _cell(ctx: SpinContext) -> list[int]:
    """The head's motion cell, or none when it is too short to restate (fewer than 2 intervals)."""
    cell: list[int] = motion_cell(ctx.head_levels)
    return cell if len(cell) >= min(CELL_SIZES) else []


def restate(*, start: int, cell: Sequence[int]) -> list[int]:
    """The levels of *cell* stated from level *start*."""
    return list(accumulate(cell, initial=start))


def seq_steps(*, incoming: int, ctx: SpinContext) -> dict[int, int]:
    """SEQ's drawable steps off *incoming*, with Bach's counts: spin[h].seq.step restricted to the steps that
    pass every exclusion (addendum A3), the marginal SEQ draws from renormalised; empty when none is left. A
    seam's realisation reads only the notes after it (theory.leading_tone), so it is judged on the incoming
    note and the block alone, exactly as on the whole line."""
    cell: list[int] = _cell(ctx)
    return {s: count for s, count in ctx.table.offered(SEQ, "step").items()
            if cell and count > 0 and s != sum(cell) and not continues_run(cell, s - incoming)
            and not (s == 0 and ctx.head_class == NEIGHBOUR)
            and clean_seam(levels=[incoming, *restate(start=s, cell=cell)], at=1, ctx=ctx, restatement=True,
                           leap_fill_seam=False)}


def seq_levels(*, incoming: int, rng: random.Random, ctx: SpinContext) -> list[int] | None:
    """SEQ: the motion cell restated ONCE at a step drawn by `seq_steps`; None when no step is left."""
    steps: dict[int, int] = seq_steps(incoming=incoming, ctx=ctx)
    if not steps:
        return None
    return restate(start=weighted_key(steps, sorted(steps), rng), cell=_cell(ctx))


def _entered(*, operation: str, shapes: Mapping[tuple[int, ...], float], incoming: int, rng: random.Random,
             ctx: SpinContext) -> list[int] | None:
    """One of *shapes* (interval runs, by weight) stated off *incoming* by *operation*'s drawn entry; None when
    there is no shape, or the entry continues a stepwise shape as a run."""
    if not shapes:
        return None
    shape: tuple[int, ...] = weighted_key(shapes, sorted(shapes), rng)
    entry: int = draw_entry(operation=operation, ctx=ctx, rng=rng)
    return None if continues_run(shape, entry) else restate(start=incoming + entry, cell=shape)


def mirror_levels(*, incoming: int, rng: random.Random, ctx: SpinContext) -> list[int] | None:
    """INV: the motion cell negated."""
    cell: list[int] = _cell(ctx)
    return _entered(operation=INV, shapes={tuple(-x for x in cell): 1} if cell else {}, incoming=incoming, rng=rng,
                    ctx=ctx)


def _retro_shapes(ctx: SpinContext) -> _Shapes:
    """The retro forms by retro.form's count, those equal to the cell or its mirror left out."""
    cell: tuple[int, ...] = tuple(_cell(ctx))
    forms: dict[str, tuple[int, ...]] = {"retrograde": tuple(-x for x in cell[::-1]), "retro_inversion": cell[::-1]}
    return {forms[form]: count for form, count in ctx.table.offered(RETRO, "form").items()
            if cell and count > 0 and forms[form] not in (cell, tuple(-x for x in cell))}


def retro_levels(*, incoming: int, rng: random.Random, ctx: SpinContext) -> list[int] | None:
    """RETRO: the motion cell's retrograde or retrograde-inversion; None when neither differs from the cell and
    its mirror."""
    return _entered(operation=RETRO, shapes=_retro_shapes(ctx), incoming=incoming, rng=rng, ctx=ctx)


def _modifications(cell: Sequence[int], how: str) -> list[tuple[int, ...]]:
    """Every SEQ_MOD of *cell* of kind *how*: every interval doubled, or one moved a step keeping its sign."""
    if how == _SCALED:
        return [tuple(_STRETCH * x for x in cell)]
    return [tuple(x + move if j == i else x for j, x in enumerate(cell))
            for i, at in enumerate(cell) for move in (_STEP, -_STEP) if (at + move) * at > 0]


def modified_levels(*, incoming: int, rng: random.Random, ctx: SpinContext) -> list[int] | None:
    """SEQ_MOD: the kind drawn by seq_mod.how's count, then one of its modifications at equal odds."""
    cell: list[int] = _cell(ctx)
    hows: dict[str, int] = {how: n for how, n in ctx.table.offered(SEQ_MOD, "how").items() if n > 0}
    assert hows or not cell, f"the spin table measures no seq_mod.how at h = {ctx.h}: seq_mod is not drawable"
    options: list[tuple[int, ...]] = _modifications(cell, weighted_key(hows, sorted(hows), rng)) if cell else []
    return _entered(operation=SEQ_MOD, shapes=dict.fromkeys(options, 1), incoming=incoming, rng=rng, ctx=ctx)


def _fragments(cell: Sequence[int]) -> dict[tuple[int, ...], int]:
    """Each distinct sub-cell of 2 intervals or more, shorter than *cell*, with the index of its first place."""
    first: dict[tuple[int, ...], int] = {}
    for length in range(min(CELL_SIZES), len(cell)):
        for at in range(len(cell) - length + 1):
            first.setdefault(tuple(cell[at:at + length]), at)
    return first


def fragment_levels(*, incoming: int, rng: random.Random, ctx: SpinContext) -> list[int] | None:
    """FRAG: a distinct sub-cell of the motion cell at equal odds, stated once; None when the cell has none."""
    return _entered(operation=FRAG, shapes=dict.fromkeys(_fragments(_cell(ctx)), 1), incoming=incoming, rng=rng,
                    ctx=ctx)


def _motion_values(ctx: SpinContext) -> list[Fraction]:
    """The motion cell's note values: a repeated note is held, its value merged into the note it repeats."""
    values: list[Fraction] = [ctx.head_values[0]]
    for before, level, value in zip(ctx.head_levels, ctx.head_levels[1:], ctx.head_values[1:]):
        if level == before:
            values[-1] += value
            continue
        values.append(value)
    return values


def kept_values(*, operation: str, levels: Sequence[int], ctx: SpinContext) -> tuple[Fraction, ...]:
    """The source values (whole notes) a KEPT restatement of *operation* laid as *levels* reuses
    (spin_lay.lay_restatement's `kept`): the motion cell's, or for FRAG its sub-cell's first place's."""
    values: list[Fraction] = _motion_values(ctx)
    width: int = len(levels)
    at: int | None = _fragments(_cell(ctx)).get(tuple(diffs(levels))) if operation == FRAG else 0
    assert operation in RESTATE_OPERATIONS and at is not None and (operation == FRAG or width == len(values)), (
        f"{operation} levels {list(levels)} restate no source of head {ctx.head_levels} (motion cell "
        f"{motion_cell(ctx.head_levels)}): a restatement operation's own output names its source")
    return tuple(values[at:at + width])


RESTATE_OPERATIONS: dict[str, Callable[..., list[int] | None]] = {
    SEQ: seq_levels, INV: mirror_levels, RETRO: retro_levels, SEQ_MOD: modified_levels, FRAG: fragment_levels}
