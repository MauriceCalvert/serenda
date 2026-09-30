"""The shared suspension tie: what it merges, what it keeps (#0361), and what it must not touch.

`theory.harmony.tie_suspensions` is the single source of truth for merging a re-struck
equal-pitch pair into the one held note the solver meant. It reconstructs an intent the solver
does not carry -- the attack pattern is drawn and pinned before pitch is solved, so the solve
cannot remove an attack -- and it reconstructs it by testing what a suspension IS: a DISSONANCE
where the note is held, RESOLVING DOWN BY STEP.

It used to test the silhouette instead (equal pitch, contiguous, second on a strong beat), which
is the silhouette of any repeated note. That rewrote the SUBJECT of 455 of the committed
library's 2662 rows at render, and 157 countersubjects -- a certified line sounding as something
else, with its note count changed and no warning -- so every must-reject below is a measured
regression, not a hypothetical.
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
_BEAT_2: Fraction = Fraction(1, 4)
_BEAT_3: Fraction = Fraction(1, 2)
_BEAT_4: Fraction = Fraction(3, 4)
_C5: int = 72
_B4: int = 71          # the step below C5: where a suspension on C5 resolves
_G5: int = 79          # a leap away from C5: not a resolution
_E3: int = 52          # a 6th under C5 -- consonant, the preparation
_D3: int = 50          # a 7th under C5 -- dissonant, what makes it a suspension
_C3: int = 48          # an octave under C5 -- consonant, an ordinary repeat


def _upper(onset: Fraction, duration: Fraction, pitch: int = _C5, degree: int = 1,
           **fields: object) -> Note:
    return Note(pitch=pitch, onset=onset, duration=duration, voice=0, degree=degree, **fields)


def _lower(onset: Fraction, duration: Fraction, pitch: int, degree: int) -> Note:
    return Note(pitch=pitch, onset=onset, duration=duration, voice=1, degree=degree)


def _texture(prep: Note, restruck: Note, resolution: Note) -> list[Note]:
    """The upper line over a bass that is consonant at the prep and dissonant under the hold."""
    return [prep, restruck, resolution,
            _lower(_BEAT_2, _QUARTER, _E3, 3), _lower(_BEAT_3, _HALF, _D3, 2)]


def _suspension(**restruck_fields: object) -> tuple[Note, list[Note]]:
    """C5 prepared on beat 2 over a consonant E, re-struck on beat 3 where the bass has moved to
    D (a dissonant 7th), resolving down by step to B4 on beat 4 -- a textbook 7-6 suspension.
    Returns (the prep, the whole two-voice texture)."""
    prep: Note = _upper(_BEAT_2, _QUARTER)
    return prep, _texture(prep, _upper(_BEAT_3, _QUARTER, **restruck_fields),
                          _upper(_BEAT_4, _QUARTER, pitch=_B4, degree=7))


def check_a_real_suspension_is_tied() -> None:
    """The one thing the function exists for: the re-articulation becomes one held note."""
    _prep, texture = _suspension()
    upper = [n for n in tie_suspensions(notes=texture, metre=_METRE) if n.voice == 0]
    assert len(upper) == 2, upper
    assert upper[0].onset == _BEAT_2 and upper[0].duration == _HALF, upper[0]


def check_the_held_note_keeps_its_fields() -> None:
    """The held note keeps its local key and its trill sign, and only lengthens (#0361)."""
    prep, texture = _suspension()
    signed: Note = replace(prep, local_key="C", ornament=ORNAMENT_TRILL)
    texture = [signed if n is prep else n for n in texture]
    tied = [n for n in tie_suspensions(notes=texture, metre=_METRE) if n.voice == 0]
    assert tied[0] == replace(signed, duration=_HALF), tied[0]


def check_a_signed_restrike_is_refused() -> None:
    """Must-reject: the re-struck note carries the sign, so merging it would drop the ornament."""
    _prep, texture = _suspension(ornament=ORNAMENT_TRILL)
    with pytest.raises(AssertionError, match="ornament"):
        tie_suspensions(notes=texture, metre=_METRE)


def check_a_weak_beat_restrike_stays_struck() -> None:
    """Must-reject for the metre gate: a repeat into beat 2 of 4/4 is not a suspension."""
    first: Note = _upper(Fraction(0), _QUARTER)
    weak: Note = _upper(_QUARTER, _QUARTER)
    assert tie_suspensions(notes=[first, weak], metre=_METRE) == [first, weak]


def check_a_consonant_repeat_on_a_strong_beat_stays_struck() -> None:
    """Must-reject, and THE regression: same shape, same strong beat, but consonant underneath.
    An ordinary repeated note is melodic material, not a suspension, and must survive intact."""
    texture: list[Note] = [
        _upper(_BEAT_2, _QUARTER), _upper(_BEAT_3, _QUARTER),
        _upper(_BEAT_4, _QUARTER, pitch=_B4, degree=7),
        _lower(_BEAT_2, Fraction(3, 4), _C3, 1)]
    upper = [n for n in tie_suspensions(notes=texture, metre=_METRE) if n.voice == 0]
    assert len(upper) == 3, f"a consonant repeat was tied away: {upper}"


def check_a_dissonant_repeat_that_does_not_resolve_stays_struck() -> None:
    """Must-reject: dissonant where held, but it LEAPS away. A suspension resolves down by step;
    without the resolution it is an unprepared dissonance and the checker should say so."""
    prep: Note = _upper(_BEAT_2, _QUARTER)
    texture: list[Note] = _texture(prep, _upper(_BEAT_3, _QUARTER),
                                   _upper(_BEAT_4, _QUARTER, pitch=_G5, degree=5))
    upper = [n for n in tie_suspensions(notes=texture, metre=_METRE) if n.voice == 0]
    assert len(upper) == 3, f"a non-resolving dissonance was tied away: {upper}"


def check_a_suspension_struck_on_a_span_boundary_stays_struck() -> None:
    """Must-reject (R016): the textbook suspension again, but its re-strike OPENS a span. Tying it
    would carry the prep across the boundary, out of the span that owns it -- duetto Am/1013, whose
    subject ends on the A5 the countersubject opens on, was held over the answer's barline."""
    _prep, texture = _suspension()
    tied = tie_suspensions(notes=texture, metre=_METRE, boundaries=frozenset({_BEAT_3}))
    upper = [n for n in tied if n.voice == 0]
    assert len(upper) == 3, f"a suspension was tied across a span boundary: {upper}"
    assert upper[0].onset + upper[0].duration == _BEAT_3, upper[0]


def check_a_boundary_off_the_restrike_leaves_the_tie() -> None:
    """Must-accept: boundaries at the prep's own onset and past the resolution bound the span that
    holds the whole suspension, so it is tied exactly as with none."""
    _prep, texture = _suspension()
    tied = tie_suspensions(notes=texture, metre=_METRE,
                           boundaries=frozenset({_BEAT_2, Fraction(1)}))
    assert tied == tie_suspensions(notes=texture, metre=_METRE)
    assert len([n for n in tied if n.voice == 0]) == 2


def check_an_unaccompanied_line_is_never_tied() -> None:
    """Must-reject: a solo statement has nothing sounding under it, so no note of it can be a
    suspension. This is the exposition's opening subject -- the case that exposed the defect."""
    solo: list[Note] = [_upper(Fraction(0), _HALF), _upper(_HALF, _QUARTER),
                        _upper(_BEAT_4, _QUARTER, pitch=_B4, degree=7)]
    assert tie_suspensions(notes=solo, metre=_METRE) == solo
