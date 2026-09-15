"""The shared suspension tie keeps what it holds (#0361).

`theory.harmony.tie_suspensions` is the single source of truth for merging a re-struck
equal-pitch strong-beat pair into one held note. The cadence renderer is the first caller whose
notes can carry an ornament sign and a local key at tie time, so the tie's contract is pinned
here, each property with the input it must refuse:
  * the held note keeps its local key and its ornament sign, and only lengthens;
  * a re-struck note that carries a sign is refused (tying it away would drop the sign);
  * a repeat into a WEAK beat is not a suspension and stays struck.
"""

from dataclasses import replace
from fractions import Fraction

import pytest

from common.constants import ORNAMENT_TRILL
from common.domain import Note
from theory.harmony import tie_suspensions

_METRE: tuple[int, int] = (4, 4)
_HALF: Fraction = Fraction(1, 2)
_QUARTER: Fraction = Fraction(1, 4)
_C5: int = 72


def _note(onset: Fraction, duration: Fraction, **fields: object) -> Note:
    return Note(pitch=_C5, onset=onset, duration=duration, voice=0, degree=1, **fields)


def check_the_held_note_keeps_its_fields() -> None:
    """A C5 held from beat 1 absorbs its beat-3 re-strike and keeps its key and trill sign."""
    held: Note = _note(Fraction(0), _HALF, local_key="C", ornament=ORNAMENT_TRILL)
    restruck: Note = _note(_HALF, _QUARTER, local_key="C")
    tied: list[Note] = tie_suspensions(notes=[held, restruck], metre=_METRE)
    assert tied == [replace(held, duration=_HALF + _QUARTER)], tied


def check_a_signed_restrike_is_refused() -> None:
    """Must-reject: the re-struck note carries the sign, so merging it would lose the ornament."""
    held: Note = _note(Fraction(0), _HALF)
    restruck: Note = _note(_HALF, _QUARTER, ornament=ORNAMENT_TRILL)
    with pytest.raises(AssertionError, match="ornament"):
        tie_suspensions(notes=[held, restruck], metre=_METRE)


def check_a_weak_beat_restrike_stays_struck() -> None:
    """Must-reject for the metre gate: a repeat into beat 2 of 4/4 is not tied."""
    first: Note = _note(Fraction(0), _QUARTER)
    weak: Note = _note(_QUARTER, _QUARTER)
    assert tie_suspensions(notes=[first, weak], metre=_METRE) == [first, weak]
