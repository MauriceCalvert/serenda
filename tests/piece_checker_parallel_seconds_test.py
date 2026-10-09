"""checker.piece_checker_parallel_seconds: two voices moving together a second (or seventh) apart into another
(toccata.md S6cc)."""
from fractions import Fraction

from common.constants import PIECE_WARNING_KINDS
from common.domain import Note
from checker import piece_checker_parallel_seconds as par2

E: Fraction = Fraction(1, 8)


def _n(pitch: int, onset: Fraction, voice: int) -> Note:
    return Note(pitch=pitch, onset=onset, duration=E, voice=voice, degree=1)


def _pair(top: tuple[int, int], low: tuple[int, int]) -> list[Note]:
    return [_n(top[0], Fraction(0), 0), _n(top[1], E, 0), _n(low[0], Fraction(0), 1), _n(low[1], E, 1)]


def check_two_voices_falling_together_in_seconds_are_reported() -> None:
    """MUST REJECT: D/1010's fugue b58 -- A4 over G4, then G4 over F#4."""
    found = par2.parallel_seconds(_pair(top=(69, 67), low=(67, 66)))
    assert [(f.kind, f.onset, f.voices) for f in found] == [(par2.KIND, E, (0, 1))]


def check_sevenths_and_compound_seconds_are_the_same_grind() -> None:
    """MUST REJECT: A5 over B4 into G5 over A4 (minor sevenths), and a ninth into a ninth."""
    assert len(par2.parallel_seconds(_pair(top=(81, 79), low=(71, 69)))) == 1
    assert len(par2.parallel_seconds(_pair(top=(74, 72), low=(60, 59)))) == 1


def check_contrary_or_oblique_motion_or_a_consonance_passes() -> None:
    assert par2.parallel_seconds(_pair(top=(69, 71), low=(67, 66))) == [], "contrary"
    assert par2.parallel_seconds(_pair(top=(69, 69), low=(67, 66))) == [], "oblique: one voice holds its pitch"
    assert par2.parallel_seconds(_pair(top=(72, 71), low=(67, 66))) == [], "a fourth into a fifth"


def check_a_retrieved_cadence_span_is_scoped_out_and_the_kind_is_a_warning() -> None:
    notes = _pair(top=(69, 67), low=(67, 66))
    assert par2.parallel_seconds(notes, retrieved_spans=((Fraction(0), Fraction(1)),)) == []
    assert par2.KIND in PIECE_WARNING_KINDS
