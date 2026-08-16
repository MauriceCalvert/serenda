"""Tests for the direct DCP 8/10/12 certifier (subject_dcp_certify).

The certifier realises each derivative combination (CS shifted up by the
inversion distance plus whole octaves until the voices exchange) and judges
it with the pair gate's own authorities. Fixtures are hand-realisable:

- a third-over-pedal pair is invertible at 7, 9 and 11 (thirds/octaves only,
  oblique motion) and must certify CLEAN at all three;
- a bare strong-beat FIFTH inverts to a fourth at the octave (fault) yet to
  a sixth at the tenth and an octave at the twelfth (clean) -- the
  distance-selective falsifier;
- PARALLEL THIRDS in similar motion invert to parallel OCTAVES at the tenth
  -- the derived-parallel falsifier the mod-7 proxy cannot see.
"""
from fractions import Fraction

import pytest

from common.domain import GeneratedSubjectPair, SubjectZones
from common.testing.dto_builders import a_brief
from subject_generator.subject_dcp_certify import (
    DCP_DISTANCES,
    DcpCertification,
    certify_pair_dcp,
    derived_statement_faults,
    exchange_shift,
)

_METRE: tuple[int, int] = (4, 4)
_KEY: str = "C"


def _pair(
    *,
    subject_degrees: list[int],
    subject_pitch_levels: list[int],
    cs_degrees: list[int],
    cs_pitch_levels: list[int],
    durations: list[Fraction],
) -> GeneratedSubjectPair:
    """A minimal 2-voice pair carrying what the certifier reads."""
    n: int = len(subject_degrees)
    return GeneratedSubjectPair(
        subject_degrees=subject_degrees,
        subject_durations=list(durations),
        answer_degrees=list(subject_degrees),
        answer_durations=list(durations),
        answer_type="tonal",
        cs1_degrees=cs_degrees,
        cs1_durations=list(durations),
        cs2_degrees=None,
        cs2_durations=None,
        subject_pitch_levels=subject_pitch_levels,
        cs1_pitch_levels=cs_pitch_levels,
        cs2_pitch_levels=None,
        zones=SubjectZones(
            kopfmotiv_end=n, fortspinnung_end=n, kadenz_end=n, codetta_end=None,
        ),
        home_key=_KEY,
        metre=_METRE,
    )


def _third_over_pedal() -> GeneratedSubjectPair:
    """Subject 3-2-3 over a held tonic: verticals are thirds (and one weak
    passing second), motion oblique -- invertible at 7, 9 and 11."""
    return _pair(
        subject_degrees=[3, 2, 3], subject_pitch_levels=[0, -1, 0],
        cs_degrees=[1, 1, 1], cs_pitch_levels=[0, 0, 0],
        durations=[Fraction(1, 4), Fraction(1, 4), Fraction(1, 2)],
    )


def check_invertible_pair_certifies_clean_at_all_distances() -> None:
    cert: DcpCertification = certify_pair_dcp(
        pair=_third_over_pedal(), brief=a_brief(),
    )
    assert cert.clean, cert
    assert cert.certified_distances == DCP_DISTANCES, cert


def check_strong_fifth_fails_octave_passes_tenth_and_twelfth() -> None:
    """A struck fifth derives a FOURTH at the octave (unprepared strong-beat
    dissonance), a SIXTH at the tenth and an OCTAVE at the twelfth."""
    fifth_pair: GeneratedSubjectPair = _pair(
        subject_degrees=[5], subject_pitch_levels=[0],
        cs_degrees=[1], cs_pitch_levels=[0],
        durations=[Fraction(1, 2)],
    )
    cert: DcpCertification = certify_pair_dcp(pair=fifth_pair, brief=a_brief())
    assert not cert.clean, cert
    assert cert.certified_distances == (9, 11), cert


def check_parallel_thirds_fail_at_the_tenth() -> None:
    """Similar-motion thirds derive parallel OCTAVES at the tenth -- the
    derived parallel the safe-interval proxy cannot detect."""
    thirds: GeneratedSubjectPair = _pair(
        subject_degrees=[3, 4], subject_pitch_levels=[0, 1],
        cs_degrees=[1, 2], cs_pitch_levels=[0, 1],
        durations=[Fraction(1, 4), Fraction(1, 4)],
    )
    cert: DcpCertification = certify_pair_dcp(pair=thirds, brief=a_brief())
    faults: dict[int, int] = dict(cert.faults_by_distance)
    assert faults[9] > 0, cert
    tenth_faults: list = derived_statement_faults(
        subject_degrees=[3, 4], subject_durations=[Fraction(1, 4)] * 2,
        subject_pitch_levels=[0, 1], cs_degrees=[1, 2],
        cs_durations=[Fraction(1, 4)] * 2, cs_pitch_levels=[0, 1],
        distance=9, key=_KEY, metre=_METRE,
    )
    assert any(f.kind == "parallel_perfect" for f in tenth_faults), tenth_faults


def check_exchange_shift_exchanges_and_preserves_class() -> None:
    """The shift is the distance mod 7 (Taneyev class arithmetic intact) and
    large enough that the shifted CS opens ABOVE the whole subject."""
    for distance in DCP_DISTANCES:
        shift: int = exchange_shift(
            subject_degrees=[3, 2, 3], subject_pitch_levels=[0, -1, 0],
            cs_degrees=[1, 1, 1], cs_pitch_levels=[0, 0, 0],
            distance=distance,
        )
        assert shift % 7 == distance % 7, (distance, shift)
        # Subject tops out at position 5*7+2 = 37; CS floor is 4*7+0 = 28.
        assert 28 + shift > 37, (distance, shift)


def check_certification_records_the_exchange_shift_the_catalogue_exports() -> None:
    """certify_pair_dcp carries the exchange shift for every DCP distance, and
    each equals the standalone exchange_shift -- the value the catalogue export
    (manifest inversion_shifts, .stats) reads back."""
    pair: GeneratedSubjectPair = _third_over_pedal()
    cert: DcpCertification = certify_pair_dcp(pair=pair, brief=a_brief())
    assert {d for d, _ in cert.shift_by_distance} == set(DCP_DISTANCES), cert
    for distance in DCP_DISTANCES:
        assert cert.shift_at(distance) == exchange_shift(
            subject_degrees=pair.subject_degrees,
            subject_pitch_levels=pair.subject_pitch_levels,
            cs_degrees=pair.cs1_degrees,
            cs_pitch_levels=pair.cs1_pitch_levels,
            distance=distance,
        ), distance


def check_shift_at_rejects_an_interval_name() -> None:
    """shift_at is keyed by diatonic-step DISTANCE (7/9/11), not interval NAME
    (8/10/12); asking for 8 must fail loudly, not silently miss."""
    cert: DcpCertification = certify_pair_dcp(
        pair=_third_over_pedal(), brief=a_brief(),
    )
    with pytest.raises(AssertionError):
        cert.shift_at(8)


def check_certifier_is_deterministic() -> None:
    runs: list[DcpCertification] = [
        certify_pair_dcp(pair=_third_over_pedal(), brief=a_brief())
        for _ in range(3)
    ]
    assert runs[0] == runs[1] == runs[2], runs


def check_unbounded_range_suppresses_range_faults() -> None:
    """The derivative is realised out of any instrument compass (CS lifted an
    octave+); check_piece with the certifier's unbounded voice_ranges must emit
    NO 'range' fault, where the default compass would. Guards the sweep-log
    flood fix (24,704 spurious range lines in a 3-unit run)."""
    from checker.piece_checker import check_piece
    from theory.harmony import realise_statement_voices
    from subject_generator.subject_dcp_certify import _UNBOUNDED_RANGE
    # A two-voice combination seated deliberately high (octave 7) so its pitches
    # fall outside check_piece's default compass.
    notes = realise_statement_voices(
        voices=[
            ([1, 3, 5], [Fraction(1, 4)] * 3, [0, 2, 4], 7),
            ([1, 3, 5], [Fraction(1, 4)] * 3, [0, 2, 4], 6),
        ],
        key=_KEY, metre=_METRE,
    )
    default = [f for f in check_piece(notes=notes, metre=_METRE) if f.kind == "range"]
    unbounded = [
        f for f in check_piece(notes=notes, metre=_METRE, voice_ranges=_UNBOUNDED_RANGE)
        if f.kind == "range"
    ]
    assert default, "fixture must be out of the default compass (else vacuous)"
    assert not unbounded, unbounded
