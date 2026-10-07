"""K2 deviation_vocabulary_closed (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S3): every recorded difference is a member
of the closed ``Deviation`` vocabulary with exactly one ruled status; a lawful status cites a dated ruling and a path
that exists; a pending status names a ruling the spec owes."""
from pathlib import Path

import pytest

from common.domain_deviation import DEVIATION_STATUS, RULINGS_OWED, Deviation, Lawful, Pending, Unlawful
from common.domain_realisation_entry import Recorded

_REPO: Path = Path(__file__).resolve().parents[1]


def check_every_member_has_exactly_one_status() -> None:
    assert set(DEVIATION_STATUS) == set(Deviation)
    assert all(isinstance(s, (Lawful, Unlawful, Pending)) for s in DEVIATION_STATUS.values())


def check_every_lawful_citation_names_an_existing_path() -> None:
    lawful = {m: s for m, s in DEVIATION_STATUS.items() if isinstance(s, Lawful)}
    assert lawful, "the shipped table admits lawful members"
    missing = {m.name: s.path for m, s in lawful.items() if not (_REPO / s.path).exists()}
    assert not missing, f"lawful citations name paths that do not exist: {missing}"


def check_every_pending_member_names_an_owed_ruling() -> None:
    assert all(s.ruling in RULINGS_OWED for s in DEVIATION_STATUS.values() if isinstance(s, Pending))


def check_the_two_conflicts_are_unlawful_until_ruled() -> None:
    """R1 and R4 are conflicts between his own records: classed unlawful under L021 until he rules (spec S11)."""
    assert isinstance(DEVIATION_STATUS[Deviation.DEVICE_SUBSTITUTED], Unlawful)
    assert isinstance(DEVIATION_STATUS[Deviation.LEVEL_SUBSTITUTED], Unlawful)


def check_a_free_text_reason_is_refused() -> None:
    with pytest.raises(AssertionError, match="never free text"):
        Recorded(member="the device did not fit", detail="bar 18")   # type: ignore[arg-type]


def check_a_lawful_status_without_a_dated_path_is_refused() -> None:
    with pytest.raises(AssertionError, match="dated ruling"):
        Lawful("the operator liked it")


def check_a_pending_status_naming_an_unowed_ruling_is_refused() -> None:
    with pytest.raises(AssertionError, match="ruling the spec owes"):
        Pending("R99")


def check_a_recorded_member_is_admitted() -> None:
    assert Recorded(Deviation.DELAY_RECHOSEN, "delay 1/4, planned 3/8").member is Deviation.DELAY_RECHOSEN
