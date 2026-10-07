"""The reachable set reads N4 INTO the next seat (`weave_walk_reach._figure_fits`, design_fortspinnung.md S8.13.20 C4):
the dead episode's shape (fugue4 C 1 bar 19, S8.13.20 -- seats whose only figures reach the next seat by an unspelled
leap, admitted by the set and refused by every walk) MUST leave the set; a seat with one spelled transition MUST stay;
a repeat into the next seat stays refused.

The fixture episode (`tests.weave_walk_fixture`): bars 3-4 of A minor 4/4, its first half bar i (A C E), the second VI
(F A C). The figure A2 B2 C3 D3 from the seat A2 (positions 14-17) leads into VI's seat.
"""
from tests.weave_walk_fixture import walk_frame
from weave.weave_walk_reach import _figure_fits, figures_for, reachable

_SEAT: int = 14                 # A2
_OFFS: tuple[int, ...] = (1, 2, 3)      # A2 B2 C3 D3


def check_a_spelled_transition_into_the_next_seat_stays() -> None:
    assert _figure_fits(walk_frame(), 0, _SEAT, _OFFS, 19, False, [])     # D3 -> F3: a third


def check_a_leap_beyond_an_octave_into_the_next_seat_leaves() -> None:
    assert not _figure_fits(walk_frame(), 0, _SEAT, _OFFS, 28, False, [])  # D3 -> A4: a twelfth, unspelled


def check_a_seventh_into_the_next_seat_leaves() -> None:
    assert not _figure_fits(walk_frame(), 0, _SEAT, _OFFS, 23, False, [])  # D3 -> C4: a seventh


def check_a_repeat_into_the_next_seat_stays_refused() -> None:
    assert not _figure_fits(walk_frame(), 0, _SEAT, _OFFS, 17, False, [])   # D3 -> D3


def check_every_kept_seat_has_a_spelled_way_on() -> None:
    """The set's own invariant after C4: each seat kept before the last half bar reaches a kept next seat lawfully."""
    fr = walk_frame()
    reach = reachable(fr, [])
    for k in range(len(fr.halves) - 1):
        for s in reach[k]:
            assert any(_figure_fits(fr, k, s, o, n, False, [])
                       for n in reach[k + 1] for o in figures_for(fr, k, n - s)), (k, s)
