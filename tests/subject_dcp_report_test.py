"""Tests for the DCP sweep manifest writer (subject_dcp_report).

The manifest must label each survivor by interval name (8/10/12, not steps),
report CS-rhythm + capability tallies (including with_inversion_stretto), emit BOTH
the self- and mirror-stretto offset blocks per row, surface the GRAIL ({tenth &
twelfth} AND self-stretto AND mirror stretto) in its own span with a count, cap the
listing without capping the tallies, and reject a non-parallel results/stems pair. The header states the
quality-first order and stamps its judgement (subject_quality_first.md P8), and every row stores its subject's
listener faults.
"""
import dataclasses
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from common.domain import GeneratedSubjectPair, SubjectZones
from common.testing.dto_builders import a_brief
from subject_generator.subject_dcp_certify import DcpCertification
from subject_generator.subject_dcp_report import write_dcp_manifest
from subject_generator.subject_dcp_search import DcpSubjectResult
from subject_generator.subject_dcp_stretto import OffsetResult


# The stamp a sweep writes -- every writer call must name one.
_STAMP: dict[str, str] = {"product": "complex", "archetype": "mixed", "rhythm_source": "inventions",
                          "head_rhythms": "corpus"}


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


def _offset(*, offset: Fraction, quality: Fraction) -> OffsetResult:
    return OffsetResult(
        offset=offset, viable=True, consonant_count=3, total_count=4,
        dissonance_cost=0, quality=quality,
    )


def _result(
    *, degrees: list[int], seed: int, certified: tuple[int, ...] = (7, 9, 11),
    offsets: tuple[OffsetResult, ...] = (),
    inversion_offsets: tuple[OffsetResult, ...] = (),
    cs_dovetail: int = 0, cs_rhythm_changes: int = 0,
    richness: float = 0.0, inversion_richness: float = 0.0,
    skeleton: tuple[str, ...] = (),
) -> DcpSubjectResult:
    return DcpSubjectResult(
        pair=_pair(degrees=degrees), brief=a_brief(seed=seed), seed=seed,
        certification=_cert(*certified), stretto_offsets=offsets,
        richness=richness, inversion_stretto_offsets=inversion_offsets,
        inversion_richness=inversion_richness,
        cs_dovetail=cs_dovetail, cs_rhythm_changes=cs_rhythm_changes,
        skeleton=skeleton,
    )


def check_manifest_reports_overlap_capability_and_tallies(tmp_path: Path) -> None:
    """Interval-name label, overlap %, CS fields, capability tallies."""
    tenth: DcpSubjectResult = _result(
        degrees=[1, 2, 3], seed=3, certified=(7, 9),
        offsets=(_offset(offset=Fraction(1, 4), quality=Fraction(1, 2)),),
        cs_dovetail=6, cs_rhythm_changes=4,
    )
    octave: DcpSubjectResult = _result(degrees=[1, 3, 5], seed=4, certified=(7,))
    path: Path = tmp_path / "m.yaml"
    write_dcp_manifest(results=[tenth, octave], stems=["dcp_C_3_00", "dcp_C_4_01"],
                       completed_units=[("major", 1, 3), ("major", 1, 4)],
                       pairs_collected=11, path=path, subject_source=_STAMP)
    text: str = path.read_text(encoding="ascii")
    assert "overlap: 0.67" in text, text
    assert "invertible_at: [8, 10]" in text, text  # interval names, not steps
    # Per-distance exchange shift, only for the CERTIFIED distances (7->14,
    # 9->16; the uncertified twelfth is absent).
    assert "inversion_shifts:" in text, text
    assert "{distance: 8, diatonic_shift: 14}" in text, text
    assert "{distance: 10, diatonic_shift: 16}" in text, text
    assert "diatonic_shift: 18" not in text, text  # twelfth not certified here
    assert "cs_dovetail: 6" in text, text
    assert "cs_rhythm_changes: 4" in text, text
    assert "invertible_octave: 2" in text, text
    assert "invertible_tenth: 1" in text, text
    assert "with_stretto: 1" in text, text
    assert "with_inversion_stretto: 0" in text, text          # neither row has a mirror stretto
    assert "inversion_stretto_offsets: []" in text, text      # the empty mirror block is emitted


def check_manifest_rows_are_renderable(tmp_path: Path) -> None:
    """Each survivor carries the realisable lines (pitch levels, head length) and the
    header records the sweep frame -- what dcp_render_entry needs to render a row
    without re-solving."""
    path: Path = tmp_path / "m.yaml"
    write_dcp_manifest(
        results=[_result(degrees=[1, 2, 3], seed=3)], stems=[""],
        completed_units=[("major", 1, 3)],
        pairs_collected=1, path=path, subject_source=_STAMP,
        frame={"metre": [4, 4], "bars": 2, "harmonic_rhythm": "bar"},
    )
    text: str = path.read_text(encoding="ascii")
    # The header records the sweep frame, its voice count and its kind (both key the library folder; a
    # 2-voice invertible sweep records the defaults -- design S8, sg_engaging_subjects_solution.md 4.6).
    assert ("frame: {metre: [4, 4], bars: 2, harmonic_rhythm: bar, voice_count: 2, invertible: true}"
            in text), text
    assert "subject_pitch_levels: [0, 1, 2]" in text, text
    assert "cs_pitch_levels:" in text, text
    assert "kopfmotiv_notes: 3" in text, text


def check_a_line_frame_header_states_its_own_criterion(tmp_path: Path) -> None:
    """A LINE frame's header records `invertible: false` and states the octave criterion and the no-rung
    order it was ranked by -- never the invertible frame's OR criterion and rung order."""
    path: Path = tmp_path / "m.yaml"
    write_dcp_manifest(
        results=[_result(degrees=[1, 2, 3], seed=3)], stems=[""],
        completed_units=[("major", 1, 3)], pairs_collected=1, path=path, subject_source=_STAMP,
        frame={"metre": [4, 4], "bars": 1, "harmonic_rhythm": "bar", "invertible": False},
    )
    text: str = path.read_text(encoding="ascii")
    assert "voice_count: 2, invertible: false}" in text, text
    assert "LINE frame" in text and "No rung" in text, text
    assert "Criterion (OR)" not in text and "Rows group by intricacy RUNG" not in text, text


def check_manifest_carries_quality_and_skeleton(tmp_path: Path) -> None:
    """Each row carries the harmonic skeleton (the lossless-render datum) and the
    subject-quality figures: both stretto richnesses and the grail quality (= the weaker of
    the two, here min(0.6, 0.4), the within-class rank key). The head-memorability score retired
    with the joint path writes nothing."""
    grail: DcpSubjectResult = _result(
        degrees=[1, 2, 3], seed=0, certified=(9, 11),
        offsets=(_offset(offset=Fraction(1, 4), quality=Fraction(1)),),
        inversion_offsets=(_offset(offset=Fraction(3, 8), quality=Fraction(4, 5)),),
        richness=0.6, inversion_richness=0.4,
        skeleton=("i", "V", "i"),
    )
    path: Path = tmp_path / "m.yaml"
    write_dcp_manifest(results=[grail], stems=["prize_C_0_00"], completed_units=[("major", 1, 0)],
                       pairs_collected=1, path=path, subject_source=_STAMP)
    text: str = path.read_text(encoding="ascii")
    assert "harmonic_skeleton: ['i', 'V', 'i']" in text, text
    assert "stretto_richness: 0.6" in text, text
    assert "inversion_richness: 0.4" in text, text
    assert "grail_quality: 0.4" in text, text          # min(0.6, 0.4), the weaker mirror
    assert "subject_interest" not in text, text


def check_manifest_prizes_span(tmp_path: Path) -> None:
    """A GRAIL ({tenth & twelfth} AND self-stretto AND mirror stretto) is listed in the
    `prizes:` span, above the ranked body, and counted. The grail here inverts at the
    tenth and twelfth but NOT the octave (certified=(9, 11)) -- proving the octave is
    not required -- and carries BOTH strettos. A pair with only the self-stretto (plain)
    is NOT a grail: the mirror-stretto requirement is the falsifier."""
    grail: DcpSubjectResult = _result(
        degrees=[1, 2, 3], seed=0, certified=(9, 11),
        offsets=(_offset(offset=Fraction(1, 4), quality=Fraction(1)),),
        inversion_offsets=(_offset(offset=Fraction(3, 8), quality=Fraction(4, 5)),),
    )
    plain: DcpSubjectResult = _result(
        degrees=[3, 2, 1], seed=1, certified=(7, 9, 11),
        offsets=(_offset(offset=Fraction(1, 4), quality=Fraction(1)),),  # self only, no mirror
    )
    path: Path = tmp_path / "m.yaml"
    write_dcp_manifest(results=[grail, plain], stems=["prize_C_0_00", ""],
                       completed_units=[("major", 1, 0), ("major", 1, 1)],
                       pairs_collected=9, path=path, subject_source=_STAMP)
    text: str = path.read_text(encoding="ascii")
    assert "prize_count: 1" in text, text                     # only the grail, not plain
    assert "with_stretto: 2" in text, text                    # both self-stretto
    assert "with_inversion_stretto: 1" in text, text          # only the grail has the mirror
    assert "prizes:  # GRAIL:" in text, text
    assert "inversion_stretto_offsets:" in text, text
    # Line-anchored ("subjects:" is also a substring of "invertible_subjects:").
    assert text.index("\nprizes:") < text.index("\nsubjects:"), text


def check_manifest_no_prizes(tmp_path: Path) -> None:
    path: Path = tmp_path / "m.yaml"
    write_dcp_manifest(results=[_result(degrees=[1, 2, 3], seed=0, certified=(7, 9))],
                       stems=[""], completed_units=[("major", 1, 0)],
                       pairs_collected=3, path=path, subject_source=_STAMP)
    text: str = path.read_text(encoding="ascii")
    assert "prize_count: 0" in text, text
    assert "prizes: []" in text, text


def check_manifest_list_limit_caps_listing_not_tallies(tmp_path: Path) -> None:
    results: list[DcpSubjectResult] = [
        _result(degrees=[1, 2, 3], seed=s, certified=(7,)) for s in range(5)
    ]
    path: Path = tmp_path / "m.yaml"
    write_dcp_manifest(results=results, stems=[""] * 5,
                       completed_units=[("major", 1, s) for s in range(5)],
                       pairs_collected=20, path=path, list_limit=2, subject_source=_STAMP)
    text: str = path.read_text(encoding="ascii")
    assert "invertible_subjects: 5" in text, text
    assert "listed_in_manifest: 2" in text, text
    assert text.count("  - stem:") == 2, text


def check_manifest_rejects_non_parallel_stems(tmp_path: Path) -> None:
    with pytest.raises(AssertionError):
        write_dcp_manifest(results=[_result(degrees=[1, 2, 3], seed=3)], stems=[],
                           completed_units=[("major", 1, 3)], pairs_collected=1,
                           path=tmp_path / "m.yaml", subject_source=_STAMP)


def check_manifest_header_stamps_the_subject_source(tmp_path: Path) -> None:
    """The header names the composer that built the rows, readable as YAML -- what makes a complex
    frame distinguishable from one that predates the stamp, on disk and in provenance.json."""
    path: Path = tmp_path / "m.yaml"
    stamp: dict[str, str] = {"product": "complex", "archetype": "mixed",
                             "rhythm_source": "inventions"}
    write_dcp_manifest(results=[_result(degrees=[1, 2, 3], seed=3)], stems=[""],
                       completed_units=[("major", 1, 3)], pairs_collected=1, path=path,
                       subject_source=stamp)
    assert yaml.safe_load(path.read_text(encoding="ascii"))["subject_source"] == stamp


def check_manifest_refuses_an_unknown_product(tmp_path: Path) -> None:
    """FALSIFIABLE: a stamp naming no known product is refused, never written."""
    with pytest.raises(AssertionError, match="not one of"):
        write_dcp_manifest(results=[_result(degrees=[1, 2, 3], seed=3)], stems=[""],
                           completed_units=[("major", 1, 3)], pairs_collected=1,
                           path=tmp_path / "m.yaml", subject_source={"product": "guessed"})


def check_a_composed_row_writes_its_gesture(tmp_path: Path) -> None:
    """A composed subject's recipe is written on its row as a YAML string that reads back verbatim
    (parentheses, commas, slashes and all); a row whose subject was not composed here (a layered
    triple), which has none, writes no gesture key."""
    recipe = "arpeggio(0, 2, 4)+seq(x2)+arpeggio+hold(1/4)+close(1/4)"
    composed: DcpSubjectResult = _result(degrees=[1, 3, 5], seed=1)
    composed = dataclasses.replace(composed, pair=dataclasses.replace(composed.pair, gesture=recipe))
    bare: DcpSubjectResult = _result(degrees=[1, 2, 3], seed=2)
    path: Path = tmp_path / "m.yaml"
    write_dcp_manifest(results=[composed, bare], stems=["", ""],
                       completed_units=[("major", 1, 1), ("major", 1, 2)], pairs_collected=2,
                       path=path, subject_source=_STAMP)
    rows: list[dict] = yaml.safe_load(path.read_text(encoding="ascii"))["subjects"]
    assert rows[0]["gesture"] == recipe
    assert "gesture" not in rows[1]


def check_the_header_stamps_the_quality_first_order_and_every_row_its_faults(tmp_path: Path) -> None:
    """The header names the order ('order: quality_first'), each ledger fault's bound, the fault-free subjects in
    all and per head class over ALL survivors, and the listed span's rows per class; every row stores its subject's
    faults. Two survivors, the listing capped at one: a fault-free arpeggio line [0, 2, 4, 3, 5] and a scale line
    [0, 1, 2] that never leaves a third."""
    clean: DcpSubjectResult = _result(degrees=[1, 3, 5, 4, 6], seed=1)
    narrow: DcpSubjectResult = _result(degrees=[1, 2, 3], seed=2)
    path: Path = tmp_path / "m.yaml"
    write_dcp_manifest(results=[clean, narrow], stems=["", ""],
                       completed_units=[("major", 1, 1), ("major", 1, 2)], pairs_collected=2,
                       path=path, list_limit=1, subject_source=_STAMP)
    manifest: dict = yaml.safe_load(path.read_text(encoding="ascii"))
    none: dict[str, int] = {"scale": 0, "neighbour": 0, "hammer": 0, "arpeggio": 0, "resolved_leap": 0,
                            "octave_frame": 0}
    assert manifest["order"] == "quality_first"
    assert manifest["fault_ledger"] == {"restruck": "1", "within_a_third": "2", "one_pitch_half": "1/2",
                                        "sequenced_thrice": "2"}
    assert manifest["fault_free_subjects"] == 1
    assert manifest["fault_free_by_class"] == dict(none, arpeggio=1)
    assert manifest["listed_by_class"] == dict(none, arpeggio=1)
    assert [row["faults"] for row in manifest["subjects"]] == [[]]
    text: str = path.read_text(encoding="ascii")
    assert "SUBJECT QUALITY FIRST" in text and "Rows group by intricacy RUNG" not in text, text


def check_a_faulted_row_stores_the_faults_it_carries(tmp_path: Path) -> None:
    """MUST-REJECT a silent row: a subject that never leaves a third is written with that fault, never with []."""
    path: Path = tmp_path / "m.yaml"
    write_dcp_manifest(results=[_result(degrees=[1, 2, 3], seed=2)], stems=[""],
                       completed_units=[("major", 1, 2)], pairs_collected=1, path=path, subject_source=_STAMP)
    manifest: dict = yaml.safe_load(path.read_text(encoding="ascii"))
    assert manifest["subjects"][0]["faults"] == ["within_a_third"]
    assert manifest["fault_free_subjects"] == 0


def check_an_imported_tree_claims_no_quality_first_order(tmp_path: Path) -> None:
    """MUST-REJECT a false stamp: an imported tree lists its rows newest import first, each import's
    countersubjects by capability (subject_dcp_import_write), so its header states that order and carries no
    'order: quality_first' stamp -- while every row still stores its subject's faults."""
    path: Path = tmp_path / "m.yaml"
    write_dcp_manifest(results=[_result(degrees=[1, 2, 3], seed=2)], stems=["import_mine_00"], completed_units=[],
                       pairs_collected=1, path=path, subject_source={"product": "imported", "source": "mine"},
                       include_prizes=False)
    manifest: dict = yaml.safe_load(path.read_text(encoding="ascii"))
    assert "order" not in manifest and "fault_free_subjects" not in manifest, manifest
    assert manifest["subjects"][0]["faults"] == ["within_a_third"]
    assert "not the library's quality-first order" in path.read_text(encoding="ascii")

