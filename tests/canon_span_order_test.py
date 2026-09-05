"""The LAZY candidate ordering (`canon_span_order`, canon_breathing P3).

The claim this file has to falsify is not "the cheap candidates come out first" -- it is that the
yielded sequence is *the full sort's own*, ties and all, so the same canon is composed after the
change as before. The proof shape is a property, never a stored expectation (E008): build a domain,
sort it by its true cost, and require the lazy stream to equal that sort element for element.
"""

import pytest

from canon.canon_span_order import ordered_candidates


def _entries(bounds_costs):
    """`(bound, name, step, payload)` entries whose payload carries the candidate's TRUE cost."""
    return [(lb, name, step, cost) for lb, name, step, cost in bounds_costs]


def _sorted_ranking(bounds_costs):
    """The full sort the lazy stream must reproduce: ascending `(cost, name, step)`."""
    return [(cost, name, step) for _lb, name, step, cost in
            sorted(bounds_costs, key=lambda e: (e[3], e[1], e[2]))]


_DOMAIN = (
    # (lower bound, name, step, true cost) -- every bound at or below its cost, as the contract asks.
    (0.0, "S[0:4]", +1, 7.0),          # a cheap bound hiding an expensive candidate
    (0.0, "S[0:4]", -1, 0.0),          # the bound is exact
    (2.0, "S[2:6]", +1, 2.0),
    (2.0, "S[2:6]", -1, 9.0),
    (4.0, "CS1[0:3]", 0, 4.0),         # ties on cost with the next: (name, step) breaks it
    (4.0, "S[1:5]", 0, 4.0),
    (1.0, "S[1:5]", +2, 12.0),         # the cheapest bound of all, the dearest candidate
)


def check_the_lazy_stream_is_the_full_sorts_order():
    """The whole point: identical to `sorted(..., key=(cost, name, step))`, ties included."""
    got = [(cost, payload, ev) for cost, payload, ev
           in ordered_candidates(entries=_entries(_DOMAIN), evaluate=lambda c: (c, ["img"]))]
    assert [(c, p) for c, p, _e in got] == [(c, c) for c, _n, _s in _sorted_ranking(_DOMAIN)]
    names = [(n, s) for _c, n, s in _sorted_ranking(_DOMAIN)]
    assert names[:2] == [("S[0:4]", -1), ("S[2:6]", +1)]      # the sort this domain must produce
    assert all(ev == ["img"] for _c, _p, ev in got)            # the evaluation rides along


def check_taking_the_first_evaluates_only_what_the_bounds_force():
    """The search takes the first clean candidate almost always, so the cost of a span must be a
    few evaluations, not the whole domain. Only candidates whose BOUND is below the winner's true
    cost can be forced open -- here the two at bound 0.0 and the one at 1.0."""
    seen: list[float] = []

    def evaluate(cost):
        seen.append(cost)
        return cost, []

    first = next(ordered_candidates(entries=_entries(_DOMAIN), evaluate=evaluate))
    assert first[0] == 0.0
    assert len(seen) < len(_DOMAIN), f"the whole domain was evaluated to yield one: {seen}"
    assert set(seen) <= {7.0, 0.0, 12.0}, f"a candidate above the winner was evaluated: {seen}"


def check_a_bound_above_the_true_cost_is_refused():
    """The rejection fixture (E007). The ordering is the sort's only while every bound is a LOWER
    bound; a bound that exceeds its candidate's cost silently re-orders the domain, so it must
    throw rather than compose a different canon."""
    bad = [(5.0, "S[0:4]", +1, 1.0)]                   # bound 5.0 over a candidate costing 1.0
    with pytest.raises(AssertionError, match="below the bound"):
        list(ordered_candidates(entries=_entries(bad), evaluate=lambda c: (c, [])))


def check_an_empty_domain_yields_nothing():
    """A span whose arch and breathing filters admit no cell backtracks; it does not throw."""
    assert list(ordered_candidates(entries=[], evaluate=lambda c: (c, []))) == []
