"""The seam carry is a companion semantic, not runner elaboration (prelude_voices.md S10 S1.1b).

`next_spun_carry` hands the next span every spun span's closing notes, `elaborate` or not -- the flag is the
relief bars, the snap and the weave only. Must-reject (E007): a span with no spun cell (the head intro, a pedal
block) still carries nothing, and a non-elaborate spun span's carry is never the empty one.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import GestureCell
from common.testing.dto_builders import a_figuration_spec, a_note
from realizer.spun_carry import EMPTY_SPUN_CARRY, next_spun_carry

_CELL = GestureCell(intervals=(2, 2), durations=(Fraction(1, 16),) * 3)
_NOTES = [a_note(pitch=p, onset=Fraction(i, 16), voice=v)
          for i, (p, v) in enumerate(((72, 0), (48, 1), (74, 0), (50, 1)))]


@pytest.mark.parametrize("elaborate", [True, False], ids=["elaborate", "not elaborate"])
def check_every_spun_span_carries_its_close(elaborate: bool) -> None:
    spec = replace(a_figuration_spec(), spun_cell=_CELL, elaborate=elaborate)
    carry = next_spun_carry(notes=_NOTES, spec=spec)
    assert carry != EMPTY_SPUN_CARRY
    assert [n.pitch for n in carry.tail(voice=0)] == [72, 74]
    assert [n.pitch for n in carry.tail(voice=1)] == [48, 50]


def check_a_span_with_no_spun_cell_carries_nothing() -> None:
    assert next_spun_carry(notes=_NOTES, spec=a_figuration_spec()) == EMPTY_SPUN_CARRY
