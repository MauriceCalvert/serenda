"""`common.domain_realisation.is_full_subject` (plan_fidelity_spec.md S8 producer cure 1): the subject and its inversion are
full statements; a cell of either, a countersubject, a malformed inversion name and any other role are not."""
from fractions import Fraction as F

import pytest

from common.domain_realisation import is_full_subject
from weave.weave_line import WeaveLine, inverted

_SUBJECT: WeaveLine = WeaveLine((1, 2, 3), (F(1, 4), F(1, 4), F(1, 2)), (0, 1, 2), "S")


@pytest.mark.parametrize("axis", range(7))
def check_every_inversion_of_the_subject_is_a_full_statement(axis: int) -> None:
    assert is_full_subject(inverted(_SUBJECT, axis).name)


def check_the_subject_itself_is_a_full_statement() -> None:
    assert is_full_subject("S")


@pytest.mark.parametrize("role", ["S[4:9]", "Sinv3[0:4]", "CS1", "CS2", "CS1inv2", "Sinv", "Sinvx", "Shead", "dwell",
                                  "stamp", "", "s"])
def check_a_cell_a_countersubject_or_a_foreign_role_is_refused(role: str) -> None:
    assert not is_full_subject(role)
