"""`theory.harmony_infer` (spec S3.1): WHICH diatonic triad a set of sounding notes implies, and
the ties it must break the same way twice.

The candidate set is the seven diatonic triads of the key and nothing else -- the restriction that
makes the reading falsifiable, since a chromatic pitch class then belongs to no candidate.
"""

from fractions import Fraction

import pytest

from common.domain import Note
from theory.harmony_infer import implied_root, triad_scores

_Q = Fraction(1, 4)
_WINDOW = (Fraction(0), Fraction(1, 4))


def _note(pitch: int, onset: Fraction = Fraction(0), duration: Fraction = _Q) -> Note:
    return Note(pitch=pitch, onset=onset, duration=duration, voice=0, degree=1, local_key="C")


def _root(notes, *, previous=None, window=_WINDOW, key="C") -> int:
    return implied_root(notes=notes, window=window, key=key, previous_root=previous, beat=_Q)


def _off_beat(pitches: list[int]) -> list[Note]:
    """The same notes attacking OFF the beat, so the bass tie-break cannot fire."""
    return [_note(p, onset=Fraction(1, 16), duration=Fraction(3, 16)) for p in pitches]


# ---- the reading -----------------------------------------------------------------------------

def check_a_third_with_a_passing_note_reads_the_tonic() -> None:
    """C and E held against a G passing sixteenth: the tonic, because score is sounding DURATION
    and not note count -- a held third states its chord, a passing note does not."""
    notes = [_note(60), _note(64),
             _note(67, onset=Fraction(3, 16), duration=Fraction(1, 16))]
    assert _root(notes) == 1


def check_a_bare_fifth_reads_its_own_degree() -> None:
    assert _root([_note(62), _note(69)]) == 2            # D-A: ii, and nothing else explains both
    assert _root([_note(67), _note(71)]) == 5            # G-B: V and iii tie, the bass G decides


def check_a_chromatic_pitch_class_belongs_to_no_candidate() -> None:
    """An F sharp in C explains nothing: every candidate scores zero on it, so a chromatic rub can
    never be read as a chord of its own (which the twelve-root reader this replaced could do)."""
    assert set(triad_scores(weights={6: Fraction(1)}, key="C").values()) == {Fraction(0)}


def check_an_empty_window_refuses_rather_than_guessing() -> None:
    with pytest.raises(AssertionError, match="implies no chord"):
        _root([])


# ---- the tie-breaks --------------------------------------------------------------------------

def check_a_tie_is_broken_by_the_lowest_note_on_the_beat() -> None:
    """A and C explain vi and IV equally; the A in the bass on the beat decides it -- the way an
    ear decides it."""
    assert _root([_note(57), _note(60)]) == 6


def check_a_tie_with_nothing_on_the_beat_prefers_continuity() -> None:
    """The same two notes attacking off the beat: the previous slot's root carries, because the
    harmony has not been re-stated."""
    assert _root(_off_beat([57, 60]), previous=4) == 4
    assert _root(_off_beat([57, 60]), previous=6) == 6


def check_a_tie_with_no_continuity_is_deterministic() -> None:
    """Nothing on the beat and no previous slot: the lowest tied degree, so two runs agree."""
    assert _root(_off_beat([57, 60])) == 4
    assert _root(_off_beat([57, 60])) == 4


def check_only_the_part_sounding_inside_the_window_is_scored() -> None:
    """A note held across a window boundary states its chord in the next window too -- but only for
    as long as it sounds there, so the D that ATTACKS on that beat carries the reading."""
    long_c = _note(60, onset=Fraction(0), duration=Fraction(1))
    late_d = _note(62, onset=Fraction(1, 4), duration=Fraction(1, 4))
    assert implied_root(notes=[long_c, late_d], window=(Fraction(1, 4), Fraction(1, 2)),
                        key="C", previous_root=None, beat=_Q) == 2
