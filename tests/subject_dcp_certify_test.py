"""The DCP verdict carrier read off a pair's stamped profile (DcpCertification.from_pair).

Invertibility is measured ONCE at pair export (counterpoint.certify -- tested in
tests/counterpoint/certify_test); this module tests the READ side: from_pair relabels the
pair's interval-named `invertible_at` / `inversion_shifts` into the step-based verdict the
DCP layer ranks on, with no realisation and no re-check. Both directions are pinned,
including the carrier-consistency falsifier.
"""
from fractions import Fraction

import pytest

from common.domain import GeneratedSubjectPair, SubjectZones
from subject_generator.subject_dcp_certify import DCP_DISTANCES, DcpCertification


def _stamped(
    *, invertible_at: tuple[int, ...], inversion_shifts: tuple[tuple[int, int], ...],
) -> GeneratedSubjectPair:
    """A minimal pair carrying a stamped invertibility profile (interval numbers)."""
    return GeneratedSubjectPair(
        subject_degrees=[1, 3], subject_durations=[Fraction(1, 4)] * 2,
        answer_degrees=[1, 3], answer_durations=[Fraction(1, 4)] * 2, answer_type="tonal",
        cs1_degrees=[1, 1], cs1_durations=[Fraction(1, 4)] * 2,
        cs2_degrees=None, cs2_durations=None,
        subject_pitch_levels=[0, 2], cs1_pitch_levels=[0, 0], cs2_pitch_levels=None,
        zones=SubjectZones(kopfmotiv_end=2, fortspinnung_end=2, kadenz_end=2, codetta_end=None),
        home_key="C", metre=(4, 4),
        invertible_at=invertible_at, inversion_shifts=inversion_shifts,
    )


def check_from_pair_reads_the_full_profile() -> None:
    """A pair stamped 8/10/12 reads back to certified steps 7/9/11, clean, with the
    exchange shift per certified distance."""
    cert = DcpCertification.from_pair(_stamped(
        invertible_at=(8, 10, 12), inversion_shifts=((8, 14), (10, 16), (12, 11))))
    assert cert.clean, cert
    assert cert.certified_distances == DCP_DISTANCES, cert
    assert cert.shift_at(7) == 14 and cert.shift_at(9) == 16 and cert.shift_at(11) == 11, cert


def check_from_pair_reads_a_partial_profile() -> None:
    """A tenth-and-twelfth-only pair (no octave) is NOT clean and certifies at 9/11
    alone -- the octave-dropped profile the re-frame is built to record."""
    cert = DcpCertification.from_pair(_stamped(
        invertible_at=(10, 12), inversion_shifts=((10, 16), (12, 11))))
    assert not cert.clean, cert
    assert cert.certified_distances == (9, 11), cert
    with pytest.raises(AssertionError):
        cert.shift_at(7)  # the octave is not certified -> no shift recorded


def check_shift_at_rejects_an_interval_name() -> None:
    """shift_at is keyed by diatonic-step DISTANCE (7/9/11), not interval NAME
    (8/10/12); asking for 8 must fail loudly, not silently miss."""
    cert = DcpCertification.from_pair(_stamped(
        invertible_at=(8, 10, 12), inversion_shifts=((8, 14), (10, 16), (12, 11))))
    with pytest.raises(AssertionError):
        cert.shift_at(8)


def check_from_pair_refuses_inconsistent_shifts() -> None:
    """FALSIFIABLE carrier consistency: a pair certifying at a distance it carries no
    exchange shift for is refused, never silently dropped."""
    with pytest.raises(AssertionError, match="every certified distance"):
        DcpCertification.from_pair(_stamped(
            invertible_at=(8, 10, 12), inversion_shifts=((8, 14), (10, 16))))  # 12 missing
