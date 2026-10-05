"""weave.weave_presence: the weave leaves a planned rest's window silent (T1d.2e).

MUST REJECT: a note starting in the window kept; a note sounding into the window left uncut; a full subject note
touched; an episode's subject cell spared; another part's note touched; a block with no note in any window returned as
a different object.
"""
from fractions import Fraction

from common.domain_presence import PresenceRest
from weave.weave_note import Placed
from weave.weave_presence import silenced

_Q = Fraction(1, 4)
_REST = (PresenceRest(part=1, start=Fraction(3, 4), end=Fraction(1), cause="entry"),)


def _n(voice: int, onset: Fraction, duration: Fraction, role: str = "CS1") -> Placed:
    return Placed(pitch=72, onset=onset, duration=duration, voice=voice, degree=1, role=role, prov="t")


def check_the_window_is_silent_in_its_part_only() -> None:
    block = [_n(1, Fraction(0), _Q), _n(1, Fraction(1, 2), Fraction(3, 8)), _n(1, Fraction(7, 8), Fraction(1, 8)),
             _n(0, Fraction(3, 4), _Q)]
    out = silenced(block=block, rests=_REST)
    assert [(n.voice, n.onset, n.duration) for n in out] == [
        (1, Fraction(0), _Q), (1, Fraction(1, 2), _Q), (0, Fraction(3, 4), _Q)]


def check_a_full_subject_note_is_never_touched_and_a_clear_block_is_returned_as_is() -> None:
    subject = [_n(1, Fraction(3, 4), _Q, role="S")]
    assert silenced(block=subject, rests=_REST) == subject
    inversion = [_n(1, Fraction(3, 4), _Q, role="Sinv4")]
    assert silenced(block=inversion, rests=_REST) == inversion, "the inversion device's statement is a full subject"
    cell = [_n(1, Fraction(1, 2), Fraction(3, 8), role="S[2:5]")]
    assert [n.duration for n in silenced(block=cell, rests=_REST)] == [_Q], "a subject CELL is episode material"
    clear = [_n(1, Fraction(0), _Q), _n(2, Fraction(3, 4), _Q)]
    assert silenced(block=clear, rests=_REST) is clear
