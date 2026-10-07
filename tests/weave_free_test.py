# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Guards for the FREE part of a four-part weave (genre fugue4, `weave.weave_free`).

A three-line complex over four parts leaves one part of each statement without a line (`weave_complex.FREE`); the
orbit never frees the foundation; the home order frees the part above it; the free part holds the dwell law's tone
each half bar -- consonant with everything sounding (a fourth lawful against an upper part, never over the bass: the
four-part rule), never the lowest note's pitch class -- tied when it holds, and
RESTS where its lane offers nothing. A three-part complex is unchanged: its orders and home order are the identity.

REJECT halves (E007): a lane wholly above the band gives the free part no tone, so it rests (an empty support),
never a note outside its lane; a three-line complex over SIX parts is refused at construction.
"""
from dataclasses import replace
from fractions import Fraction
from itertools import islice
from itertools import permutations

import pytest

from weave.weave_complex import FREE, WeaveComplex, example_a, home_order
from weave.weave_entry import entry_notes
from weave.weave_free import collision_cost, fewest_collisions_first, free_support, struck_seconds, struck_unisons
from weave.weaver_episode import _RANK_WINDOW, march_candidates
from weave.weave_gate import gate_faults
from weave.weave_line import WeaveLine
from weave.weave_note import Placed, surface_sorted, to_notes
from weave.weave_parts import WeaveParts
from weave.weaver_tables import _orders

_CONSONANT: frozenset[int] = frozenset({0, 3, 4, 7, 8, 9})
_FOUR: WeaveParts = WeaveParts(order=(0, 1, 2, 3), first=0, foundation=3)


def _four_part() -> WeaveComplex:
    """Example A's three lines over four parts, the soprano/alto/tenor/bass plan of Bach's four-voice fugues."""
    cx = example_a()
    return replace(cx, parts=_FOUR, compass={0: (57, 84), 1: (52, 81), 2: (45, 74), 3: (33, 67)},
                   bands={0: (60, 84), 1: (55, 79), 2: (48, 72), 3: (36, 64)},
                   centres={0: 72, 1: 65, 2: 58, 3: 50})


def check_three_parts_keep_the_identity_orders() -> None:
    cx = example_a()
    assert home_order(cx) == (0, 1, 2)
    assert _orders(cx) == list(permutations(range(3)))


def check_four_parts_free_the_part_above_the_foundation() -> None:
    assert home_order(_four_part()) == (0, 1, FREE, 2)


def check_the_orbit_never_frees_the_foundation() -> None:
    orders = _orders(_four_part())
    assert len(orders) == 18 and len(set(orders)) == 18
    assert all(o[3] != FREE and sorted(o) == [FREE, 0, 1, 2] for o in orders)


def check_free_support_completes_the_harmony() -> None:
    cx = _four_part()
    order = (0, 1, FREE, 2)
    block = entry_notes(cx=cx, order=order, level=0, onset=Fraction(0), prov="t")
    free = free_support(cx=cx, block=block, voice=2, onset=Fraction(0), span=cx.lines[0].total, prev=None, prov="t")
    assert free, "the free part must sound where the lines leave it a lawful tone"
    for note in free:
        sounding = [p.pitch for p in block if p.onset <= note.onset < p.off]
        bass = min(sounding)
        assert note.pitch > bass and (note.pitch - bass) % 12 in _CONSONANT, "never a fourth over the bass"
        assert all(abs(note.pitch - h) % 12 in _CONSONANT | {5} for h in sounding), "a fourth only to an upper part"
        assert note.pitch % 12 != bass % 12, "the free part never doubles the bass"
    assert not gate_faults(notes=to_notes(surface_sorted(block + free), cx.key), metre=cx.metre,
                           compass=dict.fromkeys(range(4), (0, 127)))


def check_a_held_tone_is_tied_not_restruck() -> None:
    cx = _four_part()
    whole = Fraction(1)
    block = [Placed(pitch=69, onset=Fraction(0), duration=whole, voice=0, degree=1, role="S", prov="t", local_key="Am"),
             Placed(pitch=57, onset=Fraction(0), duration=whole, voice=1, degree=1, role="CS1", prov="t", local_key="Am"),
             Placed(pitch=45, onset=Fraction(0), duration=whole, voice=3, degree=1, role="CS2", prov="t", local_key="Am")]
    free = free_support(cx=cx, block=block, voice=2, onset=Fraction(0), span=whole, prev=None, prov="t")
    assert len(free) == 1 and free[0].duration == whole and free[0].pitch % 12 in (0, 4)  # C or E over the A


def check_no_lawful_tone_rests_never_strays() -> None:
    """REJECT: a band wholly above the texture leaves the lane empty -- the free part rests."""
    cx = replace(_four_part(), bands={**_four_part().bands, 2: (100, 110)})
    block = entry_notes(cx=cx, order=(0, 1, FREE, 2), level=0, onset=Fraction(0), prov="t")
    assert free_support(cx=cx, block=block, voice=2, onset=Fraction(0), span=cx.lines[0].total,
                        prev=None, prov="t") == []


def check_a_complex_over_too_many_parts_is_refused() -> None:
    """REJECT: three lines over six parts leave more than one part free."""
    six = WeaveParts(order=(0, 1, 2, 3, 4, 5), first=0, foundation=5)
    wide = dict.fromkeys(range(6), (36, 84))
    line: WeaveLine = example_a().lines[0]
    with pytest.raises(AssertionError):
        WeaveComplex(lines=(line, line, line), key="Am", metre=(4, 4), compass=wide, bands=wide,
                     centres=dict.fromkeys(range(6), 60), parts=six)


def check_a_held_tone_keeps_clear_of_the_moving_lines() -> None:
    """W-4: no unison with any note sounding during the hold, no second against one longer than a semiquaver."""
    cx = _four_part()
    block = entry_notes(cx=cx, order=(0, 1, FREE, 2), level=0, onset=Fraction(0), prov="t")
    for note in free_support(cx=cx, block=block, voice=2, onset=Fraction(0), span=cx.lines[0].total,
                             prev=None, prov="t"):
        moving = [p for p in block if p.onset < note.off and p.off > note.onset]
        assert all(p.pitch != note.pitch for p in moving)
        assert all(abs(p.pitch - note.pitch) > 2 or p.duration <= Fraction(1, 16) for p in moving)


def check_a_tone_the_lines_run_into_rests() -> None:
    """REJECT: over a held A2/E3 dyad an upper line walks C4-D4-C4-D4 in quavers, so every lawful tone the narrow lane
    offers (C4 alone) is met in unison or a second -- the free part rests rather than grind."""
    cx = replace(_four_part(), bands={**_four_part().bands, 2: (59, 61)})
    whole = Fraction(1)
    eighth = Fraction(1, 8)
    line = [Placed(pitch=60 + 2 * (i % 2), onset=i * eighth, duration=eighth, voice=1, degree=1, role="CS1",
                   prov="t", local_key="Am") for i in range(8)]
    block = line + [
        Placed(pitch=69, onset=Fraction(0), duration=whole, voice=0, degree=1, role="S", prov="t", local_key="Am"),
        Placed(pitch=45, onset=Fraction(0), duration=whole, voice=3, degree=1, role="CS2", prov="t", local_key="Am")]
    assert free_support(cx=cx, block=block, voice=2, onset=Fraction(0), span=whole, prev=None, prov="t") == []


def _note(pitch: int, voice: int, onset: Fraction = Fraction(0)) -> Placed:
    return Placed(pitch=pitch, onset=onset, duration=Fraction(1, 4), voice=voice, degree=1, role="S", prov="t",
                  local_key="Am")


def check_struck_unisons_counts_an_attack_on_a_sounding_pitch() -> None:
    assert struck_unisons([_note(60, 0), _note(60, 1)]) == 2
    assert struck_unisons([_note(60, 0), _note(72, 1)]) == 0


def check_fewest_unisons_first_on_a_four_part_weave() -> None:
    """W-9: among equally lawful candidates the fewest-unison one first, ties in their given order."""
    cx = replace(_four_part(), home_apex={0: 80})
    clash, clean = ("a", [_note(60, 0), _note(60, 1)]), ("b", [_note(60, 0), _note(64, 1)])
    assert fewest_collisions_first(cx, [clash, clean]) == [clean, clash]


def check_a_three_part_weave_ranks_too_and_keeps_ties_in_order() -> None:
    """Every weave ranks since S37 (plan_fidelity_spec.md: our three-part weaves struck unisons at 2-3x Bach's rate).
    REJECT a reorder of equals: candidates with as many struck unisons keep their given order."""
    cx = example_a()
    clash, clean = ("a", [_note(60, 0), _note(60, 1)]), ("b", [_note(60, 0), _note(64, 1)])
    assert fewest_collisions_first(cx, [clash, clean]) == [clean, clash]
    other = ("c", [_note(62, 0), _note(65, 1)])
    assert fewest_collisions_first(cx, [clean, other]) == [clean, other]
    assert fewest_collisions_first(cx, [other, clean]) == [other, clean]


def check_struck_seconds_counts_a_rub_and_not_a_third() -> None:
    assert struck_seconds([_note(60, 0), _note(62, 1)]) == 2
    assert struck_seconds([_note(60, 0), _note(61, 1)]) == 2
    assert struck_seconds([_note(60, 0), _note(63, 1)]) == 0, "a minor third is no rub"
    assert struck_seconds([_note(60, 0), _note(60, 1)]) == 0, "a unison is the unisons' count, not a second"


def check_a_unison_costs_more_than_any_number_of_seconds() -> None:
    """S38's cost is lexicographic: W-9's unisons first, the seconds only break ties."""
    assert collision_cost([_note(60, 0), _note(60, 1)]) > collision_cost(
        [_note(60, 0), _note(62, 1), _note(64, 0, Fraction(1, 4)), _note(65, 1, Fraction(1, 4))])


def check_the_march_stream_is_ranked_within_each_window() -> None:
    """Each window of _RANK_WINDOW march candidates comes cheapest collision cost first (S38)."""
    stream = list(islice(march_candidates(cx=example_a(), onset=Fraction(0), copies=3, direction=-1, seed=0,
                                          used=frozenset(), last={}), 3 * _RANK_WINDOW))
    assert len(stream) > _RANK_WINDOW, "the fixture must fill more than one window"
    for at in range(0, len(stream), _RANK_WINDOW):
        costs = [collision_cost(block) for block, _coord in stream[at:at + _RANK_WINDOW]]
        assert costs == sorted(costs), costs
