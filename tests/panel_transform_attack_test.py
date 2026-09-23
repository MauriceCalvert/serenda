"""A figure must ATTACK at every chord window's start, whatever transform a bar plays (theory.cell_attack).

The half-bar clock re-seats the running figure onto the new chord at the window's start. The drawn head was
held to that (`spun_seat.cell_seats_spans`), but a panel's transform was not: the terminal liquidation
augments the head, and BWV 922's `1/16 3/16 1/16 3/16` doubled holds its 3/8 across a 2/4 bar's half -- the
prelude Cm/klage seed-1001 refusal (prelude_break_plan.md S5.3, B3 defect 2026-09-17). Every positive here
sits beside the case the rule must REJECT.
"""
from fractions import Fraction

from common.domain import FigurationSpec, GestureCell, HarmonicGrid, HarmonicSlot
from composition_model.device_schedule_seat import _rederive_cell
from planner.cell_transforms import augment_cell, diminish_cell
from theory.cell_attack import attacks_at, attacks_every_chord

_TWO_FOUR: Fraction = Fraction(1, 2)
# BWV 922's figure as the motion-prelude pool carries it.
_CELL_922: GestureCell = GestureCell(
    intervals=(-7, 7, -7),
    durations=(Fraction(1, 16), Fraction(3, 16), Fraction(1, 16), Fraction(3, 16)))
# An even eighth-note figure: diminished it runs sixteenths, still attacking the half.
_EIGHTHS: GestureCell = GestureCell(intervals=(1, 1, -1), durations=tuple(Fraction(1, 8) for _ in range(4)))


def _grid(*, bars: int, split: bool) -> HarmonicGrid:
    """2/4 bars in C, each holding I, or split at its half onto IV (the half-bar clock's shape)."""
    halves: tuple = ((Fraction(0), Fraction(1, 4), 0, "I"), (Fraction(1, 4), Fraction(1, 2), 5, "IV"))
    whole: tuple = ((Fraction(0), _TWO_FOUR, 0, "I"),)
    return HarmonicGrid(slots=tuple(
        HarmonicSlot(start=(b * _TWO_FOUR) + lo, end=(b * _TWO_FOUR) + hi, local_key="C", function="T",
                     numeral=numeral, root_pc=root, chord_pcs=frozenset({root, (root + 4) % 12, (root + 7) % 12}),
                     raised_natural_pcs=frozenset(), is_dominant_prep=False)
        for b in range(bars) for lo, hi, root, numeral in (halves if split else whole)))


def _panel(cell: GestureCell) -> FigurationSpec:
    return FigurationSpec(start_bar=1, bars=2, from_key="C", lead_voice=0, progression=(1, 4),
                          spun_cell=cell, elaborate=True)


def check_the_augmented_922_does_not_attack_the_half_of_a_2_4_bar() -> None:
    """REJECT, the measured fact: doubled, 922 attacks at 0 and 1/8 and holds 3/8 through the half."""
    held = augment_cell(cell=_CELL_922)
    assert not attacks_at(cell=held, offset=Fraction(1, 4))
    assert attacks_at(cell=_CELL_922, offset=Fraction(1, 4)), "unaugmented, 922 attacks the half"
    assert not attacks_every_chord(cell=held, bar=1, bar_length=_TWO_FOUR, grid=_grid(bars=1, split=True))
    assert attacks_every_chord(cell=held, bar=1, bar_length=_TWO_FOUR, grid=_grid(bars=1, split=False))


def check_a_liquidation_that_would_hold_across_a_chord_change_plays_the_head() -> None:
    """REJECT (the seed-1001 refusal): over split bars the augmented panel is not applied."""
    played = _rederive_cell(_panel(augment_cell(cell=_CELL_922)), probe=_CELL_922, head=_CELL_922,
                            grid=_grid(bars=2, split=True), bar_length=_TWO_FOUR, metre=(2, 4))
    assert played == _CELL_922


def check_the_same_liquidation_keeps_its_ritard_where_the_bars_hold() -> None:
    """POSITIVE: the drop is the split's, not the transform's -- over bars holding one chord each the
    panel keeps its augmentation."""
    played = _rederive_cell(_panel(augment_cell(cell=_CELL_922)), probe=_CELL_922, head=_CELL_922,
                            grid=_grid(bars=2, split=False), bar_length=_TWO_FOUR, metre=(2, 4))
    assert played == augment_cell(cell=_CELL_922)


def check_a_diminished_panel_is_kept_over_split_bars() -> None:
    """POSITIVE: a diminution only adds attacks, so the climax panel keeps it over the split."""
    played = _rederive_cell(_panel(diminish_cell(cell=_EIGHTHS)), probe=_EIGHTHS, head=_EIGHTHS,
                            grid=_grid(bars=2, split=True), bar_length=_TWO_FOUR, metre=(2, 4))
    assert played == diminish_cell(cell=_EIGHTHS)


def check_a_plain_span_plays_the_head() -> None:
    """A span carrying the probe itself becomes the drawn head, whatever the grid."""
    assert _rederive_cell(_panel(_EIGHTHS), probe=_EIGHTHS, head=_CELL_922,
                          grid=_grid(bars=2, split=True), bar_length=_TWO_FOUR, metre=(2, 4)) == _CELL_922


# A running-16th head in 3/8 (the metre prelude 4 composes its close in): augmented it runs 8ths.
_THREE_EIGHT: Fraction = Fraction(3, 8)
_SIXTEENTHS: GestureCell = GestureCell(intervals=(1, 1, -1, -1, 2), durations=(Fraction(1, 16),) * 6)
# A 16th figure filling a 2/4 bar: augmented, it runs 8ths across the same bar.
_SIXTEENTHS_24: GestureCell = GestureCell(
    intervals=(1, 1, -1, -1, 2, -2, 1), durations=(Fraction(1, 16),) * 8)


def _grid_38(*, bars: int) -> HarmonicGrid:
    """3/8 bars in C, each holding I -- so the augmented figure attacks every chord and only the peer
    rule can refuse it."""
    return HarmonicGrid(slots=tuple(
        HarmonicSlot(start=b * _THREE_EIGHT, end=(b + 1) * _THREE_EIGHT, local_key="C", function="T",
                     numeral="I", root_pc=0, chord_pcs=frozenset({0, 4, 7}),
                     raised_natural_pcs=frozenset(), is_dominant_prep=False)
        for b in range(bars)))


def _dialogue_panel(cell: GestureCell) -> FigurationSpec:
    return FigurationSpec(start_bar=1, bars=2, from_key="C", lead_voice=0, progression=(1, 1),
                          spun_cell=cell, elaborate=True, figure_family="spun_dialogue")


def check_a_dialogue_liquidation_into_eighths_in_three_eight_plays_the_head() -> None:
    """REJECT (operator ruling 2026-09-23): a moving-peer dialogue panel may not run in 8ths in 3/8,
    so the 16th head's augmentation stays off it even though every chord is attacked."""
    played = _rederive_cell(_dialogue_panel(augment_cell(cell=_SIXTEENTHS)), probe=_SIXTEENTHS,
                            head=_SIXTEENTHS, grid=_grid_38(bars=2), bar_length=_THREE_EIGHT,
                            metre=(3, 8))
    assert played == _SIXTEENTHS


def check_the_same_liquidation_keeps_its_ritard_off_the_dialogue() -> None:
    """POSITIVE: the refusal is the peer's -- a panel with no moving peer keeps the augmentation."""
    played = _rederive_cell(_panel(augment_cell(cell=_SIXTEENTHS)), probe=_SIXTEENTHS,
                            head=_SIXTEENTHS, grid=_grid_38(bars=2), bar_length=_THREE_EIGHT,
                            metre=(3, 8))
    assert played == augment_cell(cell=_SIXTEENTHS)


def check_a_dialogue_liquidation_into_eighths_in_two_four_keeps_its_ritard() -> None:
    """POSITIVE: no operator ruling refuses 8ths in 2/4, so the dialogue panel augments."""
    played = _rederive_cell(_dialogue_panel(augment_cell(cell=_SIXTEENTHS_24)), probe=_SIXTEENTHS_24,
                            head=_SIXTEENTHS_24, grid=_grid(bars=2, split=False), bar_length=_TWO_FOUR,
                            metre=(2, 4))
    assert played == augment_cell(cell=_SIXTEENTHS_24)

