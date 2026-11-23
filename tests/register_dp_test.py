"""The register DP core (register_authority_specs.md S4.4): the Viterbi must equal brute-force
under the total lexicographic tie-break, the tie-break must be total, and the global solve must
not lock to a greedy prev-domination chain (the seed-23 rosalia class). The S1.0 hooks
(prelude_voices.md S10 C11: `admissible`, `edge_admissible`, `free_voices`) are honoured and
still optimal against a brute force that applies them itself, and a span they leave empty is an
L030 refusal by name (RQ12). A TACET node (`register_script_costs_spans.tacet_nodes`, prelude_voices.md
S10 S1.4: voiceless, one empty state at cost 0) is held to the same brute force mid-chain and at
the tail, and it UNCOUPLES the walk either side (S1.4 B3): each side seats at its own home, where
the same two spans joined without it are dragged together by the seam edge.
"""
import itertools
from dataclasses import replace

import pytest

from common.testing.dto_builders import a_figuration_spec, a_scoring
from planner.register_script_costs import DPSpan, voice_candidates
from planner.register_script_costs_spans import tacet_nodes
from planner.register_script_solve import (_edge_cost, _seats, _span_value, _states,
                                           solve_placements)


def _span(*, voices, candidates, home_seat, event_target=None) -> DPSpan:
    return DPSpan(bars=(1,), voices=tuple(sorted(voices)), candidates=candidates,
                  home_seat=home_seat, window={v: {s: (s - 5, s + 5) for s in candidates[v]}
                                               for v in voices},
                  event_target=event_target or {})


def _chain_value(spans, states):
    exceptions = cost = seatsum = idxsum = 0
    prev = None
    for span, state in zip(spans, states):
        seats = _seats(span, state)
        penalty, node, ss, isum = _span_value(span, state, seats)
        exceptions += penalty
        cost += node + (_edge_cost(prev, seats) if prev is not None else 0)
        seatsum += ss
        idxsum += isum
        prev = seats
    return (exceptions, cost, seatsum, idxsum)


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
    (tacet,) = tacet_nodes(fg=a_figuration_spec(start_bar=1, bars=1))            # S1.4: a voiceless node
    yield (_span(voices=(1,), candidates={1: (48, 60)}, home_seat={1: 57}), tacet,
           _span(voices=(1,), candidates={1: (48, 60)}, home_seat={1: 50}))
    yield (_span(voices=(0, 1), candidates={0: (60, 72), 1: (43, 55)}, home_seat={0: 70, 1: 52}), tacet,
           _span(voices=(1,), candidates={1: (41, 53, 65)}, home_seat={1: 60}),
           _span(voices=(0,), candidates={0: (62, 74)}, home_seat={0: 71}))
    yield (_span(voices=(1,), candidates={1: (36, 48, 60)}, home_seat={1: 47}), tacet)   # at the tail


def check_dp_matches_bruteforce() -> None:
    for spans in _instances():
        assert solve_placements(spans) == _brute(spans), spans


def check_a_tacet_node_uncouples_the_walk_either_side() -> None:
    """A (home 70) -> tacet -> B (home 61), both over 60/72: across the node each side seats at its own home,
    (72, 60) at cost 3. The GAPLESS chain -- the same two spans joined -- is coupled by the seam edge and seats
    (60, 60) at cost 11 ((72, 72) costs 13, (72, 60) costs 15). Both asserted by equality: a `!= (72, 72)` form
    would pass under coupling too."""
    a = _span(voices=(0,), candidates={0: (60, 72)}, home_seat={0: 70})
    b = replace(_span(voices=(0,), candidates={0: (60, 72)}, home_seat={0: 61}), bars=(3,))
    (tacet,) = tacet_nodes(fg=a_figuration_spec(start_bar=2, bars=1))
    across = solve_placements((a, tacet, b))
    assert across == ({0: 72}, {}, {0: 60}) and _hooked_value((a, tacet, b), list(across))[0] == 3
    gapless = solve_placements((a, b))
    assert gapless == ({0: 60}, {0: 60}) and _hooked_value((a, b), list(gapless))[0] == 11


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


def check_nominal_support_is_preferred_over_a_complete_reachable_chain() -> None:
    before = _span(voices=(1,), candidates={1: (35,)}, home_seat={1: 35})
    after = replace(_span(voices=(1,), candidates={1: (37, 49)}, home_seat={1: 49}),
                    bars=(2,), nominal_seats={1: (49,)})
    assert solve_placements((before, after)) == ({1: 35}, {1: 49})
    bounded = replace(after, edge_admissible=lambda prior, arrival: abs(arrival[1] - prior[1]) <= 13)
    assert solve_placements((before, bounded)) == ({1: 35}, {1: 37})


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


# ---- the S1.0 hooks (C11): inert by default, honoured and optimal when set --------------------------------------

def _hooked_value(spans, chain) -> tuple[int, int, int]:
    """(cost, seat-sum, index-sum) of a seat chain, by THIS file's arithmetic, not the solver's: the node over
    each span's free voices, the seam over the voices a span shares with the one before it. The hook instances
    set no event target or ceiling, which this does not price."""
    assert not any(span.event_target or span.ceiling for span in spans), "price the event and ceiling terms first"
    cost = 0
    for i, (span, seats) in enumerate(zip(spans, chain)):
        free = span.voices if span.free_voices is None else span.free_voices
        cost += sum(abs(seats[v] - span.home_seat[v]) for v in free)
        cost += sum(abs(chain[i - 1][v] - seats[v]) for v in seats if i and v in chain[i - 1])
    return (cost, sum(sum(seats.values()) for seats in chain),
            sum(span.candidates[v].index(seats[v]) for span, seats in zip(spans, chain) for v in seats))


def _admits(spans, chain) -> bool:
    return (all(span.admissible is None or not span.admissible(seats) for span, seats in zip(spans, chain))
            and all(span.edge_admissible is None or span.edge_admissible(prev, seats)
                    for span, prev, seats in zip(spans[1:], chain, chain[1:])))


def _hooked_brute(spans) -> tuple[int, int, int]:
    """The best value over EVERY candidate chain the hooks admit."""
    per_span = [[dict(zip(span.voices, seats)) for seats in itertools.product(*(span.candidates[v] for v in span.voices))]
                for span in spans]
    return min(_hooked_value(spans, list(chain)) for chain in itertools.product(*per_span)
               if _admits(spans, list(chain)))


def _hooked_instances():
    """Four hooks, each chosen to BIND: the unhooked optimum breaks it (checked below)."""
    yield "tacet", (  # voice 0 is tacet in the middle span; the joint span then demands two octaves' clearance
        _span(voices=(0,), candidates={0: (55, 67, 79)}, home_seat={0: 66}),
        _span(voices=(1,), candidates={1: (43, 55)}, home_seat={1: 50}),
        replace(_span(voices=(0, 1), candidates={0: (55, 67), 1: (43, 55)}, home_seat={0: 60, 1: 48}),
                admissible=lambda seats: () if seats[0] - seats[1] >= 24 else ("order_24",)))
    yield "tie", (  # voice 1 holds its seat into the next span (a tie row)
        _span(voices=(0, 1), candidates={0: (60, 72), 1: (48, 60)}, home_seat={0: 70, 1: 50}),
        replace(_span(voices=(0, 1), candidates={0: (60, 72), 1: (43, 55, 60)}, home_seat={0: 70, 1: 54}),
                edge_admissible=lambda prev, cur: cur[1] == prev[1]))
    yield "exchange", (  # the two voices trade seats across the join
        _span(voices=(0, 1), candidates={0: (72,), 1: (48,)}, home_seat={0: 72, 1: 48}),
        replace(_span(voices=(0, 1), candidates={0: (48, 72), 1: (48, 72)}, home_seat={0: 72, 1: 48}),
                edge_admissible=lambda prev, cur: (cur[0], cur[1]) == (prev[1], prev[0])))
    yield "free_voices", (  # voice 1's home no longer prices the middle span: 48 (seams 9) beats 60 (15)
        _span(voices=(0, 1), candidates={0: (72,), 1: (48,)}, home_seat={0: 72, 1: 48}),
        replace(_span(voices=(0, 1), candidates={0: (60, 72), 1: (48, 60)}, home_seat={0: 72, 1: 60}),
                free_voices=(0,)),
        _span(voices=(0, 1), candidates={0: (72,), 1: (57,)}, home_seat={0: 72, 1: 57}))


_HOOKED = list(_hooked_instances())


@pytest.mark.parametrize("name, spans", _HOOKED, ids=[name for name, _spans in _HOOKED])
def check_the_dp_honours_its_hooks_and_is_still_optimal(name, spans) -> None:
    chain = list(solve_placements(spans))
    assert _admits(spans, chain), f"{name}: the DP seated outside its hooks"
    assert _hooked_value(spans, chain) == _hooked_brute(spans), f"{name}: the DP is not optimal under its hooks"
    unhooked = tuple(replace(span, admissible=None, edge_admissible=None, free_voices=None) for span in spans)
    assert solve_placements(unhooked) != tuple(chain), f"{name}: the hook must bind, or this check proves nothing"


def check_the_hooked_brute_agrees_with_the_solver_when_no_hook_is_set() -> None:
    """The hooks are inert at S1.0: with none set, this file's own pricing finds the solver's optimum too."""
    for spans in _instances():
        assert all(s.admissible is None and s.edge_admissible is None and s.free_voices is None for s in spans)
        assert _hooked_value(spans, list(solve_placements(spans))) == _hooked_brute(spans)


def check_the_tie_breaks_read_every_seat_not_only_the_free_ones() -> None:
    """Voice 1 is not free, so both its seats price 0; the seat-sum still reads it and takes 48, where a
    tie-break over the free voices alone would fall to the index-sum and take 60 (listed first)."""
    span = replace(_span(voices=(0, 1), candidates={0: (72,), 1: (60, 48)}, home_seat={0: 72, 1: 60}),
                   free_voices=(0,))
    assert solve_placements((span,)) == ({0: 72, 1: 48},)


# ---- must reject (E007): an empty span is an L030 refusal naming it, never a TypeError (RQ12) -------------------

def check_a_hook_that_empties_a_span_is_refused_by_name() -> None:
    empty = replace(_span(voices=(0,), candidates={0: (60, 72)}, home_seat={0: 65}), bars=(2,),
                    admissible=lambda seats: ("clearance",) if seats[0] < 72 else ("apex",))
    first = _span(voices=(0,), candidates={0: (60, 72)}, home_seat={0: 65})
    for spans in ((empty,), (first, empty), (empty, first)):
        with pytest.raises(AssertionError, match=r"bars \(2,\) have NO admissible seat for voices \(0,\) "
                                                 r".*failing rows \['apex', 'clearance'\]"):
            solve_placements(spans)


def check_a_hook_answering_a_bool_is_refused() -> None:
    """`False` is falsy: read as "no failing rows" it would ADMIT the node the hook meant to refuse."""
    liar = replace(_span(voices=(0,), candidates={0: (60, 72)}, home_seat={0: 65}), admissible=lambda seats: False)
    with pytest.raises(AssertionError, match="must return the tuple"):
        solve_placements((liar,))


def check_a_voice_with_no_candidate_is_refused_by_name() -> None:
    """The unhooked case RQ12 names: it raised a TypeError at the next span and a ValueError at the last."""
    first = _span(voices=(0,), candidates={0: (60, 72)}, home_seat={0: 65})
    bare = _span(voices=(0,), candidates={0: ()}, home_seat={0: 65})
    for spans in ((first, bare), (bare, first)):
        with pytest.raises(AssertionError, match="NO admissible seat"):
            solve_placements(spans)


def check_an_edge_hook_that_joins_nothing_is_refused_by_name() -> None:
    first = _span(voices=(0,), candidates={0: (60, 72)}, home_seat={0: 65})
    cut = replace(_span(voices=(0,), candidates={0: (60, 72)}, home_seat={0: 65}), bars=(2,),
                  edge_admissible=lambda prev, cur: False)
    with pytest.raises(AssertionError, match=r"no admissible transition from bars \(1,\) into bars \(2,\)"):
        solve_placements((first, cut))


def check_free_voices_outside_the_span_are_refused() -> None:
    for bad in ((1,), (0, 0)):
        with pytest.raises(AssertionError, match="must name distinct voices the span seats"):
            replace(_span(voices=(0,), candidates={0: (60, 72)}, home_seat={0: 65}), free_voices=bad)
