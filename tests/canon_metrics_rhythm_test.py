"""The BREATHING measurements (canon.canon_metrics_rhythm, spec S0.1) and their must-reject
fixtures (E007): long values, rests, staggered attacks and the dyad's consonance.

An IOI is measured between consecutive ONSETS, so a voice of n notes has n-1 of them and the last
note's length is never invented; every share below is over that count.
"""

from fractions import Fraction

import pytest

from canon import canon_metrics_rhythm as cr
from checker.note_stream_reader import NoteRow

_Q = Fraction(1, 4)
_E = Fraction(1, 8)
_H = Fraction(1, 2)


def _rows(events: list[tuple[Fraction, int, Fraction]]) -> tuple[NoteRow, ...]:
    """`(onset, midi, sounding)` triples as note rows; the bar is not read here."""
    return tuple(NoteRow(onset=o, midi=m, duration=d, bar=1) for o, m, d in events)


def _legato(onsets: list[Fraction], midis: list[int], step: Fraction) -> tuple[NoteRow, ...]:
    return _rows([(o, m, step) for o, m in zip(onsets, midis)])


# ---- ioi_events -----------------------------------------------------------------------------

def check_ioi_events_are_between_consecutive_onsets() -> None:
    rows = _legato([Fraction(0), _Q, _H], [60, 62, 64], _Q)
    events = cr.ioi_events(rows)
    assert [ioi for _o, ioi, _g in events] == [_Q, _Q]      # n-1 intervals, never n
    assert [gap for _o, _i, gap in events] == [Fraction(0), Fraction(0)]


def check_ioi_events_refuse_a_voice_that_cannot_have_one() -> None:
    """One note is not a rhythm: the measurement refuses rather than inventing an interval."""
    with pytest.raises(AssertionError, match="at least two attacks|two notes"):
        cr.ioi_events(_legato([Fraction(0)], [60], _Q))


# ---- value_shares / rest_time_share ---------------------------------------------------------

def check_all_legato_reads_no_rest() -> None:
    """Every note sounding its whole interval is silence-free -- the shape our canons had."""
    assert cr.rest_time_share(_legato([Fraction(0), _Q, _H, Fraction(3, 4)],
                                      [60, 62, 64, 65], _Q)) == 0.0


def check_one_minim_is_the_longest_and_counts_toward_the_long_share() -> None:
    """Two quavers then a note HELD for a minim before the next attack. The final note carries no
    interval at all (there is no next onset), so the minim has to be a real gap between attacks --
    which is exactly the reading that makes a held note visible in the statistics."""
    rows = _rows([(Fraction(0), 60, _E), (_E, 62, _E), (_Q, 64, _H), (Fraction(3, 4), 65, _Q)])
    ge_quarter, ge_minim, ge_fast, longest, base = cr.value_shares(rows)
    assert longest == _H and base == _E
    assert ge_minim == pytest.approx(1 / 3) and ge_quarter == pytest.approx(1 / 3)
    assert ge_fast == 0.0                             # nothing at or under a 1/16


def check_a_gap_at_the_threshold_is_a_rest_and_a_shorter_one_is_articulation() -> None:
    """`CANON_REST_MIN` (a 1/32) separates silence from a player's detache."""
    rested = _rows([(Fraction(0), 60, _Q - Fraction(1, 32)), (_Q, 62, _Q)])
    detached = _rows([(Fraction(0), 60, _Q - Fraction(1, 64)), (_Q, 62, _Q)])
    assert cr.rest_time_share(rested) > 0.0
    assert cr.rest_time_share(detached) == 0.0


# ---- staggered_attack_share -----------------------------------------------------------------

def check_two_voices_attacking_together_are_never_staggered() -> None:
    a = _legato([Fraction(0), _Q], [60, 62], _Q)
    assert cr.staggered_attack_share(a, a) == 0.0


def check_two_voices_attacking_apart_are_always_staggered() -> None:
    a = _legato([Fraction(0), _H], [60, 62], _H)
    b = _legato([_Q, Fraction(3, 4)], [67, 69], _H)
    assert cr.staggered_attack_share(a, b) == 1.0


# ---- dissonant_dyad_share -------------------------------------------------------------------

def check_a_fifth_is_consonant_and_a_second_is_not() -> None:
    """The consonance set is the piece checker's own (L017), never a private one."""
    lower = _legato([Fraction(0)], [60], _Q) + _legato([_Q], [60], _Q)
    fifth = _legato([Fraction(0)], [67], _Q) + _legato([_Q], [67], _Q)
    second = _legato([Fraction(0)], [62], _Q) + _legato([_Q], [62], _Q)
    assert cr.dissonant_dyad_share(lower, fifth) == 0.0
    assert cr.dissonant_dyad_share(lower, second) == 1.0


def check_a_resting_voice_makes_no_dyad() -> None:
    """A voice that has stopped cannot clash: the instant is not counted, not counted clean."""
    held = _rows([(Fraction(0), 60, Fraction(1, 16))])       # sounds only the first 16th
    against = _rows([(_Q, 62, _Q)])
    assert cr.dissonant_dyad_share(held, against) == 0.0
