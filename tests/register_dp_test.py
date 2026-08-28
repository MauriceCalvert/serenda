"""The register DP core (register_authority_specs.md S4.4): the Viterbi must equal brute-force
under the total lexicographic tie-break, the tie-break must be total, and the global solve must
not lock to a greedy prev-domination chain (the seed-23 rosalia class).
"""
import itertools

import pytest

from common.testing.dto_builders import a_scoring
from planner.register_script_costs import DPSpan, voice_candidates
from planner.register_script_solve import (_edge_cost, _seats, _span_value, _states,
                                           solve_placements)


def _span(*, voices, candidates, home_seat, event_target=None) -> DPSpan:
    return DPSpan(bars=(1,), voices=tuple(sorted(voices)), candidates=candidates,
                  home_seat=home_seat, window={v: {s: (s - 5, s + 5) for s in candidates[v]}
                                               for v in voices},
                  event_target=event_target or {})


def _chain_value(spans, states):
    cost = seatsum = idxsum = 0
    prev = None
    for span, state in zip(spans, states):
        seats = _seats(span, state)
        node, ss, isum = _span_value(span, state, seats)
        cost += node + (_edge_cost(prev, seats) if prev is not None else 0)
        seatsum += ss
        idxsum += isum
        prev = seats
    return (cost, seatsum, idxsum)


def _brute(spans):
    best = None
    for states in itertools.product(*[_states(s) for s in spans]):
        key = (_chain_value(spans, states), states)
        if best is None or key < best:
            best = key
    return tuple(_seats(s, st) for s, st in zip(spans, best[1]))


def _instances():
    yield (_span(voices=(0,), candidates={0: (60, 72)}, home_seat={0: 65}),
           _span(voices=(0,), candidates={0: (60, 72)}, home_seat={0: 70}),
           _span(voices=(0,), candidates={0: (60, 72, 84)}, home_seat={0: 71}))
    yield (_span(voices=(0, 1), candidates={0: (60, 72), 1: (48, 60)}, home_seat={0: 68, 1: 52}),
           _span(voices=(0, 1), candidates={0: (60, 72), 1: (48, 60)}, home_seat={0: 71, 1: 50}))
    yield (_span(voices=(0,), candidates={0: (55, 67, 79)}, home_seat={0: 66}),
           _span(voices=(1,), candidates={1: (43, 55)}, home_seat={1: 50}),      # tacet gap on 0
           _span(voices=(0, 1), candidates={0: (55, 67), 1: (43, 55)}, home_seat={0: 60, 1: 48}))


def check_dp_matches_bruteforce() -> None:
    for spans in _instances():
        assert solve_placements(spans) == _brute(spans), spans


def check_event_target_pulls_the_seat_and_matches_bruteforce() -> None:
    """The event-target cost term (S4.4: an event span pulls a voice toward a target seat) sits in
    the node cost but no `_instances` span exercises it -- the brute-force contract was narrower
    than the full cost function. Pin it DIRECTLY (not only via `_brute`, which reuses the same cost
    helpers and so cannot independently catch a bug in this term): with home 62 the voice seats the
    nearest candidate 60; the event_target 72 outweighs the home and moves it to 72; and the DP
    still equals brute-force with the term live."""
    home = _span(voices=(0,), candidates={0: (60, 72)}, home_seat={0: 62})
    pulled = _span(voices=(0,), candidates={0: (60, 72)}, home_seat={0: 62}, event_target={0: 72})
    assert solve_placements((home,))[0][0] == 60            # home alone -> nearest candidate
    assert solve_placements((pulled,))[0][0] == 72          # the event target overrides the home
    assert solve_placements((pulled,)) == _brute((pulled,))


def check_tie_break_is_total() -> None:
    # both candidates equal |seat-home|; the total tie-break takes the LOWER seat.
    span = _span(voices=(0,), candidates={0: (60, 70)}, home_seat={0: 65})
    assert solve_placements((span,))[0][0] == 60


def check_voice_candidates_throws_when_no_root_octave_seats() -> None:
    """Must-reject (E007, finding #0336): a (root, window) whose octave_seats is empty THROWS
    naming the field -- it is never papered over with a fabricated clamped-home candidate that is
    not a chord root. A reach far wider than any octave forces the empty seat set."""
    with pytest.raises(AssertionError, match="root-1 octave"):
        voice_candidates(voice=0, home_centre=70.0, reach=(50, 2), frame_key="C",
                         scoring=a_scoring(), root_degree=1)


def check_rosalia_does_not_lock_to_prev() -> None:
    # a greedy nearest-prev walk would sit span 2 at 72 (nearest span-1's 72); the global optimum
    # seats it at 60 because span 3's home pulls the chain down -- the DP is not prev-dominated.
    spans = (_span(voices=(0,), candidates={0: (60, 72)}, home_seat={0: 72}),
             _span(voices=(0,), candidates={0: (60, 72)}, home_seat={0: 66}),
             _span(voices=(0,), candidates={0: (60, 72)}, home_seat={0: 60}))
    assert solve_placements(spans) == _brute(spans)
    assert solve_placements(spans)[2][0] == 60
