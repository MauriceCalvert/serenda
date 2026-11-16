"""checker.piece_checker_struck_second: a 2nd struck in two voices at once that neither resolves by step."""
from fractions import Fraction

from common.domain import Note
from checker.piece_checker_struck_second import KIND, unresolved_struck_second

Q: Fraction = Fraction(1, 4)


def _n(pitch: int, onset: Fraction, dur: Fraction, voice: int) -> Note:
    return Note(pitch=pitch, onset=onset, duration=dur, voice=voice, degree=1)


def _clash(next_top: int, next_low: int) -> list[Note]:
    """B4 over A4 struck together on beat 1 (organ trio F/6 bar 32's shape), each followed by the given note."""
    return [_n(71, Fraction(0), Q, 0), _n(next_top, Q, Q, 0), _n(69, Fraction(0), Q, 1), _n(next_low, Q, Q, 1)]


def check_a_struck_second_both_voices_leave_by_leap_is_reported() -> None:
    """MUST REJECT: both leap away (B4 -> E5, A4 -> F4)."""
    found = unresolved_struck_second(_clash(next_top=76, next_low=65))
    assert [(f.kind, f.onset, f.voices) for f in found] == [(KIND, Fraction(0), (0, 1))]


def check_a_rest_after_the_second_is_unresolved() -> None:
    """MUST REJECT: the top rests, the lower leaps -- neither steps on."""
    notes = [_n(71, Fraction(0), Q, 0), _n(76, Fraction(1, 2), Q, 0), _n(69, Fraction(0), Q, 1), _n(64, Q, Q, 1)]
    assert len(unresolved_struck_second(notes)) == 1


def check_one_voice_stepping_on_treats_the_second() -> None:
    """A voice continuing within a step (A4 -> G4) treats the clash: no fault."""
    assert unresolved_struck_second(_clash(next_top=76, next_low=67)) == []


def check_a_repeated_note_does_not_resolve_the_second() -> None:
    """MUST REJECT (toccata.md S6s.9, capriccio Gm/1005 b16): the lower voice RE-STRIKES its note (A4 -> A4) while the
    upper leaps away (B4 -> E5): a repetition is no step, so neither treats the clash."""
    assert [f.kind for f in unresolved_struck_second(_clash(next_top=76, next_low=69))] == [KIND]


def check_a_search_reads_only_the_clashes_its_notes_decide() -> None:
    """With `decided_from` (a search over lines still being written), a clash whose voices lack their next note is
    undecided; once both next notes are there it is judged at the onset that decides it, and not before."""
    open_end = [_n(71, Fraction(0), Q, 0), _n(69, Fraction(0), Q, 1)]
    assert unresolved_struck_second(open_end, decided_from=Fraction(0)) == []
    assert len(unresolved_struck_second(open_end)) == 1                      # the whole piece: an end is unresolved
    whole = _clash(next_top=76, next_low=65)
    assert len(unresolved_struck_second(whole, decided_from=Q)) == 1
    assert unresolved_struck_second(whole, decided_from=Q * 2) == []         # decided by an earlier strike's notes


def check_a_second_against_a_held_note_is_not_this_kind() -> None:
    """Only a second struck by BOTH at once: one held into the onset is exposed_second_over_sustain's."""
    notes = [_n(69, Fraction(0), Q * 2, 1), _n(71, Q, Q, 0), _n(76, Q * 2, Q, 0)]
    assert unresolved_struck_second(notes) == []


def check_a_third_is_not_a_second() -> None:
    notes = [_n(72, Fraction(0), Q, 0), _n(77, Q, Q, 0), _n(69, Fraction(0), Q, 1), _n(64, Q, Q, 1)]
    assert unresolved_struck_second(notes) == []


def check_inside_a_retrieved_cadence_it_is_bach_s_own() -> None:
    assert unresolved_struck_second(_clash(next_top=76, next_low=65), retrieved_spans=((Fraction(0), Q),)) == []


def check_a_clash_held_up_to_unwritten_material_is_open() -> None:
    """`open_at` (plan_execute.md S7.4.1 (A), duetto A/12241 bar 24): the lower voice HOLDS its A to the frontier
    where an unwritten episode begins, so the episode's first attack may still step on -- open, not reported."""
    notes = [_n(71, Fraction(0), Q, 0), _n(69, Fraction(0), Q * 2, 1)]       # B over A; the top rests after a crotchet
    assert unresolved_struck_second(notes, open_at=(Q * 2,)) == []
    assert len(unresolved_struck_second(notes)) == 1                         # the whole piece: an end is unresolved


def check_a_clash_only_a_resting_voice_could_treat_is_decided() -> None:
    """MUST REJECT: both voices stop BEFORE the frontier -- neither can be contiguous with what follows, so no later
    span can treat the clash, and `open_at` reports it."""
    notes = [_n(71, Fraction(0), Q, 0), _n(69, Fraction(0), Q, 1)]
    assert [f.kind for f in unresolved_struck_second(notes, open_at=(Q * 2,))] == [KIND]


def check_a_held_voice_that_moves_on_by_leap_is_decided() -> None:
    """MUST REJECT: the held voice has its successor inside the notes given (a leap), so the frontier does not open
    it: the clash is decided now."""
    notes = [_n(71, Fraction(0), Q, 0), _n(69, Fraction(0), Q, 1), _n(64, Q, Q, 1)]
    assert [f.kind for f in unresolved_struck_second(notes, open_at=(Q * 2,))] == [KIND]
