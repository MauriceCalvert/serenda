# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Guards for the TRANSPOSITION / TONAL-ANSWER tables' certification seat (finding #0379).

Every certified table answers COUNTERPOINT under unbounded ranges, on the band-cleared, apex-cleared
copy of the complex (`weave_complex.certify_complex`, weaver_algorithm.md sec 4). The orbit and
displacement tables always did; the level tables did not -- `weave_entry._stmt_clean` realised the
home-order statement on the complex it was HANDED, which at a development station is the deployment
complex carrying the consort compass and the plan's apex.

REJECT halves (E007), each a difference the old seat produces and the cleared one cannot:

- a register plan whose arch sits below the tessitura seats the bass an octave off its certification
  seat, and the level the counterpoint admits is then refused -- the table must still admit it;
- a compass no octave of a line fits crashes the DEPLOYMENT seat (`no compass seat for CS1@-1 in
  (63, 65)`, the very shape #0379 reported), where the table must simply answer;
- the memo's key must carry the seating CENTRES, which survive the band-clear and decide the answer:
  two complexes alike but for a centre get different repairs, and one may not be served the other's.
"""
from dataclasses import replace

import pytest

from weave.weave_complex import certify_complex, example_a
from weave.weave_entry import level_feasible, tonal_answer_ficta, transposition_levels
from weave.weave_place import seat, seat_to_apex

_CX = example_a()


def check_the_level_table_answers_the_counterpoint_not_the_deployment_seat() -> None:
    # This arch sits below the trio's tessitura, so the apex seat puts the bass register position a
    # whole octave from its certification seat, and the statement at +3 faults THERE while the
    # counterpoint at +3 is clean. The table owes the counterpoint's answer.
    planned = replace(_CX, apex={0: 60, 1: 52, 2: 66})
    assert seat(cx=planned, line=_CX.lines[2], voice=2, level=3) != seat(
        cx=certify_complex(planned), line=_CX.lines[2], voice=2, level=3)   # the fixture is live
    assert 3 in transposition_levels(planned), transposition_levels(planned)
    assert transposition_levels(planned) == transposition_levels(_CX)


def check_the_level_table_answers_where_the_deployment_seat_cannot_seat_at_all() -> None:
    narrow = replace(_CX, apex={0: 71, 1: 64, 2: 52},
                     compass={0: (57, 84), 1: (63, 65), 2: (36, 67)},
                     centres={0: 71, 1: 63, 2: 52})   # own centres: the memo may not answer for it
    with pytest.raises(AssertionError):               # the fixture is live: the deployment seat crashes
        seat_to_apex(line=narrow.lines[1], key=narrow.key, level=-1,
                     compass=narrow.compass[1], apex=narrow.apex[1])
    assert transposition_levels(narrow), transposition_levels(narrow)
    assert level_feasible(narrow, -1) in (True, False)


def check_the_repair_memo_is_keyed_by_the_seating_centres() -> None:
    # The centres survive the band-clear and decide the answer: at centre 76 the inner line seats an
    # octave above its tessitura and every level needs a one-note repair, at 64 none does. Two
    # complexes alike but for that centre must not share a memo entry.
    high = replace(_CX, centres={**_CX.centres, 1: 76})
    assert tonal_answer_ficta(_CX, 0) == {}
    assert tonal_answer_ficta(high, 0) == {1: {3: -1}}, tonal_answer_ficta(high, 0)
    assert transposition_levels(high) != transposition_levels(_CX)
