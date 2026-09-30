"""The one definition of "a cell stated in sequence" (theory.cell_sequence; subject_quality_first.md P1(c)): a
2-4 interval cell in consecutive blocks at one constant transposition, a block that continues a stepwise run
excluded. The rows are the listener-named committed subjects (C major, level 0 = the opening note)."""
import pytest

from theory.cell_sequence import chained_statements, continues_run, diffs, longest_sequence_statements

# prize_C_82_00, the operator's "a 3-note scale sequenced by thirds": G A B | E F G | C D E, then E G.
_PRIZE_C_82_00: list[int] = [0, 1, 2, -2, -1, 0, -4, -3, -2, 5, 7]
# prize_C_67_2641, the operator's "lovely" 004: the scale head stated twice, then it moves on.
_PRIZE_C_67_2641: list[int] = [0, 1, 2, -2, -1, 0, 2]


def check_the_named_scale_sequence_is_three_statements() -> None:
    """prize_C_82_00 states the cell [1, 1] three times, down a third each time."""
    assert longest_sequence_statements(_PRIZE_C_82_00) == 3
    assert chained_statements(_PRIZE_C_82_00, 0, [1, 1]) == 3


def check_the_lovely_subject_states_its_cell_twice() -> None:
    """prize_C_67_2641 states its head cell twice: under the bound, never flagged."""
    assert longest_sequence_statements(_PRIZE_C_67_2641) == 2


def check_a_plain_run_is_never_its_own_sequence() -> None:
    """MUST-REJECT: C D E F G A B is a scale going on, not C D E sequenced -- 1 statement, never 2 or 3, up or
    down. Without the run exclusion the rising line would read as [1, 1] stated at a fourth."""
    assert longest_sequence_statements(list(range(7))) == 1
    assert longest_sequence_statements(list(range(6, -1, -1))) == 1
    assert longest_sequence_statements(list(range(12))) == 1


def check_the_run_exclusion_is_a_stepwise_seam_in_the_cells_direction_only() -> None:
    """A monotone step cell whose seam turns back, or skips on, is a real restatement."""
    assert continues_run([1, 1], 1) and continues_run([-1, -1, -1], -1)
    assert not continues_run([1, 1], -1) and not continues_run([1, 1], 2) and not continues_run([1, 2], 1)
    assert longest_sequence_statements([0, 1, 2, 1, 2, 3, 2, 3, 4]) == 3   # up a step each time, seam back


def check_a_one_interval_cell_is_never_counted() -> None:
    """A single interval is a step or a leap, not a figure: C E D F E G is no sequence of the third [2], and
    chained_statements refuses to count one."""
    assert longest_sequence_statements([0, 2, 1, 3, 2, 4]) == 1
    with pytest.raises(AssertionError, match="intervals"):
        chained_statements([0, 2, 1, 3, 2, 4], 0, [2])


def check_a_same_pitch_restatement_counts() -> None:
    """A transposition of 0 (the same pitches again) is a statement: C D C C D C C D C states [1, -1] three
    times."""
    assert longest_sequence_statements([0, 1, 0, 0, 1, 0, 0, 1, 0]) == 3
    assert longest_sequence_statements([0, 1, 2, 0, 1, 2]) == 2


def check_the_transposition_must_stay_constant() -> None:
    """Blocks at a changing transposition are not one sequence: down a third, then down a second, is 2."""
    assert longest_sequence_statements([0, 1, 2, -2, -1, 0, -3, -2, -1]) == 2


def check_a_line_too_short_for_a_cell_has_none() -> None:
    """Two notes hold no 2-interval cell."""
    assert longest_sequence_statements([0, 1]) == 0
    assert diffs([0, 2, 1]) == [2, -1]
