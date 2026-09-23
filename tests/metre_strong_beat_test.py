"""Strong-beat detection across simple and compound metres (theory.metre).

Falsifiable fixtures for both halves of the same mistake -- a ``% 2`` alternation
written for 4/4 and applied to bars that do not divide in two.

COMPOUND: the 9/8 cases FAIL on the original implementation, which marked the 3rd
eighth of a 9/8 bar strong, so a passing tone there read as an unprepared
strong-beat dissonance (R015) and rejected real Bach. Fixed first.

ODD SIMPLE: the triple-metre cases FAIL on the implementation that followed, which
kept the alternation for simple metre. It restarts at each downbeat, so in a
3-beat bar it lands on the LAST beat -- the upbeat into the next bar -- and every
3/4 piece judged its weakest beat as an accent. An earlier version of this file
pinned that as "the existing even-position convention", which froze the defect.
`minuet`, `sarabande` (3/4) and `hornpipe` (3/2) ship on this predicate and 24
modules read it.

4/4 and every compound metre are unchanged, and asserted so here.
"""

from fractions import Fraction

from theory.metre import (
    is_compound_metre,
    is_strong_beat_onset,
    strong_beat_onsets_in_range,
)


def check_is_compound_metre_classification() -> None:
    for metre in ((6, 8), (9, 8), (12, 8), (6, 16)):
        assert is_compound_metre(metre=metre), f"{metre} is compound"
    for metre in ((4, 4), (3, 4), (2, 4), (2, 2), (3, 8), (3, 2)):
        assert not is_compound_metre(metre=metre), f"{metre} is simple (3/8 is simple triple)"


def check_even_simple_metre_strong_beats() -> None:
    # 4/4: beats 1 and 3 strong (sub-unit positions 0, 2), 2 and 4 weak.
    assert is_strong_beat_onset(onset=Fraction(0), metre=(4, 4))
    assert is_strong_beat_onset(onset=Fraction(1, 2), metre=(4, 4))       # beat 3
    assert not is_strong_beat_onset(onset=Fraction(1, 4), metre=(4, 4))   # beat 2
    assert not is_strong_beat_onset(onset=Fraction(3, 4), metre=(4, 4))   # beat 4
    # 2/4 and 2/2: the downbeat alone -- one group of two.
    assert is_strong_beat_onset(onset=Fraction(0), metre=(2, 4))
    assert not is_strong_beat_onset(onset=Fraction(1, 4), metre=(2, 4))   # beat 2
    assert not is_strong_beat_onset(onset=Fraction(1, 2), metre=(2, 2))   # beat 2
    # off-beat onsets are never strong.
    assert not is_strong_beat_onset(onset=Fraction(1, 8), metre=(4, 4))


def check_a_triple_simple_bar_accents_only_its_downbeat() -> None:
    """Must-reject for the odd-numerator gate: a 3-beat bar is not two groups of anything, so
    beat 3 -- the upbeat into the next bar -- is WEAK. The `% 2` alternation restarts each bar
    and so landed on it, which made every 3/4 piece judge its weakest beat as an accent:
    `minuet`, `sarabande` and `hornpipe` (3/2) all ship on this predicate."""
    for metre, beat_2, beat_3 in (((3, 4), Fraction(1, 4), Fraction(1, 2)),
                                  ((3, 2), Fraction(1, 2), Fraction(1)),
                                  ((3, 8), Fraction(1, 8), Fraction(1, 4))):
        assert is_strong_beat_onset(onset=Fraction(0), metre=metre), f"{metre} downbeat"
        assert not is_strong_beat_onset(onset=beat_2, metre=metre), f"{metre} beat 2"
        assert not is_strong_beat_onset(onset=beat_3, metre=metre), f"{metre} beat 3"


def check_a_triple_bar_is_weak_in_every_bar_not_just_the_first() -> None:
    """The alternation restarted at each downbeat, so the fault repeated bar after bar."""
    bar: Fraction = Fraction(3, 4)
    for n in range(4):
        assert is_strong_beat_onset(onset=bar * n, metre=(3, 4))
        assert not is_strong_beat_onset(onset=bar * n + Fraction(1, 2), metre=(3, 4))


def check_an_irregular_bar_claims_only_its_downbeat() -> None:
    """5/4 groups 2+3 or 3+2 and the bar alone cannot say which, so only the downbeat is
    claimed. Under-marking is the safe direction: a false accent invents dissonance faults."""
    assert is_strong_beat_onset(onset=Fraction(0), metre=(5, 4))
    for beat in range(1, 5):
        assert not is_strong_beat_onset(onset=Fraction(beat, 4), metre=(5, 4)), f"beat {beat + 1}"


def check_compound_metre_strong_beats() -> None:
    # 9/8: the dotted-quarter beat spans three eighths -> strong at beats 1,4,7
    # (sub-unit positions 0, 3, 6); every other eighth is weak.
    strong_eighths = {0, 3, 6}
    for e in range(9):
        onset = Fraction(e, 8)
        expected = e in strong_eighths
        assert is_strong_beat_onset(onset=onset, metre=(9, 8)) is expected, (
            f"9/8 eighth {e} (beat {e + 1}) strong={expected}"
        )
    # The bug's signature: the 3rd eighth (beat 3) is WEAK, not strong.
    assert not is_strong_beat_onset(onset=Fraction(2, 8), metre=(9, 8))
    # 6/8: strong at beats 1, 4 (positions 0, 3).
    assert is_strong_beat_onset(onset=Fraction(0), metre=(6, 8))
    assert is_strong_beat_onset(onset=Fraction(3, 8), metre=(6, 8))
    assert not is_strong_beat_onset(onset=Fraction(1, 8), metre=(6, 8))
    assert not is_strong_beat_onset(onset=Fraction(4, 8), metre=(6, 8))
    # 12/8: strong at beats 1, 4, 7, 10 (positions 0, 3, 6, 9).
    for e in (0, 3, 6, 9):
        assert is_strong_beat_onset(onset=Fraction(e, 8), metre=(12, 8))
    for e in (1, 2, 4, 5, 7, 8, 10, 11):
        assert not is_strong_beat_onset(onset=Fraction(e, 8), metre=(12, 8))


def check_strong_beat_onsets_in_range_compound() -> None:
    # One 9/8 bar: strong onsets at 0, 3/8, 6/8 (beats 1, 4, 7).
    got = strong_beat_onsets_in_range(
        start=Fraction(0), end=Fraction(9, 8), metre=(9, 8),
    )
    assert got == [Fraction(0), Fraction(3, 8), Fraction(6, 8)], got
    # One 4/4 bar is unchanged: strong onsets at 0, 1/2 (beats 1, 3).
    got44 = strong_beat_onsets_in_range(
        start=Fraction(0), end=Fraction(1), metre=(4, 4),
    )
    assert got44 == [Fraction(0), Fraction(1, 2)], got44


def check_strong_beat_onsets_agree_with_the_predicate_in_an_odd_bar() -> None:
    """MUST-REJECT the retired alternation: a 3/4 bar is accented on its downbeat only, so beat 3
    -- the upbeat into the next bar -- is not a strong onset; nor is the third eighth of 3/8. The
    range reads `is_strong_beat_onset` rather than restating it."""
    got34 = strong_beat_onsets_in_range(start=Fraction(0), end=Fraction(3, 2), metre=(3, 4))
    assert got34 == [Fraction(0), Fraction(3, 4)], got34
    got38 = strong_beat_onsets_in_range(start=Fraction(0), end=Fraction(3, 4), metre=(3, 8))
    assert got38 == [Fraction(0), Fraction(3, 8)], got38
    for metre in ((2, 4), (3, 4), (4, 4), (6, 8), (9, 8), (3, 8), (2, 2), (12, 8)):
        span = Fraction(metre[0], metre[1]) * 3
        got = strong_beat_onsets_in_range(start=Fraction(1, 16), end=span, metre=metre)
        want = [Fraction(k, 64) for k in range(4, int(span * 64))
                if is_strong_beat_onset(onset=Fraction(k, 64), metre=metre)]
        assert got == want, (metre, got, want)
