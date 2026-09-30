"""The leading-note duty (theory.leading_tone_duty; subject_quality_first.md addendum A4): LN-a a peak leading note
rises within two notes, LN-b a leading note entered from below never falls away by a leap unless onto the tonic,
an open duty carried to the next notes, the head's interior and the last note exempt. Levels from the opening
note (level 0 = degree 1 unless stated)."""
from theory.leading_tone_duty import duty_broken, leading_notes, open_duties


def _degrees(levels: list[int], opening: int = 1) -> list[int]:
    return [(opening - 1 + level) % 7 + 1 for level in levels]


def _broken(levels: list[int], key: str = "C", *, bound_from: int = 0, closed: bool = False,
            opening: int = 1) -> bool:
    return duty_broken(levels=levels, degrees=_degrees(levels, opening), key=key, bound_from=bound_from,
                       closed=closed)


def check_major_leading_notes_are_every_seventh_degree() -> None:
    """C major: every B is a leading note, whatever follows it."""
    levels = [0, 6, 5, 6, 7]
    assert leading_notes(degrees=_degrees(levels), levels=levels, key="C") == [False, True, False, True, False]


def check_minor_leading_notes_are_the_raised_ones_only() -> None:
    """A minor: G-sharp rising to A is a leading note; G falling by a step to F is the subtonic, and owes
    nothing."""
    levels = [0, 6, 7, 6, 5]
    assert leading_notes(degrees=_degrees(levels), levels=levels, key="Am") == [False, True, False, False, False]


def check_ln_a_must_reject_a_peak_walked_away_from() -> None:
    """MUST-REJECT (Bob: "shoots straight up to the G-sharp and walks away from it"): C E G B A G -- B is the
    highest note yet and neither of the next two rises. In A minor, A C E G-sharp, down to the tonic A and on to
    B, never rises above the G-sharp either (falling by a step instead would make it the subtonic)."""
    assert _broken([0, 2, 4, 6, 5, 4])
    assert _broken([0, 2, 4, 6, 0, 1], "Am")


def check_ln_a_must_pass_when_paid() -> None:
    """B to C, or B A C: a higher note within two; a leading note under an earlier peak owes no rise."""
    assert not _broken([0, 2, 4, 6, 7])
    assert not _broken([0, 2, 4, 6, 5, 7])
    assert not _broken([0, 8, 6, 5, 4])                  # C D' B A G: B stands under D'


def check_ln_a_open_duty_is_carried_not_judged() -> None:
    """An unclosed line owes the rise to notes still to come; closed, the same line is broken. The subject's last
    note is exempt."""
    assert not _broken([0, 2, 4, 6]) and not _broken([0, 2, 4, 6], closed=True)
    assert not _broken([0, 2, 4, 6, 5])
    assert _broken([0, 2, 4, 6, 5], closed=True)
    assert open_duties(levels=[0, 2, 4, 6, 5], degrees=_degrees([0, 2, 4, 6, 5]), key="C", bound_from=0) == (3,)
    assert open_duties(levels=[0, 2, 4, 6, 7], degrees=_degrees([0, 2, 4, 6, 7]), key="C", bound_from=0) == ()


def check_a_duty_open_at_a_operation_end_binds_the_next_operation() -> None:
    """CARRIED: the line C E G B owes B a rise; a next operation falling A G breaks it, one rising to C pays it."""
    line = [0, 2, 4, 6]
    assert _broken([*line, 5, 4])
    assert not _broken([*line, 7, 5])


def check_ln_b_must_reject_a_leap_down_from_a_leading_note_entered_from_below() -> None:
    """MUST-REJECT (Bob: "drops the leading note to 5"): G B then down a third to G, or down to F."""
    assert _broken([0, 4, 6, 4])
    assert _broken([0, 4, 6, 3])
    assert _broken([0, 4, 6, 4], "Am", opening=1)        # A E G-sharp E


def check_ln_b_must_pass() -> None:
    """Down by a step; down by a leap onto the tonic; a rising broken dominant (G B D); a leading note entered
    from above that leaps away (not bound: NOT ADDRESSED)."""
    assert not _broken([0, 4, 6, 5, 7])
    assert not _broken([0, 7, 4, 6, 0])                  # C C' G B, then B down to C: the tonic
    assert not _broken([0, 4, 6, 8])
    assert not _broken([0, 7, 6, 4, 5])                  # C C' B G: B entered from above


def check_the_heads_interior_is_exempt() -> None:
    """A duty wholly inside the head is Bach's: C E G B A G with the head the first six notes owes nothing; with
    the head the first five, the window reaches the spin and it is broken. LN-b likewise by its leaving note:
    C C' G B G A (B under an earlier peak, so LN-b alone) with the head the first five notes, then four."""
    assert not _broken([0, 2, 4, 6, 5, 4], bound_from=6)
    assert _broken([0, 2, 4, 6, 5, 4], bound_from=5)
    assert not _broken([0, 7, 4, 6, 4, 5], bound_from=5)
    assert _broken([0, 7, 4, 6, 4, 5], bound_from=4)


def check_the_minor_subtonic_owes_nothing() -> None:
    """A C E G F closed: G falls by a step, so it is natural and no leading note -- where C major's B A, closed,
    is broken."""
    assert not _broken([0, 2, 4, 6, 5], "Am", closed=True)
    assert _broken([0, 2, 4, 6, 5], "C", closed=True)


def check_opening_on_the_fifth() -> None:
    """Opening degree 5 (level 0 = G in C): level 2 is B. G B A leaves B by a step, its rise still owed; G A B G
    leaves it by a leap down a third, and LN-b is broken."""
    assert not _broken([0, 2, 1], opening=5)
    assert _broken([0, 1, 2, 0], opening=5)
