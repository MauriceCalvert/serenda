"""The walk's lawful STARTS (`weave_walk_start`, design_fortspinnung.md S8.13.20 C5): a (seat, lead-in) whose joins
from the foundation's last note are unlawful is never enumerated -- a walk with none returns at once, nothing cut and
no node spent (what enumerating its candidates produced), and a walk with one enumerates as before.

The fixture episode (`tests.weave_walk_fixture`): bars 3-4 of A minor 4/4; the foundation's last note before it is E3
by default -- from E5 every seat of the bass compass lies beyond an octave (N4).
"""
from fractions import Fraction

from tests.weave_walk_fixture import note, walk_context, walk_frame
from weave.weave_note import Placed
from weave.weave_run_place import heard
from weave.weave_search_budget import SearchBudget
from weave.weave_walk_reach import reachable
from weave.weave_walk_search import WalkSearch
from weave.weave_walk_start import lawful_starts
from weave.weave_walk_step import prev_bass

F = Fraction
EP = F(2)
_RUN: list[Placed] = [Placed(pitch=p, onset=t, duration=d, voice=v, degree=1, role="CS1", prov="", local_key="Am")
                      for v, p, t, d in ((0, 69, EP, F(1)), (1, 57, EP, F(1, 2)), (1, 60, EP + F(1, 2), F(1, 2)))]


def _frame(before: int):
    return walk_frame(notes=[n if n.voice != 2 or n.onset >= EP else note(2, before, n.onset, n.duration)
                             for n in walk_context()])


def _search(before: int) -> tuple[WalkSearch, SearchBudget]:
    fr = _frame(before)
    budget = SearchBudget(nodes=600)
    search = WalkSearch(fr=fr, budget=budget, reach=reachable(fr, heard(fr, list(_RUN))))
    return search, budget


def check_no_seat_starts_lawfully_from_e5() -> None:
    fr = _frame(76)
    assert lawful_starts(fr, 0, prev_bass(fr)) == []


def check_a_walk_that_cannot_start_returns_at_once_nothing_cut_no_node_spent() -> None:
    search, budget = _search(76)
    assert search.walk(list(_RUN)) is None
    assert budget.nodes == 600 and search.cuts == 0 and search.deepest == 0 and not search.failed


def check_a_walk_with_a_lawful_start_enumerates() -> None:
    fr = _frame(52)
    assert lawful_starts(fr, 0, prev_bass(fr)), "from E3 a third and a fifth below are lawful"
    search, budget = _search(52)
    search.walk(list(_RUN))
    assert budget.nodes < 600, "candidates were drawn"
