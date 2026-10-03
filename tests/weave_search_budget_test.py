"""The weave search's budget and refusal report (`weave.weave_search_budget`)."""
from fractions import Fraction

from weave.weave_note import Placed
from weave.weave_search_budget import SearchBudget


def _p(onset: Fraction, duration: Fraction) -> Placed:
    return Placed(pitch=60, onset=onset, duration=duration, voice=0, degree=1, role="subject", prov="t", local_key="C")


def check_the_budget_is_spent_after_its_nodes() -> None:
    budget = SearchBudget(nodes=1)
    assert not budget.spent()
    assert budget.spent()


def check_a_faulting_block_is_refused_and_its_kinds_recorded_at_its_onset() -> None:
    budget = SearchBudget(nodes=9)
    assert not budget.refuses([], [_p(Fraction(0), Fraction(1))], frozenset())
    assert budget.refuses([_p(Fraction(0), Fraction(1))], [_p(Fraction(1), Fraction(1, 2))],
                          frozenset({("masked_resolution", Fraction(1), (0, 1))}))
    assert budget.furthest == Fraction(1)
    assert budget.report((4, 4)) == "the furthest clean prefix ended in bar 2; refused there by {'masked_resolution': 1}"
