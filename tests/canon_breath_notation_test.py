"""A composed breath ENGRAVES as a rest (spec S2.2, last fixture) -- with no writer change.

The rest is composed in the material (`WeaveLine.sounding`), so by the time the notation path sees
it the voice simply has a gap, which `output.rest_fill` already turns into a rest and
`output.staff_layout.hidden_rest_indices` already declines to hide (it hides only a voice TACET
across a whole cell). This fixture pins that: no post-render pass shortens, rests or moves a note
(D008), and none is added here.
"""

from fractions import Fraction

from output.bar_geometry import BarGeometry
from output.rest_fill import fill_rests
from output.score_types import NotatedNote
from output.staff_layout import hidden_rest_indices

_Q = Fraction(1, 4)
_E = Fraction(1, 8)


def _note(onset: Fraction, duration: Fraction, midi: int = 60, voice: int = 0) -> NotatedNote:
    return NotatedNote(onset=onset, duration=duration, bar=1, voice=voice, is_rest=False,
                       midi=midi, letter="C", alter=0, octave=4, tie_start=False, tie_stop=False,
                       degree=1)


def _geometry() -> BarGeometry:
    return BarGeometry(metre=(4, 4), total_bars=1, anacrusis=Fraction(0))


def check_a_breath_inside_an_active_voice_becomes_a_rest() -> None:
    """The seam breath sounds an eighth of its crotchet interval; the eighth of silence after it is
    a rest in the engraved part, not a lengthened note."""
    notes = (_note(Fraction(0), _Q), _note(_Q, _E), _note(Fraction(1, 2), _Q),
             _note(Fraction(3, 4), _Q))
    rests = fill_rests(notes=notes, voices=(0,), geometry=_geometry())
    assert [(r.onset, r.duration) for r in rests] == [(Fraction(3, 8), _E)]


def check_that_rest_is_not_hidden_because_the_voice_is_active() -> None:
    """`hidden_rest_indices` hides a companion voice's filler silence -- a voice TACET across the
    whole cell. A voice that sounds elsewhere in the bar keeps its rest visible."""
    notes = (_note(Fraction(0), _Q), _note(_Q, _E), _note(Fraction(1, 2), _Q),
             _note(Fraction(3, 4), _Q))
    rests = fill_rests(notes=notes, voices=(0,), geometry=_geometry())
    stream = notes + rests
    assert hidden_rest_indices(stream, [0] * len(stream)) == frozenset()


def check_a_wholly_legato_voice_engraves_no_rest() -> None:
    """The shape our canons had: no gap, so nothing to engrave -- and nothing changes for them."""
    notes = tuple(_note(i * _Q, _Q) for i in range(4))
    assert fill_rests(notes=notes, voices=(0,), geometry=_geometry()) == ()
