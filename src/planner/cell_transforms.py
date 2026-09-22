"""Cell transformation vocabulary -- the figures of whole-piece-aware planning.

A planner that develops a piece by BORROWING earlier material and transforming it
into a related new idea (operator ruling 2026-07-21) needs a closed vocabulary of
pure transforms on ``GestureCell`` (signed diatonic intervals + coupled rhythm).
Each figure preserves at least one dimension of its source -- rhythm under pitch
transforms, contour under transposition, interval content under retrograde -- so a
derived idea stays RELATED, never arbitrary. Transposition/sequencing needs no figure
here: the spun render engine seats a cell per harmony, so a degree-shifted
``FigurationSpec.progression`` transposes for free.

The classical transforms (inversion, retrograde, augmentation, diminution) are
CONSUMED from ``planner.thematic_transform`` (A007 -- it already implements them on
``IntervalPattern``, which is isomorphic to GestureCell) via the two converters
below, rather than re-implemented. The zone slices that make a head or tail cell
live in ``figuration.melody_core.head_from_subject``; this module transforms cells,
it never mines them.
"""

from fractions import Fraction

from common.constants import VALID_DURATIONS
from common.domain import GestureCell
from planner.thematic_transform import (
    IntervalPattern,
    augment,
    diminish,
    invert,
    retrograde,
)
from planner.thematic_transform import can_augment as _pattern_can_augment
from planner.thematic_transform import can_diminish as _pattern_can_diminish
from theory.sg_constants_tables import SLOTS_PER_WHOLE_NOTE

# The SUBJECT lattice unit (1/16). Deliberately NOT the legal note-carry grid, which is
# `constants_duration.LEGAL_GRID` -- 1/32 since the demisemiquaver was reinstated on
# 2026-08-03 -- and which `score_source` asserts. These transforms operate on SUBJECT material,
# floored at the QUAVER by `CS_MIN_NOTE_DURATION`, so the coarser lattice is the correct bound
# here and the reinstated demisemiquaver deliberately does not reach it: the finer vocabulary
# belongs to the mined FIGURE gestures, not to subjects. The comment this replaces read "NO
# composed duration may sit below it", which is no longer true of the engine as a whole.
# The ornament figure's written-out mordent runs at this unit, and subdivision refuses a cell it
# would push below it. (Diminution refuses too, but against VALID_DURATIONS rather than this
# bound -- the lattice floor alone lets a dotted quaver halve to 3/32, still not a composed
# value, #0195.)
_GRID_UNIT: Fraction = Fraction(1, SLOTS_PER_WHOLE_NOTE)
_ORNAMENT_NOTE_VALUE: Fraction = _GRID_UNIT
# The shortest note a SUBDIVISION may leave. Deliberately NOT `min(VALID_DURATIONS)`:
# the figure vocabulary reaches the demisemiquaver, but halving a semiquaver into a
# demisemiquaver pair is a different enrichment from the mined 16th-passing motion this
# derivation IS (five little preludes are dot-free; the variety is within-bar 16th
# passing motion over the 8th pulse, mining 2026-07-21). Widening to it here would give
# two new derivations to all 64 semiquaver-final cells in the committed pools,
# uncommanded. Stated as its own figure-level floor rather than borrowed from
# `_GRID_UNIT`, which is the SUBJECT GENERATOR's lattice -- the conflation
# `common/constants_duration.py` records as having been removed from `score_source`
# when the demisemiquaver separated the two vocabularies.
_MIN_SUBDIVIDED_NOTE: Fraction = Fraction(1, 16)


def _assert_cell_shape(*, cell: GestureCell, where: str) -> None:
    """GestureCell invariant: durations == intervals + 1 (falsifiable, E007)."""
    assert len(cell.durations) == len(cell.intervals) + 1, (
        f"{where}: cell shape mismatch -- {len(cell.durations)} durations vs "
        f"{len(cell.intervals)} intervals (GestureCell requires durations == intervals + 1)."
    )


def to_pattern(*, cell: GestureCell) -> IntervalPattern:
    """GestureCell -> IntervalPattern (durations[0] is the start; pairs carry the rest)."""
    _assert_cell_shape(cell=cell, where="to_pattern")
    return IntervalPattern(
        intervals=tuple(zip(cell.intervals, cell.durations[1:])),
        start_duration=cell.durations[0],
    )


def to_cell(*, pattern: IntervalPattern) -> GestureCell:
    """IntervalPattern -> GestureCell (the inverse of ``to_pattern``)."""
    return GestureCell(
        intervals=tuple(step for step, _ in pattern.intervals),
        durations=(pattern.start_duration,) + tuple(d for _, d in pattern.intervals),
    )


def lift_rest(*, cell: GestureCell) -> GestureCell:
    """Keep the anchor (first note), LIFT every later note one diatonic step -- the
    926-family 'tail lifted' move generalised: in interval space that is exactly
    intervals[0] + 1, the rest unchanged (pitch levels 0, a+1, b+1, ...)."""
    _assert_cell_shape(cell=cell, where="lift_rest")
    assert cell.intervals, "lift_rest: a 1-note cell has no rest to lift."
    return GestureCell(
        intervals=(cell.intervals[0] + 1,) + cell.intervals[1:],
        durations=cell.durations,
    )


def drop_anchor(*, cell: GestureCell) -> GestureCell:
    """DROP the anchor one diatonic step and lift the rest one step (the 926-family
    'starting note dropped, rest lifted'): pitch levels -1, a+1, b+1, ... -- in
    interval space intervals[0] + 2, the rest unchanged. The relative shape widens
    by a third; rhythm untouched."""
    _assert_cell_shape(cell=cell, where="drop_anchor")
    assert cell.intervals, "drop_anchor: a 1-note cell has no rest to re-hang."
    return GestureCell(
        intervals=(cell.intervals[0] + 2,) + cell.intervals[1:],
        durations=cell.durations,
    )


def invert_cell(*, cell: GestureCell) -> GestureCell:
    """Diatonic inversion: every interval negated, rhythm untouched."""
    return to_cell(pattern=invert(to_pattern(cell=cell)))


def retrograde_cell(*, cell: GestureCell) -> GestureCell:
    """Retrograde: the note sequence reversed (intervals reversed and negated)."""
    return to_cell(pattern=retrograde(to_pattern(cell=cell)))


def augment_cell(*, cell: GestureCell) -> GestureCell:
    """Augmentation: every duration doubled, intervals untouched. Guarded at source
    by ``thematic_transform.augment``, which refuses a cell whose doubling would
    leave VALID_DURATIONS; pre-check with ``can_augment``."""
    return to_cell(pattern=augment(to_pattern(cell=cell)))


def can_augment(*, cell: GestureCell) -> bool:
    """True iff doubling keeps every duration inside VALID_DURATIONS -- the
    NON-throwing pre-check for ``augment_cell``. A cell carrying a minim cannot
    augment (1/1 is not composed) and neither can one carrying a dotted crotchet
    (3/4 is a cadence-only broadening). Delegates to the vocabulary guard in
    ``thematic_transform`` (A007): the constraint belongs to the duration
    vocabulary, not to this cell-shaped wrapper."""
    return _pattern_can_augment(to_pattern(cell=cell))


def can_diminish(*, cell: GestureCell) -> bool:
    """True iff halving keeps every duration inside VALID_DURATIONS -- the
    NON-throwing pre-check the scheduler consults to pick its drive figure (a cell
    already running at the grid unit IS the driven density; diminishing it would
    compose illegal 32nds). Delegates to the vocabulary guard in
    ``thematic_transform`` (A007). The former ``d >= 1/16 * 2`` test was necessary
    but NOT sufficient: a dotted quaver clears it and still halves to an off-grid
    3/32 (#0195)."""
    return _pattern_can_diminish(to_pattern(cell=cell))


def diminish_cell(*, cell: GestureCell) -> GestureCell:
    """Diminution: every duration halved, intervals untouched. Guarded at source by
    ``thematic_transform.diminish``, which refuses a cell whose halving would leave
    VALID_DURATIONS; pre-check with ``can_diminish``."""
    return to_cell(pattern=diminish(to_pattern(cell=cell)))


def step_run(*, cell: GestureCell, direction: int) -> GestureCell:
    """A stepwise run DERIVED from the source: the source's rhythm kept note for
    note, every interval replaced by one diatonic step in *direction* (-1 descending,
    +1 ascending) -- the 926-family scalar episode as a rhythm-preserving derivation,
    never free filler."""
    _assert_cell_shape(cell=cell, where="step_run")
    assert direction in (-1, 1), (
        f"step_run: direction must be -1 (descending) or +1 (ascending), got {direction}."
    )
    return GestureCell(
        intervals=(direction,) * len(cell.intervals),
        durations=cell.durations,
    )


def ornament_cell(*, cell: GestureCell) -> GestureCell:
    """The source's opening note ORNAMENTED: a written-out lower-neighbour mordent
    (note / step below / note, the first two at 32nds) resolving into the source's
    own opening duration -- the 926-family 'trill imitation' as a derivation of the
    source's first note, composed as data (the cadence ornament-sign path is not
    involved)."""
    _assert_cell_shape(cell=cell, where="ornament_cell")
    return GestureCell(
        intervals=(-1, 1),
        durations=(_ORNAMENT_NOTE_VALUE, _ORNAMENT_NOTE_VALUE, cell.durations[0]),
    )


def can_subdivide(*, cell: GestureCell) -> bool:
    """True iff the source's LAST note can split into a legal 16th passing pair. The
    scheduler's rhythm-enrichment gate.

    **The question is what the HALF is, not how long the source is** -- and this engine
    already knows that. `thematic_transform.can_diminish` asks the identical question for
    the identical reason and its docstring settles it in terms: *"this is STRICTER than
    `dur >= 1/8`: a dotted quaver (3/16) clears that bar and still halves to 3/32, which
    is off the 1/16 composed grid (#0195)"*. It was fixed there and this predicate, the
    sibling, kept the refuted length proxy. So this is not a new rule; it is #0195's own
    rule reaching the second of the two places that needed it, written the same way
    (`dur / 2 in VALID_DURATIONS`) against the same vocabulary.

    Measured 2026-09-22 over the committed pools, **19 cells pass the length proxy and
    halve off `VALID_DURATIONS`** -- eleven to 3/32, seven to 5/32, one to 9/32 -- across
    `corpus_wide_cells`, `motion_preludes_cells`, `preludes_cells` and `cell_vocabulary`.
    Stated carefully: that is a count of cells the GATE admits wrongly, not a count of
    illegal notes in composed output; the pools themselves already carry tied values a
    single note cannot hold (a 5/16 last note appears seven times), so what the realizer
    does with an off-vocabulary cell duration is a separate question nobody has traced.
    The defect being repaired is the predicate, which is wrong on its own terms.

    `_MIN_SUBDIVIDED_NOTE` sits beside the membership test only to hold the floor where
    it already was: alone, membership would newly admit a semiquaver-final cell (halving
    to a legal demisemiquaver), and there are 64 of those in the pools. That is a
    vocabulary WIDENING, not this repair."""
    half: Fraction = cell.durations[-1] / 2
    return half >= _MIN_SUBDIVIDED_NOTE and half in VALID_DURATIONS


def subdivide_cell(*, cell: GestureCell, direction: int) -> GestureCell:
    """Split the source's LAST note into a stepwise 16th PAIR -- the note halves and
    a diatonic passing step (*direction* = -1/+1) fills the second half, then the
    tiling's next statement steps back. This is the corpus-idiomatic rhythm enrichment
    (five little preludes are DOT-FREE; the variety is within-bar 16th passing motion
    over the 8th pulse, mining 2026-07-21), NOT a dotted lilt. Adds one note + a
    passing tone, raising the bar's distinct-duration count. Grid-guarded by
    ``can_subdivide``."""
    _assert_cell_shape(cell=cell, where="subdivide_cell")
    assert direction in (-1, 1), (
        f"subdivide_cell: direction must be -1 or +1, got {direction}."
    )
    assert can_subdivide(cell=cell), (
        f"subdividing the last note (dur {cell.durations[-1]}) would leave the 1/16 "
        f"grid; consult can_subdivide first."
    )
    half: Fraction = cell.durations[-1] / 2
    return GestureCell(
        intervals=cell.intervals + (direction,),
        durations=cell.durations[:-1] + (half, half),
    )
