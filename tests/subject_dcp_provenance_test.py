"""The provenance stamps (subject_dcp_provenance): which composer built a DCP sweep's rows.

The stamp is read from the brief the sweep's units resolve (the class-quota archetype, the rhythm
table and the head-rhythm policy), round-trips through the manifest header, reads
`product: unrecorded` on a manifest that predates it, and refuses a malformed one -- and a sweep of
the retired joint product. A row's gesture is written only for a composed subject, and a subject that
rests is refused by the row writer (the row format carries no sounding lengths). Every row stores its
subject's listener faults. The library stamp (addendum A10) names the library composer's construction and the
REQUIRED re-strike cap, the one key that is a count -- a bare non-negative int, never a string, a bool or a
float -- and a layering refuses a 2-voice frame not swept under its own cap.
"""
import dataclasses
from fractions import Fraction

import pytest
import yaml

from common.testing.dto_builders import a_pair
from subject_generator.subject_dcp_brief import build_search_brief
from common.constants import LIBRARY_LINE_RESTRIKE_MAX
from subject_generator.subject_dcp_provenance import (
    assert_swept_at,
    emit_gesture,
    emit_row_provenance,
    emit_subject_source,
    read_subject_source,
    sweep_subject_source,
)


def _brief():
    return build_search_brief(mode="major", seed=0, length_bars=1, metre=(4, 4),
                              harmonic_rhythm="bar")


# The library composer's construction keys every library sweep stamps (addendum A10).
_LIBRARY: dict[str, str] = {"head_source": "voice_faithful", "spin": "operator_chain", "laying": "metric_grid",
                            "unit_stream": "key_degree_seed", "endings": "bach_full"}


def check_a_sweep_stamps_its_class_quota_rhythm_table_composer_and_cap() -> None:
    """An invertible sweep also records that its solved countersubjects price the metric class (M3c.2) and then
    shadowing (law_shadow, 2026-10-03)."""
    assert sweep_subject_source(brief=_brief(), restrike_max=LIBRARY_LINE_RESTRIKE_MAX) == {
        "product": "complex", "archetype": "mixed", "rhythm_source": "inventions",
        "head_rhythms": "corpus", **_LIBRARY, "restrike_max": LIBRARY_LINE_RESTRIKE_MAX,
        "class_price": "lexicographic", "shadow_price": "lexicographic"}


def check_the_cap_is_required_and_recorded_as_given() -> None:
    """L031: no default -- a sweep that names no cap cannot be stamped; 0 (no re-strike at all) is a cap."""
    with pytest.raises(TypeError):
        sweep_subject_source(brief=_brief())
    assert sweep_subject_source(brief=_brief(), restrike_max=0)["restrike_max"] == 0


@pytest.mark.parametrize("bad", ["1", -1, True, 1.0, None], ids=["string", "negative", "bool", "float", "none"])
def check_a_cap_that_is_not_a_non_negative_int_is_refused(bad: object) -> None:
    """MUST-REJECT, at the writer and on read: the stamp's restrike_max is a bare non-negative int."""
    with pytest.raises(AssertionError, match="restrike_max a non-negative int"):
        sweep_subject_source(brief=_brief(), restrike_max=bad)
    with pytest.raises(AssertionError, match="restrike_max a non-negative int"):
        read_subject_source({"subject_source": {"product": "complex", "restrike_max": bad}})


def check_only_the_cap_may_be_a_count() -> None:
    """MUST-REJECT: every other key stays a plain word -- an int anywhere else is refused."""
    for bad in ({"product": "complex", "head_source": 1}, {"product": "complex", "archetype": 0}):
        with pytest.raises(AssertionError, match="plain-word strings"):
            read_subject_source({"subject_source": bad})


def check_a_line_sweep_stamps_its_constructed_countersubject() -> None:
    """A LINE frame's header says its countersubjects are constructed (sg_engaging_subjects_solution.md 4.7) and
    carries no class price (its countersubjects are not solved); the invertible frame's stamp above has no
    `countersubject` key."""
    line_brief = build_search_brief(mode="major", seed=0, length_bars=1, metre=(4, 4), harmonic_rhythm="bar",
                                    invertible=False)
    assert sweep_subject_source(brief=line_brief, restrike_max=LIBRARY_LINE_RESTRIKE_MAX) == {
        "product": "complex", "archetype": "mixed", "rhythm_source": "inventions", "head_rhythms": "corpus",
        **_LIBRARY, "restrike_max": LIBRARY_LINE_RESTRIKE_MAX, "countersubject": "constructed"}


def check_the_header_stamp_round_trips_through_yaml() -> None:
    stamp: dict[str, str] = {"product": "complex", "archetype": "mixed",
                             "rhythm_source": "inventions"}
    lines: list[str] = []
    emit_subject_source(lines=lines, source=stamp)
    assert read_subject_source(yaml.safe_load(lines[0])) == stamp


def check_the_library_stamp_round_trips_with_its_cap_a_bare_int() -> None:
    """The flow-mapping header reads back through YAML as the same stamp, restrike_max an int (never '1')."""
    stamp = sweep_subject_source(brief=_brief(), restrike_max=LIBRARY_LINE_RESTRIKE_MAX)
    lines: list[str] = []
    emit_subject_source(lines=lines, source=stamp)
    back = read_subject_source(yaml.safe_load(lines[0]))
    assert back == stamp and type(back["restrike_max"]) is int
    assert list(back) == list(stamp)


def check_a_layering_admits_only_a_frame_swept_under_its_own_cap() -> None:
    """MUST-PASS the frame swept at the layering's cap; MUST-REJECT one with none recorded (an unrecorded or
    pre-cap stamp), another value, or a bool standing for it -- each naming the 2-voice re-sweep."""
    frame = "4-4_1bar_bar_2v"
    assert_swept_at(source={"product": "complex", "restrike_max": 1}, restrike_max=1, frame=frame)
    for source in ({"product": "unrecorded"}, {"product": "complex"}, {"product": "complex", "restrike_max": 2},
                   {"product": "complex", "restrike_max": True}):
        with pytest.raises(AssertionError, match=f"Re-sweep the 2-voice frame '{frame}'"):
            assert_swept_at(source=source, restrike_max=1, frame=frame)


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


def check_every_row_stores_its_subjects_faults() -> None:
    """A row's provenance ends in `faults:`, the listener-fault ledger's ids for its subject line (subject_faults),
    read back by YAML as a list: [] for a fault-free subject, and the operator's '4 hammers' line stores the fault
    he named. The gesture stays on its own line, before it."""
    recipe = "scale(0, 1, 2)+close(1/4)"
    clean = dataclasses.replace(a_pair(), gesture=recipe, subject_pitch_levels=[0, 1, 2, 4, 3, 1, -1],
                                subject_alteration=None)
    lines: list[str] = []
    emit_row_provenance(lines=lines, pair=clean)
    assert yaml.safe_load("\n".join(line.strip() for line in lines)) == {"gesture": recipe, "faults": []}
    hammers = dataclasses.replace(a_pair(), subject_pitch_levels=[0, 0, 4, 4, -2, -2, 2, 2, 2, 0],
                                  subject_alteration=None)
    lines = []
    emit_row_provenance(lines=lines, pair=hammers)
    assert lines == ["    faults: [restruck]"], lines
