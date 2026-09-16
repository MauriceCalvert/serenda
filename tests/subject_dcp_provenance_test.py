"""The provenance stamps (subject_dcp_provenance): which composer built a DCP sweep's rows.

The stamp is read from the brief the sweep's units resolve (the class-quota archetype, the rhythm
table and the head-rhythm policy), round-trips through the manifest header, reads
`product: unrecorded` on a manifest that predates it, and refuses a malformed one -- and a sweep of
the retired joint product. A row's gesture is written only for a composed subject, and a subject that
rests is refused by the row writer (the row format carries no sounding lengths).
"""
import dataclasses
from fractions import Fraction

import pytest
import yaml

from common.testing.dto_builders import a_pair
from subject_generator.subject_dcp_brief import build_search_brief
from subject_generator.subject_dcp_provenance import (
    emit_gesture,
    emit_subject_source,
    read_subject_source,
    sweep_subject_source,
)


def _brief():
    return build_search_brief(mode="major", seed=0, length_bars=1, metre=(4, 4),
                              harmonic_rhythm="bar")


def check_a_sweep_stamps_its_class_quota_and_rhythm_table() -> None:
    assert sweep_subject_source(brief=_brief()) == {
        "product": "complex", "archetype": "mixed", "rhythm_source": "inventions",
        "head_rhythms": "corpus"}


def check_a_line_sweep_stamps_its_constructed_countersubject() -> None:
    """A LINE frame's header says its countersubjects are constructed (sg_engaging_subjects_solution.md 4.7); the
    invertible frame's stamp above carries no such key."""
    line_brief = build_search_brief(mode="major", seed=0, length_bars=1, metre=(4, 4), harmonic_rhythm="bar",
                                    invertible=False)
    assert sweep_subject_source(brief=line_brief) == {
        "product": "complex", "archetype": "mixed", "rhythm_source": "inventions", "head_rhythms": "corpus",
        "countersubject": "constructed"}


def check_the_header_stamp_round_trips_through_yaml() -> None:
    stamp: dict[str, str] = {"product": "complex", "archetype": "mixed",
                             "rhythm_source": "inventions"}
    lines: list[str] = []
    emit_subject_source(lines=lines, source=stamp)
    assert read_subject_source(yaml.safe_load(lines[0])) == stamp


def check_an_unstamped_manifest_reads_unrecorded() -> None:
    """A manifest written before the stamp records the absence; the product is never guessed."""
    assert read_subject_source({"frame": {"bars": 1}}) == {"product": "unrecorded"}


def check_a_malformed_stamp_is_refused() -> None:
    """FALSIFIABLE: an unknown product, a value that would break the flow mapping, a bare string and
    a non-string value are each refused."""
    for bad in ({"product": "guessed"}, {"product": "complex", "archetype": "a: b"}, "complex",
                {"product": 3}):
        with pytest.raises(AssertionError):
            read_subject_source({"subject_source": bad})


def check_a_retired_joint_stamp_is_refused_wherever_it_is_read() -> None:
    """FALSIFIABLE: the joint head-first product was retired (sg_engaging_subjects_solution.md 6, Session 4). A
    manifest a sweep of it wrote is refused on read, naming the retirement, and no header can be written with it --
    so neither a promotion nor a layered sweep carries the rejected path back into the library."""
    joint: dict[str, str] = {"product": "joint", "head_source": "enumerated"}
    with pytest.raises(AssertionError, match="retired"):
        read_subject_source({"subject_source": joint})
    with pytest.raises(AssertionError, match="retired"):
        emit_subject_source(lines=[], source=joint)


def check_a_row_without_a_composed_subject_writes_no_gesture() -> None:
    lines: list[str] = []
    emit_gesture(lines=lines, pair=a_pair())
    assert lines == []


def check_a_resting_subject_is_refused_by_the_row_writer() -> None:
    """FALSIFIABLE: a manifest row has no sounding lengths, so a subject that rests would be written
    legato -- refused instead."""
    q = Fraction(1, 4)
    pair = dataclasses.replace(a_pair(), gesture="scale(0, 1, 2)+close(1/4)",
                               subject_sounding=[q, q, Fraction(1, 8), q])
    with pytest.raises(AssertionError, match="sounding"):
        emit_gesture(lines=[], pair=pair)


def check_a_gesture_holding_a_quote_is_refused() -> None:
    with pytest.raises(AssertionError, match="single quote"):
        emit_gesture(lines=[], pair=dataclasses.replace(a_pair(), gesture="it's"))
