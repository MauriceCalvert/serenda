"""An ornamented note never strikes a grip (G3d design S7.5; output.ornament_realise).

`_trill` mints fresh Notes, so a grip tone sounding with a trilled note would lose its line note and its marker.
MUST-REJECT: a trill whose voice strikes a grip tone at its onset. Accepted: the same trill beside an UNMARKED
co-onset member (a legacy chord, no grip) and beside a grip in another voice.
"""
from fractions import Fraction

import pytest

from common.domain import Note
from common.testing.dto_builders import a_grid, a_slot
from output.ornament_realise import realise_ornaments

_f = Fraction
_GRID = a_grid(slots=(a_slot(start=_f(0), end=_f(4)),))


def _trill(voice: int = 0) -> Note:
    return Note(pitch=72, onset=_f(0), duration=_f(1, 4), voice=voice, degree=1, local_key="C", ornament="trill")


def check_a_trill_striking_a_grip_is_refused() -> None:
    grip = Note(pitch=67, onset=_f(0), duration=_f(1, 4), voice=0, degree=5, local_key="C", grip=True)
    with pytest.raises(AssertionError, match="strikes a grip"):
        realise_ornaments(notes=[_trill(), grip], grid=_GRID)


def check_a_trill_beside_an_unmarked_member_realises() -> None:
    member = Note(pitch=67, onset=_f(0), duration=_f(1, 4), voice=0, degree=5, local_key="C")
    out = realise_ornaments(notes=[_trill(), member], grid=_GRID)
    assert member in out and len(out) == 1 + 8


def check_a_grip_in_another_voice_does_not_refuse_the_trill() -> None:
    grip = Note(pitch=55, onset=_f(0), duration=_f(1, 4), voice=1, degree=5, local_key="C", grip=True)
    line = Note(pitch=48, onset=_f(0), duration=_f(1, 4), voice=1, degree=1, local_key="C")
    out = realise_ornaments(notes=[_trill(), line, grip], grid=_GRID)
    assert grip in out and line in out
