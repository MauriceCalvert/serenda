"""Tests for the per-subject DCP .stats.txt summary (subject_dcp_stats).

The block must name octave/tenth/twelfth invertibility (YES/no), list valid
strettos with their overlap %, and prepend cleanly above the generic cell
stats (operator ruling 2026-07-20: the .stats.txt was silent about both).
"""
from fractions import Fraction
from pathlib import Path

from common.domain import GeneratedSubjectPair, SubjectZones
from common.testing.dto_builders import a_brief
from subject_generator.subject_dcp_certify import DcpCertification
from subject_generator.subject_dcp_search import DcpSubjectResult
from subject_generator.subject_dcp_stats import dcp_summary_lines, prepend_dcp_summary
from subject_generator.subject_dcp_stretto import OffsetResult


def _cert(*certified: int) -> DcpCertification:
    return DcpCertification(
        faults_by_distance=tuple(
            (d, 0 if d in certified else 1) for d in (7, 9, 11)
        ),
        shift_by_distance=tuple((d, d + 7) for d in (7, 9, 11)),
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


def _result(
    *, certified: tuple[int, ...], offsets: tuple[OffsetResult, ...] = (),
    inversion_offsets: tuple[OffsetResult, ...] = (),
    cs_dovetail: int = 0, cs_rhythm_changes: int = 0,
) -> DcpSubjectResult:
    return DcpSubjectResult(
        pair=_pair(degrees=[1, 2, 3]), brief=a_brief(seed=0), seed=0,
        certification=_cert(*certified), stretto_offsets=offsets, richness=0.0,
        inversion_stretto_offsets=inversion_offsets,
        cs_dovetail=cs_dovetail, cs_rhythm_changes=cs_rhythm_changes,
    )


def check_summary_reports_distances_and_strettos() -> None:
    result: DcpSubjectResult = _result(
        certified=(7, 9),
        offsets=(OffsetResult(offset=Fraction(1, 4), viable=True,
                              consonant_count=3, total_count=4,
                              dissonance_cost=0, quality=Fraction(3, 4)),),
        inversion_offsets=(OffsetResult(offset=Fraction(1, 2), viable=True,
                                        consonant_count=2, total_count=2,
                                        dissonance_cost=0, quality=Fraction(1)),),
    )
    text: str = "\n".join(dcp_summary_lines(result=result))
    assert "octave  (8):  YES" in text, text
    assert "tenth   (10): YES" in text, text
    assert "twelfth (12): no" in text, text
    # The certified lines carry the CS exchange shift (7->14, 9->16).
    assert "octave  (8):  YES (CS exchange shift 14 diatonic steps)" in text, text
    assert "tenth   (10): YES (CS exchange shift 16 diatonic steps)" in text, text
    # 3 quarters span 3/4; a 1/4 delay overlaps 2/3 -> 67% (the self-stretto block).
    assert "Valid strettos vs self (overlap >= 50%):" in text, text
    assert "overlap 67%, quality 0.75" in text, text
    # The mirror stretto is reported in its own block (1/2 delay -> 33% overlap... wait
    # 1/2 over span 3/4 = 1 - 2/3 = 33%, quality 1.0).
    assert "Valid strettos vs inversion (the mirror stretto):" in text, text
    assert "overlap 33%, quality 1.0" in text, text


def check_summary_reports_no_stretto() -> None:
    text: str = "\n".join(dcp_summary_lines(result=_result(certified=(7,))))
    assert "octave  (8):  YES" in text, text
    assert "twelfth (12): no" in text, text
    assert "Valid strettos vs self (overlap >= 50%): none" in text, text
    assert "Valid strettos vs inversion (the mirror stretto): none" in text, text


def check_summary_reports_cs_rhythm() -> None:
    text: str = "\n".join(dcp_summary_lines(
        result=_result(certified=(7,), cs_dovetail=6, cs_rhythm_changes=4)))
    assert "Countersubject rhythm: 4 rhythm changes, dovetail 6" in text, text


def check_prepend_keeps_existing_stats(tmp_path: Path) -> None:
    stats: Path = tmp_path / "s.stats.txt"
    stats.write_text("CELL STATS BODY\n", encoding="ascii")
    prepend_dcp_summary(result=_result(certified=(7, 11)), stats_path=stats)
    text: str = stats.read_text(encoding="ascii")
    assert text.index("twelfth (12): YES") < text.index("CELL STATS BODY"), text


def check_prepend_tolerates_missing_file(tmp_path: Path) -> None:
    stats: Path = tmp_path / "missing.stats.txt"
    prepend_dcp_summary(result=_result(certified=(7,)), stats_path=stats)
    assert "octave  (8):  YES" in stats.read_text(encoding="ascii")
