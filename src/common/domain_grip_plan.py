# Duration convention: whole-note units.

"""The GRIP PLAN -- where each hand strikes grips, carried on `FigurePlan.grips` (G3d,
`docs/Tier3_Design/scarlatti_grips/design.md` S6.4).

Drawn ONCE per piece in the planner (`planner.grip_plan`, A005) from the mined grip table and read by the surface's
`grip` family, so the executor stays RNG-free. Indexed like the figure plan, by the ABSOLUTE piece bar (0-based): per
bar, the indices into that bar's cell (`FigurePlan.cells`, right hand; `FigurePlan.lower_cells`, left hand) that carry
a grip, and the right hand's passage CLASS. WHICH PITCHES is the surface's question (S6.5-S6.6), never the plan's.

Each hand's HABIT is the measured sonata row the plan drew (its stay and enter probabilities on the chain) and what
the draw made of it on this piece; its `rate` is the row's stationary grip-bar share on the chain,
enter / (1 - stay + enter) -- the measured density a row carries (the rows hold no per-onset rate; build log, B7);
its `redraws` how many times the chain walk was redrawn before it gripped (ruling D1, 2026-10-09: a piece of this
genre uses chords, so each hand's walk is conditioned on at least one grip onset).

Each planned LEFT-HAND grip onset carries one seeded uniform `u` in [0, 1) (`lower_u`, aligned with `lower`; ruling
D2, 2026-10-09): the surface maps it through the cumulative P(shape | band) at that onset's band
(`GripStyle.target`) to the TARGET shape its search prefers, so the struck shapes follow the measured mix and the
executor reads no RNG (A005).
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.grip_eligibility import eligible_indices

GRIP_CLASSES_UPPER: frozenset[str] = frozenset({"third", "sixth", "octave"})


@dataclass(frozen=True)
class GripHabit:
    """One hand's drawn row and what it made: stay / enter probabilities, the stationary share, and on this piece its
    chain bars, grip onsets, passages and the chain-walk redraws it took to grip at all (traced, D003)."""
    stay: float
    enter: float
    rate: float
    chain_bars: int
    onsets: int
    passages: int
    redraws: int


@dataclass(frozen=True)
class GripStyle:
    """The measured style tables the surface's grip search prices by (S6.6 S): the right hand's grips by the line's
    role and their interval below it, the left hand's by the bass's band and their shape, as (row, column, count);
    and each hand's share of grips keeping their class (the passage class, the previous grip's class)."""
    interval_by_role: tuple[tuple[str, str, int], ...]
    shape_by_band: tuple[tuple[str, str, int], ...]
    upper_kept: float
    lower_kept: float

    def share(self, *, upper: bool, row: str, column: str) -> float:
        """P(column | row) in the hand's table; 0.0 for a row the corpus never filled."""
        table: tuple[tuple[str, str, int], ...] = self.interval_by_role if upper else self.shape_by_band
        total: int = sum(n for r, _c, n in table if r == row)
        return sum(n for r, c, n in table if r == row and c == column) / total if total else 0.0

    def target(self, *, band: str, u: float) -> str:
        """The left-hand TARGET shape at a bass in *band* for the planner's uniform *u* (ruling D2): the first shape,
        in the mined table's order, whose cumulative share P(shape | band) exceeds *u*; "" for a band the corpus
        never filled (no shape is measured there, so none can be targeted)."""
        assert 0.0 <= u < 1.0, f"a target uniform must lie in [0, 1), got {u} -- the grip planner draws it"
        cells: list[tuple[str, int]] = [(c, n) for r, c, n in self.shape_by_band if r == band and n > 0]
        total: int = sum(n for _c, n in cells)
        acc: int = 0
        for shape, n in cells:
            acc += n
            if u * total < acc:
                return shape
        assert not cells, f"u {u} fell past the cumulative of band {band} ({cells}): the mapping is broken"
        return ""


@dataclass(frozen=True)
class GripPlan:
    """Per piece-bar: the gripped cell indices of each hand, the right hand's passage class ("" without a right-hand
    grip) and one target uniform per left-hand grip onset (aligned with `lower`); the eligibility the table was mined
    with (a grip sits only on an eligible onset); each hand's habit; the style tables the surface prices the pitches
    by."""
    upper: tuple[tuple[int, ...], ...]
    lower: tuple[tuple[int, ...], ...]
    upper_class: tuple[str, ...]
    lower_u: tuple[tuple[float, ...], ...]
    upper_habit: GripHabit
    lower_habit: GripHabit
    grid: Fraction
    shortest: Fraction
    style: GripStyle


def _fits_hand(*, gripped: tuple[tuple[int, ...], ...], cells: tuple[tuple[Fraction, ...], ...], hand: str,
               grid: Fraction, shortest: Fraction) -> None:
    for bar, (indices, cell) in enumerate(zip(gripped, cells)):
        legal: tuple[int, ...] = eligible_indices(cell, grid=grid, shortest=shortest)
        assert list(indices) == sorted(set(indices)) and set(indices) <= set(legal), (
            f"grip plan bar {bar} ({hand}): gripped indices {indices} must be ascending, distinct and eligible "
            f"onsets of the cell {cell} (eligible: {legal}, on the {grid} grid, values >= {shortest}) -- the grip "
            f"planner placed a grip where the measured grips never sit")


def grips_fit(*, grips: GripPlan, cells: tuple[tuple[Fraction, ...], ...],
              lower_cells: tuple[tuple[Fraction, ...], ...]) -> bool:
    """True when *grips* fits the figure plan's cells (else a named assert): aligned lengths, every index an eligible
    onset of its bar's cell, a class exactly on the bars with right-hand grips, and one target uniform in [0, 1) per
    left-hand grip onset."""
    n: int = len(cells)
    assert len(grips.upper) == len(grips.lower) == len(grips.upper_class) == len(grips.lower_u) == n, (
        f"a grip plan needs one entry per figure-plan bar ({n}); got {len(grips.upper)} upper, {len(grips.lower)} "
        f"lower, {len(grips.upper_class)} classes, {len(grips.lower_u)} target-uniform bars")
    for bar, (indices, us) in enumerate(zip(grips.lower, grips.lower_u)):
        assert len(us) == len(indices) and all(0.0 <= u < 1.0 for u in us), (
            f"grip plan bar {bar}: target uniforms {us} for left-hand grips {indices} -- one u in [0, 1) per left-hand "
            f"grip onset (ruling D2), drawn by the grip planner")
    _fits_hand(gripped=grips.upper, cells=cells, hand="right hand", grid=grips.grid, shortest=grips.shortest)
    _fits_hand(gripped=grips.lower, cells=lower_cells, hand="left hand", grid=grips.grid, shortest=grips.shortest)
    for bar, (indices, cls) in enumerate(zip(grips.upper, grips.upper_class)):
        assert (cls in GRIP_CLASSES_UPPER) if indices else cls == "", (
            f"grip plan bar {bar}: class {cls!r} with right-hand grips {indices} -- a bar with right-hand grips "
            f"carries one of {sorted(GRIP_CLASSES_UPPER)}, a bar without carries \"\"")
    return True
