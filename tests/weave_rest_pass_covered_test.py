"""The grammar-rest pass's breath never silences the texture (``weave.weave_rest_pass._covered``, toccata_implement.md
S4cc): a breath is covered where another part sounds through it, and not where every other part rests (REJECT half)."""
from dataclasses import replace
from fractions import Fraction as F

from weave.weave_note import Placed
from weave.weave_rest_pass import _covered, _division_keys


def _p(voice: int, onset: F, duration: F) -> Placed:
    return Placed(voice=voice, onset=onset, duration=duration, pitch=60, degree=1, role="S", prov="t")


def check_a_breath_under_another_sounding_part_is_covered() -> None:
    surface = [_p(0, F(0), F(1, 4)), _p(1, F(0), F(1, 8)), _p(1, F(1, 8), F(1, 8))]
    assert _covered(surface, 0, F(1, 8), F(1, 4))


def check_a_breath_where_every_other_part_rests_is_not_covered() -> None:
    surface = [_p(0, F(0), F(1, 4)), _p(1, F(0), F(1, 8)), _p(2, F(3, 16), F(1, 8))]   # a sixteenth gap at 1/8
    assert not _covered(surface, 0, F(1, 8), F(1, 4))


def check_rest_division_keeps_subject_and_cadence_durations() -> None:
    surface = [
        replace(_p(0, F(0), F(1, 4)), role="free"),
        _p(0, F(1, 4), F(1, 4)),
        replace(_p(0, F(1, 2), F(1, 4)), role="stamp"),
        replace(_p(0, F(3, 4), F(1, 4)), role="free"),
    ]
    assert _division_keys(surface, 0, F(1, 2)) == [(0, F(0))]
