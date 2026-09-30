"""The operations' seam contract (counterpoint.spin_seam; subject_quality_first.md P5, addendum A3/A4): the operation
context, the entry draw and the seam predicate, with the DEFECT-DEMONSTRATION fixtures that prove the contract is
not vacuous -- the canons' own sequence restarts a seventh down and re-strikes at its seam. C major and level 0 = C
unless stated."""
import random
from fractions import Fraction

import pytest

from common.constants import SPIN_OPERATIONS
from counterpoint.gesture_figure import currency, run_band
from counterpoint.gesture_legal import realise
from counterpoint.gesture_spin import Currency, sequence
from counterpoint.spin_seam import SpinContext, admissible, clean_seam, draw_entry, line_degrees, realised
from counterpoint.spin_table import SpinTable, spin_tables

_EIGHTH: Fraction = Fraction(1, 8)
_UNIT: Fraction = Fraction(1, 16)


def _ctx(head: tuple[int, ...] = (0, 2, 4), key: str = "C", opening: int = 1,
         table: SpinTable | None = None) -> SpinContext:
    h = len(head)
    return SpinContext(head_levels=head, head_values=(_EIGHTH,) * h, head_class="arpeggio",
                       opening_degree=opening, home_key=key, metre=(4, 4), h=h,
                       table=table if table is not None else spin_tables()[h], unit=_UNIT)


def _ok(line: list[int], cand: list[int], ctx: SpinContext | None = None, *, restatement: bool = False,
        leap_fill_seam: bool = False) -> bool:
    return admissible(line_levels=line, cand_levels=cand, ctx=ctx if ctx is not None else _ctx(),
                      restatement=restatement, leap_fill_seam=leap_fill_seam)


def _unison_only_table() -> SpinTable:
    """A fixture h = 3 table in which every operation enters only by the unison."""
    return SpinTable(subjects=1, no_operation=0, roles={operation: {"only": 1} for operation in SPIN_OPERATIONS},
                     k={}, entry={operation: {0: 3} for operation in SPIN_OPERATIONS}, params={}, rhythm_kept={},
                     hold={}, hold_role={}, hold_operation={})


def check_the_context_refuses_a_head_it_cannot_read() -> None:
    """MUST-REJECT: h unequal to the head, a head not from level 0, head values missing, degree 8."""
    with pytest.raises(AssertionError, match="head"):
        SpinContext(head_levels=(0, 2, 4), head_values=(_EIGHTH,) * 3, head_class="arpeggio", opening_degree=1,
                    home_key="C", metre=(4, 4), h=4, table=spin_tables()[4], unit=_UNIT)
    with pytest.raises(AssertionError, match="level 0"):
        _ctx(head=(1, 2, 4))
    with pytest.raises(AssertionError, match="head"):
        SpinContext(head_levels=(0, 2, 4), head_values=(_EIGHTH,) * 2, head_class="arpeggio", opening_degree=1,
                    home_key="C", metre=(4, 4), h=3, table=spin_tables()[3], unit=_UNIT)
    with pytest.raises(AssertionError, match="degree"):
        _ctx(opening=8)


def check_admissible_refuses_a_unison_entry_and_a_zero_interval() -> None:
    """MUST-REJECT (R1 by construction): the operation's first note on the incoming note; a repeat inside the operation."""
    assert not _ok([0, 2, 4], [4, 3, 2])
    assert not _ok([0, 2, 4], [3, 3, 2])
    assert _ok([0, 2, 4], [3, 2, 1])


def check_admissible_refuses_an_oscillation_across_the_seam() -> None:
    """MUST-REJECT (D006): C E F, then E F -- the intervals +1, -1, +1 across the join."""
    assert not _ok([0, 2, 3], [2, 3])
    assert _ok([0, 2, 3], [2, 1])


def check_admissible_refuses_an_over_cap_ambitus() -> None:
    """MUST-REJECT: C E G C' then A' B' C'' spans two octaves, over gesture_legal.AMBITUS_CAP_ST."""
    assert not _ok([0, 2, 4, 7], [9, 11, 12])
    assert _ok([0, 2, 4, 7], [9, 8, 6])


def check_a_seventh_restart_is_refused_and_leap_fills_rising_seventh_is_not() -> None:
    """MUST-REJECT: an operation entered by a seventh down, even as a leap-fill ("figures restarted by a drop of a
    seventh"); a rising seventh is refused except as LEAP_FILL's seam-form leap."""
    assert not _ok([0, 2, 4], [-2, -1, 0])
    assert not _ok([0, 2, 4], [-2, -1, 0], leap_fill_seam=True)
    assert not _ok([0, 1, 2], [8, 7, 6])
    assert _ok([0, 1, 2], [8, 7, 6], leap_fill_seam=True)


def check_an_octave_is_refused_at_a_restatement_entry_only() -> None:
    """MUST-REJECT at a restatement entry: C E G, then the G an octave below ("falls off a ledge to start again
    lower"); the same octave entering any other operation is clean."""
    assert not _ok([0, 2, 4], [-3, -2, -1], restatement=True)
    assert _ok([0, 2, 4], [-3, -2, -1])


def check_an_altered_seam_is_refused() -> None:
    """MUST-REJECT: C D F, then B -- a tritone into the operation."""
    assert not _ok([0, 1, 3], [6, 7])
    assert _ok([0, 1, 3], [5, 4])


def check_the_leading_note_duty_is_carried_into_the_operation() -> None:
    """MUST-REJECT: C E G B owes B a rise, and A G walks away from it (LN-a); C G B then G drops the leading note
    (LN-b). The same levels in A minor fall from G by a step, so G is the subtonic and owes nothing."""
    assert not _ok([0, 2, 4, 6], [5, 4])
    assert _ok([0, 2, 4, 6], [7, 5])
    assert not _ok([0, 4, 6], [4, 5])
    assert _ok([0, 2, 4, 6], [5, 4], _ctx(key="Am"))


def check_the_heads_interior_owes_no_duty() -> None:
    """Bach's head C E G B A G holds its leading-note duty inside itself: nothing after it is refused for it. A
    five-note head C E G B A leaves the duty open, and a spin G walks away from it."""
    six = _ctx(head=(0, 2, 4, 6, 5, 4))
    assert _ok([0, 2, 4, 6, 5, 4], [3, 2], six)
    five = _ctx(head=(0, 2, 4, 6, 5))
    assert not _ok([0, 2, 4, 6, 5], [4, 3], five)


def check_the_running_restrike_count_is_live() -> None:
    """MUST-REJECT: a line already over R1's cap is refused whatever joins it (the check is a live falsifier,
    though no operation can add a re-strike)."""
    head = (0, 0, 2, 2)
    assert not _ok(list(head), [3, 1], _ctx(head=head))
    assert _ok([0, 0, 2, 4], [3, 1], _ctx(head=(0, 0, 2, 4)))


def check_defect_demonstration_the_canons_sequence_restarts_a_seventh_down() -> None:
    """DEFECT DEMONSTRATION: gesture_spin.sequence restates the arpeggio head C E G's cell [2, 2] at seq_step 2 as
    A C E -- entered from G by a seventh DOWN, which the seam predicate refuses."""
    draw = Currency(currency("F.arpeggio"), _UNIT, run_band("F.arpeggio"), random.Random(0))
    restated = [level for level, _cells in sequence([2, 2], seq_step=2, reps=1, currency=draw, budget_cells=64)]
    assert restated == [-2, 0, 2]
    assert restated[0] - 4 == -6                                    # a seventh down from G
    assert not clean_seam(levels=[0, 2, 4, *restated], at=3, ctx=_ctx(), restatement=True, leap_fill_seam=False)
    assert not _ok([0, 2, 4], restated, restatement=True)


def check_defect_demonstration_the_canons_sequence_restrikes_at_its_seam() -> None:
    """DEFECT DEMONSTRATION: a falling scale head C B A restated by its cell [-1, -1] at seq_step 2 starts again ON
    the A it ended on -- a re-strike the seam predicate refuses."""
    draw = Currency(currency("F.scale"), _UNIT, run_band("F.scale"), random.Random(0))
    restated = [level for level, _cells in sequence([-1, -1], seq_step=2, reps=1, currency=draw, budget_cells=64)]
    assert restated[0] == -2
    assert not _ok([0, -1, -2], restated, _ctx(head=(0, -1, -2)), restatement=True)


def check_block_seams_are_judged_on_the_whole_line() -> None:
    """A second block entered by an octave (a restatement entry) is refused; entered by a third, clean."""
    ctx = _ctx()
    assert not clean_seam(levels=[0, 2, 4, 3, 2, 9, 8], at=5, ctx=ctx, restatement=True, leap_fill_seam=False)
    assert clean_seam(levels=[0, 2, 4, 3, 2, 4, 3], at=5, ctx=ctx, restatement=True, leap_fill_seam=False)
    with pytest.raises(AssertionError, match="LEAP_FILL"):
        clean_seam(levels=[0, 2, 4], at=1, ctx=ctx, restatement=True, leap_fill_seam=True)


def check_realised_intervals_are_gesture_legals() -> None:
    """IDENTITY within one run (A007): over random lines in four keys at both opening degrees, the seam
    predicate's realisation has gesture_legal.realise's intervals, alteration and span."""
    rng = random.Random(29)
    for key in ("C", "G", "Am", "Dm"):
        for opening in (1, 5):
            ctx = _ctx(key=key, opening=opening)
            for _ in range(150):
                levels = [0]
                for _ in range(rng.randint(3, 16)):
                    levels.append(levels[-1] + rng.choice((-4, -3, -2, -1, 1, 2, 3, 4, 7)))
                ours, alteration = realised(levels=levels, ctx=ctx)
                degrees = tuple(line_degrees(levels=levels, opening_degree=opening))
                theirs, their_alt = realise(degrees, tuple(levels), (_EIGHTH,) * len(levels), key, (4, 4))
                assert len(theirs) == len(ours) == len(levels)
                assert [b - a for a, b in zip(ours, ours[1:])] == [b - a for a, b in zip(theirs, theirs[1:])]
                assert alteration == their_alt
                assert max(ours) - min(ours) == max(theirs) - min(theirs)


def check_draw_entry_never_offers_the_unison() -> None:
    """Over the committed table, every drawable operation at every head length enters off the incoming note."""
    rng = random.Random(7)
    for h, table in spin_tables().items():
        ctx = _ctx(head=tuple(range(h)), table=table)
        for operation in SPIN_OPERATIONS:
            if not table.drawable(operation):
                continue
            drawn = {draw_entry(operation=operation, ctx=ctx, rng=rng) for _ in range(60)}
            assert 0 not in drawn and drawn <= set(table.entries(operation))


def check_draw_entry_refuses_a_unison_only_operation_by_name() -> None:
    """MUST-REJECT: an operation Bach entered only by the unison is not drawable; asking names it."""
    ctx = _ctx(table=_unison_only_table())
    with pytest.raises(AssertionError, match="'neigh'"):
        draw_entry(operation="neigh", ctx=ctx, rng=random.Random(0))
