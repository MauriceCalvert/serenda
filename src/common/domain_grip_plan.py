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

G3d.2 (`docs/Tier3_Design/scarlatti_grips/design_g3d2.md`) adds, per LH grip onset, a KEEP uniform (`lower_keep`, the
class chain's draw, S2.2) and, per piece bar, a RESTRIKE flag (`lower_restrike`, S4.2: the bar's later pulses
re-strike its first pulse's bass), and to the style the role table and each class's persistence the LH target is
drawn from (`lower_cell`, `lower_target`; the cost stays `share` over P(shape | band)).
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.grip_classes import LOWER_SHAPES, RESTRIKE_MIN_GRIPS
from common.grip_eligibility import eligible_indices

GRIP_CLASSES_UPPER: frozenset[str] = frozenset({"third", "sixth", "octave"})
SPARSE_CELL: int = 10      # a role x band cell with fewer grips than this reads its band row (design_g3d2.md S2.2)
KEEP_FLOOR: float = 0.05   # the class chain keeps a class only on a shape holding at least this share of the new cell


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
    and each hand's share of grips keeping their class (the passage class, the previous grip's class); the left
    hand's grips by the bass's role and band and their shape, (role, band, shape, count), and each class's
    chance-corrected persistence k_c (G3d.2)."""
    interval_by_role: tuple[tuple[str, str, int], ...]
    shape_by_band: tuple[tuple[str, str, int], ...]
    upper_kept: float
    lower_kept: float
    shape_by_role_band: tuple[tuple[str, str, str, int], ...]
    class_keep: tuple[tuple[str, float], ...]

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

    def lower_cell(self, *, role: str, band: str) -> dict[str, int]:
        """The counts the LH TARGET is drawn from: the role x band row of `shape_by_role_band` when it holds at least
        `SPARSE_CELL` grips, else the band row of `shape_by_band` (the same grips, pooled over roles)."""
        cell: dict[str, int] = {s: n for r, b, s, n in self.shape_by_role_band if r == role and b == band}
        if sum(cell.values()) >= SPARSE_CELL:
            return cell
        return {s: n for b, s, n in self.shape_by_band if b == band}

    def lower_target(self, *, role: str, band: str, u: float, legal: tuple[str, ...]) -> str:
        """The LH TARGET shape (D2 restated, G3d.2): the first of *legal* (`LOWER_SHAPES` order) whose cumulative count
        in `lower_cell(role, band)`, restricted to *legal*, exceeds u times their total; "" when no legal shape is
        measured there -- nothing is targeted and every candidate keeps its band cost."""
        assert 0.0 <= u < 1.0, f"a target uniform must lie in [0, 1), got {u} -- the grip planner draws it"
        cell: dict[str, int] = self.lower_cell(role=role, band=band)
        shapes: list[tuple[str, int]] = [(s, cell.get(s, 0)) for s in LOWER_SHAPES if s in legal and cell.get(s, 0)]
        total: int = sum(n for _s, n in shapes)
        acc: int = 0
        for shape, n in shapes:
            acc += n
            if u * total < acc:
                return shape
        return ""


@dataclass(frozen=True)
class GripPlan:
    """Per piece-bar: the gripped cell indices of each hand, the right hand's passage class ("" without a right-hand
    grip), one target and one keep uniform per left-hand grip onset (aligned with `lower`) and the left hand's
    re-strike flag; the eligibility the table was mined
    with (a grip sits only on an eligible onset); each hand's habit; the style tables the surface prices the pitches
    by."""
    upper: tuple[tuple[int, ...], ...]
    lower: tuple[tuple[int, ...], ...]
    upper_class: tuple[str, ...]
    lower_u: tuple[tuple[float, ...], ...]
    lower_keep: tuple[tuple[float, ...], ...]
    lower_restrike: tuple[bool, ...]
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
    left-hand grip onset, one keep uniform likewise, and a re-strike only on a bar of `RESTRIKE_MIN_GRIPS` left-hand
    grips or more."""
    n: int = len(cells)
    lengths: tuple[int, ...] = tuple(len(x) for x in (grips.upper, grips.lower, grips.upper_class, grips.lower_u,
                                                       grips.lower_keep, grips.lower_restrike))
    assert set(lengths) == {n}, (
        f"a grip plan needs one entry per figure-plan bar ({n}); got (upper, lower, classes, target uniforms, keep "
        f"uniforms, re-strikes) {lengths}")
    for bar, (indices, us, keeps, again) in enumerate(zip(grips.lower, grips.lower_u, grips.lower_keep,
                                                          grips.lower_restrike)):
        assert all(len(x) == len(indices) and all(0.0 <= u < 1.0 for u in x) for x in (us, keeps)), (
            f"grip plan bar {bar}: target uniforms {us} and keep uniforms {keeps} for left-hand grips {indices} -- one "
            f"u in [0, 1) of each per left-hand grip onset (ruling D2, G3d.2), drawn by the grip planner")
        assert not again or len(indices) >= RESTRIKE_MIN_GRIPS, (
            f"grip plan bar {bar}: a re-strike on {len(indices)} left-hand grip(s) -- a bar re-strikes only on "
            f"{RESTRIKE_MIN_GRIPS} or more")
    _fits_hand(gripped=grips.upper, cells=cells, hand="right hand", grid=grips.grid, shortest=grips.shortest)
    _fits_hand(gripped=grips.lower, cells=lower_cells, hand="left hand", grid=grips.grid, shortest=grips.shortest)
    for bar, (indices, cls) in enumerate(zip(grips.upper, grips.upper_class)):
        assert (cls in GRIP_CLASSES_UPPER) if indices else cls == "", (
            f"grip plan bar {bar}: class {cls!r} with right-hand grips {indices} -- a bar with right-hand grips "
            f"carries one of {sorted(GRIP_CLASSES_UPPER)}, a bar without carries \"\"")
    return True
