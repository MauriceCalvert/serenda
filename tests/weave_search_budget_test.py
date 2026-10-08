"""The weave search's budget and refusal report (`weave.weave_search_budget`)."""
from collections import Counter
from dataclasses import replace
from fractions import Fraction

from common.domain_realisation_entry import EntryRealisation
from common.testing.dto_builders import a_entry_spec
from weave.weave_note import Placed
from weave.weave_search_budget import CLEAN, SearchBudget, variation_report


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


def check_a_varied_seat_is_tallied_by_kind_and_clean_at_its_entry() -> None:
    """A varied seat's refusing kinds and its clean pass are tallied at the entry's onset; a plain seat is not."""
    budget = SearchBudget(nodes=9)
    onset = Fraction(3)
    assert budget.refuses([], [_p(onset, Fraction(1))], frozenset({("parallel_perfect", onset, (0, 1))}), varied=True)
    assert not budget.refuses([], [_p(onset, Fraction(1))], frozenset(), varied=True)
    assert budget.refuses([], [_p(onset, Fraction(1))], frozenset({("range", onset, (0,))}))
    assert budget.varied == {onset: Counter({"parallel_perfect": 1, CLEAN: 1})}


def check_the_variation_report_names_the_variant_that_sounded_or_the_plain_complex() -> None:
    budget = SearchBudget(nodes=9)
    budget.varied[Fraction(3)] = Counter({"parallel_perfect": 2})
    variants = (((0, 1),), ((0, 2),))
    entries = [replace(a_entry_spec(bar=4), varied=variants), replace(a_entry_spec(bar=6), varied=variants),
               a_entry_spec(bar=8)]
    rows = (_row(4, None), _row(6, 1), _row(8, None))
    assert variation_report(budget, entries, rows, (4, 4)) == (
        "L2w Variation bar 4: sounded the plain complex; varied seats {'parallel_perfect': 2}",
        "L2w Variation bar 6: sounded variant 2 of 2; varied seats {}")


def _row(bar: int, variant: int | None) -> EntryRealisation:
    return EntryRealisation(bar=bar, planned_treatment="statement", kind="statement", lead=0, follower=None, level=0,
                            want=0, axis=None, delay=None, kept=None, lines=(), deviations=(), variant=variant)
