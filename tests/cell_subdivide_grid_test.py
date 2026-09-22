"""`can_subdivide` must admit a cell only when the SUBDIVISION is a legal duration.

The old gate asked how long the source note was -- `durations[-1] >= _GRID_UNIT * 2`, i.e.
at least a quaver. That is necessary and not sufficient, because a DOTTED value is two grid
units and still halves off the vocabulary: a dotted quaver (3/16) halves to 3/32, which
`VALID_DURATIONS` excludes by a deliberate decision recorded in `common/constants_duration.py`
("the DOTTED semiquaver is deliberately still absent").

Measured 2026-09-22 over the committed cell pools, **19 cells passed the old gate and produced
a duration no note may carry** -- eleven halving to 3/32, seven to 5/32 and one to 9/32 -- in
`corpus_wide_cells.yaml`, `motion_preludes_cells.yaml`, `preludes_cells.yaml` and
`cell_vocabulary.yaml`. L006 makes such a duration illegal, and `subdivide_cell`'s own assert
consulted `can_subdivide`, so it was guarding the wrong property and let every one through.

This file is written around the REJECTIONS. The repair must throw out exactly the dotted and
tied values and must not widen the vocabulary on its way past: a semiquaver-final cell halves
to a legal demisemiquaver and is STILL refused, because admitting it would hand two new
derivations to all 64 semiquaver-final cells in the pools, which is a vocabulary change and not
a bug fix.
"""
from fractions import Fraction

from common.constants_duration import VALID_DURATIONS
from common.domain import GestureCell
from planner.cell_derivations import derived_companions
from planner.cell_transforms import can_subdivide, subdivide_cell


def _cell(last: Fraction) -> GestureCell:
    """A three-note cell whose LAST duration is the one under test."""
    return GestureCell(
        intervals=(1, 1), durations=(Fraction(1, 16), Fraction(1, 16), last),
    )


# ---------------------------------------------------------------------------
# Admitted -- every value whose half is in the vocabulary and at least a 16th
# ---------------------------------------------------------------------------


def check_the_plain_binary_values_still_subdivide() -> None:
    """Minim, crotchet and quaver halve to crotchet, quaver and semiquaver. None of
    these moved, and the repair must not have touched them."""
    for last in (Fraction(1, 2), Fraction(1, 4), Fraction(1, 8)):
        assert can_subdivide(cell=_cell(last)), f"{last} must still subdivide"


def check_the_dotted_crotchet_still_subdivides_because_its_half_is_legal() -> None:
    """3/8 -> 3/16 is a DOTTED value halving to another dotted value that IS in the
    vocabulary. So "dotted" is not the discriminator -- legality of the half is."""
    assert can_subdivide(cell=_cell(Fraction(3, 8)))
    assert Fraction(3, 16) in VALID_DURATIONS


# ---------------------------------------------------------------------------
# Fixtures the gate MUST REJECT -- the defect this file exists for
# ---------------------------------------------------------------------------


def check_the_dotted_quaver_is_refused_because_it_halves_to_a_dotted_semiquaver() -> None:
    """3/16 -> 3/32. The single commonest case: eleven of the nineteen. It passed the
    old `>= 1/8` gate because a dotted quaver IS three grid units."""
    assert Fraction(3, 32) not in VALID_DURATIONS, "premise: 3/32 is not carriable"
    assert not can_subdivide(cell=_cell(Fraction(3, 16)))


def check_the_tied_values_are_refused() -> None:
    """5/16 -> 5/32 and 9/16 -> 9/32, the other eight. Both are longer than a quaver,
    so a length test can never catch them."""
    for last in (Fraction(5, 16), Fraction(9, 16)):
        assert last > Fraction(1, 8), "premise: a length gate admits these"
        assert (last / 2) not in VALID_DURATIONS
        assert not can_subdivide(cell=_cell(last))


def check_the_semiquaver_is_still_refused_so_the_repair_widens_nothing() -> None:
    """1/16 -> 1/32 IS a legal duration, and the cell is refused anyway. The floor is
    held deliberately: this is a bug fix, not a vocabulary widening, and there are 64
    semiquaver-final cells in the committed pools that would each gain two derivations."""
    assert Fraction(1, 32) in VALID_DURATIONS, "premise: the half is legal"
    assert not can_subdivide(cell=_cell(Fraction(1, 16)))


# ---------------------------------------------------------------------------
# The property, stated over the whole vocabulary rather than case by case
# ---------------------------------------------------------------------------


def check_no_admitted_cell_can_produce_an_illegal_duration() -> None:
    """The invariant the old gate broke: whatever `can_subdivide` admits, every duration
    `subdivide_cell` then emits is carriable. Swept over the entire vocabulary plus the
    off-vocabulary values the pools actually contain."""
    probe: list[Fraction] = sorted(
        VALID_DURATIONS | {Fraction(3, 16), Fraction(5, 16), Fraction(9, 16),
                           Fraction(3, 32), Fraction(5, 32)}
    )
    admitted: list[Fraction] = []
    for last in probe:
        cell: GestureCell = _cell(last)
        if not can_subdivide(cell=cell):
            continue
        admitted.append(last)
        for d in subdivide_cell(cell=cell, direction=1).durations:
            assert d in VALID_DURATIONS, (
                f"subdividing a {last} last note emitted {d}, which no note may carry"
            )
    assert admitted, "the sweep proved nothing: no value was admitted at all"


def check_the_derivation_menu_never_offers_an_illegal_subdivision() -> None:
    """The same invariant one layer out, where it actually bit: `derived_companions` is what
    the scheduler reads, and it consults `can_subdivide` before adding `sub+`/`sub-`.

    Scoped to the SUBDIVISION verbs deliberately. The other verbs preserve the head's own
    durations, so a head carrying a tied 5/16 hands 5/16 to `inv` and `retro` as well --
    which is a question about what the mined pools contain, not about this gate, and
    asserting it here would make this file fail for someone else's reason."""
    for last in (Fraction(3, 16), Fraction(5, 16), Fraction(9, 16),
                 Fraction(1, 8), Fraction(1, 4), Fraction(3, 8)):
        subs = [(name, cell) for name, cell in derived_companions(head=_cell(last))
                if name.startswith("sub")]
        for name, derived in subs:
            for d in derived.durations:
                assert d in VALID_DURATIONS or d in _cell(last).durations, (
                    f"derivation {name!r} of a {last} last note INTRODUCED {d}, "
                    f"which no note may carry and which the head did not contain"
                )
        if (last / 2) not in VALID_DURATIONS:
            assert not subs, (
                f"a {last} last note halves to {last / 2}, off the vocabulary, "
                f"and the menu still offered {[n for n, _ in subs]}"
            )
