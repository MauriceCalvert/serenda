"""Tests for the DCP sweep's ranking/dedup and the sweep manifest writer.

rank_results must dedupe identical pair content across seeds and order
stretto-bearing survivors ahead of richer-but-strettoless ones (the "ideally
one or more stretto offsets" criterion is the primary sort key); the
manifest writer must report each offset with its overlap fraction
(1 - offset/span, >= 0.5 by construction) and reject non-parallel
results/stems lists (the falsifiable input guard).
"""
from fractions import Fraction
from pathlib import Path

import pytest

from common.domain import GeneratedSubjectPair, SubjectZones
from common.testing.dto_builders import a_brief
from subject_generator.subject_dcp_certify import DcpCertification
from subject_generator.subject_dcp_report import write_dcp_manifest
from subject_generator.subject_dcp_search import DcpSubjectResult, rank_results
from subject_generator.subject_stretto import OffsetResult

_CLEAN_CERT: DcpCertification = DcpCertification(
    faults_by_distance=((7, 0), (9, 0), (11, 0)),
)


def _pair(*, degrees: list[int]) -> GeneratedSubjectPair:
    n: int = len(degrees)
    quarters: list[Fraction] = [Fraction(1, 4)] * n
    return GeneratedSubjectPair(
        subject_degrees=degrees, subject_durations=quarters,
        answer_degrees=degrees, answer_durations=quarters,
        answer_type="tonal", cs1_degrees=[1] * n, cs1_durations=quarters,
        cs2_degrees=None, cs2_durations=None,
        subject_pitch_levels=[d - degrees[0] for d in degrees],
        cs1_pitch_levels=[0] * n, cs2_pitch_levels=None,
        zones=SubjectZones(
            kopfmotiv_end=n, fortspinnung_end=n, kadenz_end=n, codetta_end=None,
        ),
        home_key="C", metre=(4, 4),
    )


def _offset(*, offset: Fraction, quality: Fraction) -> OffsetResult:
    return OffsetResult(
        offset=offset, viable=True, consonant_count=3, total_count=4,
        dissonance_cost=0, quality=quality,
    )


def _result(
    *, degrees: list[int], seed: int, richness: float,
    offsets: tuple[OffsetResult, ...] = (),
) -> DcpSubjectResult:
    return DcpSubjectResult(
        pair=_pair(degrees=degrees), brief=a_brief(seed=seed), seed=seed,
        certification=_CLEAN_CERT, stretto_offsets=offsets, richness=richness,
    )


def check_rank_prefers_stretto_then_richness_then_seed() -> None:
    strettoless_rich: DcpSubjectResult = _result(
        degrees=[1, 2, 3], seed=0, richness=0.9,
    )
    stretto_poor: DcpSubjectResult = _result(
        degrees=[1, 3, 2], seed=5, richness=0.2,
        offsets=(_offset(offset=Fraction(1, 4), quality=Fraction(3, 4)),),
    )
    stretto_rich: DcpSubjectResult = _result(
        degrees=[3, 2, 1], seed=7, richness=0.6,
        offsets=(_offset(offset=Fraction(1, 4), quality=Fraction(1)),),
    )
    ranked = rank_results(
        results=[strettoless_rich, stretto_poor, stretto_rich],
    )
    assert [r.seed for r in ranked] == [7, 5, 0], [r.seed for r in ranked]


def check_rank_dedupes_identical_pair_content_across_seeds() -> None:
    first: DcpSubjectResult = _result(degrees=[1, 2, 3], seed=1, richness=0.5)
    duplicate: DcpSubjectResult = _result(degrees=[1, 2, 3], seed=9, richness=0.5)
    other: DcpSubjectResult = _result(degrees=[1, 3, 5], seed=2, richness=0.5)
    ranked = rank_results(results=[first, duplicate, other])
    assert len(ranked) == 2, ranked
    assert {r.seed for r in ranked} == {1, 2}, ranked


def check_manifest_reports_overlap_from_offset_and_span(tmp_path: Path) -> None:
    """Three quarters span 3/4; a 1/4 delay overlaps 2/3 of the subject."""
    result: DcpSubjectResult = _result(
        degrees=[1, 2, 3], seed=3, richness=0.4,
        offsets=(_offset(offset=Fraction(1, 4), quality=Fraction(1, 2)),),
    )
    path: Path = tmp_path / "manifest.yaml"
    write_dcp_manifest(
        results=[result], stems=["dcp_C_3_00"], seeds=[3],
        pairs_collected=11, path=path,
    )
    text: str = path.read_text(encoding="ascii")
    assert "overlap: 0.67" in text, text
    assert "certified_distances: [7, 9, 11]" in text, text
    assert "pairs_collected: 11" in text, text
    assert "with_stretto: 1" in text, text


def check_manifest_rejects_non_parallel_stems(tmp_path: Path) -> None:
    result: DcpSubjectResult = _result(degrees=[1, 2, 3], seed=3, richness=0.4)
    with pytest.raises(AssertionError):
        write_dcp_manifest(
            results=[result], stems=[], seeds=[3],
            pairs_collected=1, path=tmp_path / "manifest.yaml",
        )
