"""The provenance stamps (subject_dcp_provenance): which composer built a DCP sweep's rows.

The stamp is read from the sweep's RESOLVED state (the product and head-source modes the workers
inherit, the brief's class-quota archetype and rhythm table), round-trips through the manifest header,
reads `product: unrecorded` on a manifest that predates it, and refuses a malformed one. A row's
gesture is written only for a composed subject, and a subject that rests is refused by the row writer
(the row format carries no sounding lengths).
"""
import dataclasses
from fractions import Fraction

import pytest
import yaml

import counterpoint.head_gesture as head_gesture
import subject_generator.subject_dcp_bridge as bridge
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


def check_a_joint_sweep_stamps_its_head_source(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(bridge._PRODUCT_ENV, "joint")
    monkeypatch.setenv(head_gesture._ENV, "gesture")
    assert sweep_subject_source(brief=_brief()) == {"product": "joint", "head_source": "gesture"}


def check_a_complex_sweep_stamps_its_class_quota_and_rhythm_table(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(bridge._PRODUCT_ENV, "complex")
    assert sweep_subject_source(brief=_brief()) == {
        "product": "complex", "archetype": "mixed", "rhythm_source": "inventions",
        "head_rhythms": "corpus"}


def check_a_line_sweep_stamps_its_constructed_countersubject(monkeypatch: pytest.MonkeyPatch) -> None:
    """A LINE frame's header says its countersubjects are constructed (sg_engaging_subjects_solution.md 4.7); the
    invertible frame's complex stamp above carries no such key."""
    monkeypatch.setenv(bridge._PRODUCT_ENV, "complex")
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
    for bad in ({"product": "guessed"}, {"product": "joint", "head_source": "a: b"}, "joint",
                {"product": 3}):
        with pytest.raises(AssertionError):
            read_subject_source({"subject_source": bad})


def check_a_joint_row_writes_no_gesture() -> None:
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
