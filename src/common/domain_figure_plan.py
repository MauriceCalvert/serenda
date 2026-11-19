# Duration convention: whole-note units.

"""The FIGURE PLAN -- the right hand's bar-by-bar figure schedule, carried on FigurationSpec.

Drawn ONCE per piece in the periodic planner (`planner.figure_plan`, A005) from the measured table
(scarlatti_genre.md S2.7) and read by the surface's `figure_cells` rhythm and `sequence_head` deployment, so the
executor stays RNG-free. Indexed by the ABSOLUTE bar of the piece (0-based), the convention of
GaitVariant.register_targets: a span reads bar `spec.start_bar - 1 + i`.

`grips` (G3d, `docs/Tier3_Design/scarlatti_grips/design.md` S6.4) is the piece's GRIP PLAN, or None where the genre
strikes no grip (`grip: none`): a plan cannot schedule a grip off an eligible onset of its own cells (`grips_fit`).
"""
from dataclasses import dataclass
from fractions import Fraction

from common.domain_grip_plan import GripPlan, grips_fit
from common.domain_two_tune import TWO_TUNE_TRIPLE, TwoTuneBar

# A bar STATES the head from its goal, RESTATES the bar before (its rhythm, its figure moved by `shift`), or is
# FREE (a connective walk to the next goal). A closed set: an unknown role is refused at construction.
FIGURE_STATE: str = "state"
FIGURE_RESTATE: str = "restate"
FIGURE_FREE: str = "free"
INTERRUPTED_HEAD: str = "sequence_head_with_interruption"
METRIC_FEINT_HEAD: str = "sequence_head_with_metric_feint"
ORNAMENTED_HEAD: str = "sequence_head_with_turn"
THINNED_HEAD: str = "sequence_head_with_thinning"
FIGURE_ROLES: frozenset[str] = frozenset({FIGURE_STATE, FIGURE_RESTATE, FIGURE_FREE})


@dataclass(frozen=True)
class FigurePlan:
    """Per piece-bar: the role, the right hand's rhythm cell (durations summing to the bar), for a restated bar its
    diatonic shift from the bar before (0 elsewhere), and the left hand's rhythm cell. A restated bar repeats the
    previous bar's cell, and the piece's first bar cannot restate (there is nothing before it)."""
    roles:  tuple[str, ...]
    cells:  tuple[tuple[Fraction, ...], ...]
    shifts: tuple[int, ...]
    lower_cells: tuple[tuple[Fraction, ...], ...]   # the left hand's rhythm per piece-bar (beat_bass strikes on it)
    grips: GripPlan | None = None                   # where each hand grips (G3d); None: no grip planned
    # per piece-bar, whether a FREE bar arpeggiates (the phrase plan's P4, `planner.phrase_line`); empty: none drawn
    arpeggios: tuple[bool, ...] = ()
    # per piece-bar, the bar's two-tune plan or None (scarlatti_two_tunes.md S5); empty: no topic drawn
    two_tunes: tuple[TwoTuneBar | None, ...] = ()

    turn_bars: tuple[int, ...] = ()            # ornament signs on returning bars' opening attacks

    def __post_init__(self) -> None:
        assert tuple(sorted(set(self.turn_bars))) == self.turn_bars and all(
            0 <= bar < len(self.cells) for bar in self.turn_bars), "turn bars must be ordered, unique figure-plan bars"
        n: int = len(self.roles)
        assert n and len(self.cells) == n and len(self.shifts) == n and len(self.lower_cells) == n, (
            f"a figure plan needs one role, cell, shift and left-hand cell per bar; got {n} roles, "
            f"{len(self.cells)} cells, {len(self.shifts)} shifts, {len(self.lower_cells)} left-hand cells")
        unknown: set[str] = set(self.roles) - FIGURE_ROLES
        assert not unknown, f"unknown figure role(s) {sorted(unknown)}; the roles are {sorted(FIGURE_ROLES)}"
        assert self.roles[0] != FIGURE_RESTATE, "the piece's first bar has no bar before it to restate"
        bar: Fraction = sum(self.cells[0], Fraction(0))
        for i, (role, cell, shift) in enumerate(zip(self.roles, self.cells, self.shifts)):
            assert cell and all(d > 0 for d in cell) and sum(cell, Fraction(0)) == bar, (
                f"figure plan bar {i}: cell {cell} is not a positive bar of {bar}")
            lh: tuple[Fraction, ...] = self.lower_cells[i]
            assert lh and all(d > 0 for d in lh) and sum(lh, Fraction(0)) == bar, (
                f"figure plan bar {i}: left-hand cell {lh} is not a positive bar of {bar}")
            assert role == FIGURE_RESTATE or shift == 0, f"figure plan bar {i}: a {role} bar carries shift {shift}"
            assert role != FIGURE_RESTATE or cell == self.cells[i - 1], (
                f"figure plan bar {i}: a restated bar repeats the previous bar's rhythm {self.cells[i - 1]}, got {cell}")
        assert self.grips is None or grips_fit(grips=self.grips, cells=self.cells, lower_cells=self.lower_cells)
        assert not self.arpeggios or (len(self.arpeggios) == n and all(
            r == FIGURE_FREE for r, a in zip(self.roles, self.arpeggios) if a)), (
            "the arpeggio flags are one per bar and set only on FREE bars")
        assert not self.two_tunes or (len(self.two_tunes) == n and all(
            t is None or (len(c) == 3 if t.rule == TWO_TUNE_TRIPLE else len(c) % 2 == 0)  # lawcheck: L028 a note count's parity (pairs of notes), one unit
            for t, c in zip(self.two_tunes, self.cells))), (
            "the two-tune plans are one per bar, a triple on a cell of three notes, every other on pairs")
