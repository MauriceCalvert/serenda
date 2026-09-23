"""The close's line-source rows (prelude_voices.md S4.9, S10 C15): which walk draws a close of N lines, and
the two flags its consumers read.

The shipped rows are HEAD's branches as data: two lines take the landing frame (a shared seat, the
body-floor walk), three and four the actuator voices (per-line seats, no floor). The YAML and the code
registry agree in both directions, and the draw, `final_drawable` and the floor walk go through the row.
Must-rejects (E007): a missing or gapped count, an unknown key, an unknown row id, a count under 2, a flag
outside its enum, a duplicate key, and a request for a line count no row is given for.
"""
from collections.abc import Callable
from fractions import Fraction

import pytest
import yaml

from cadence import cadence_line_sources as ls
from cadence.cadence_retrieval import draw_outer_frame, draw_retrieved_final
from cadence.cadence_retrieval_voices import draw_voices
from common.artefact_gates import unique_yaml
from common.constants import CADENCE_LINE_SOURCES_PATH
from common.domain import RetrievedFinal

_SIXTEENTH = Fraction(1, 16)
_GOOD = {"rows": {"landing_frame": {"seat": "shared", "floor_walk": True},
                  "actuator_voices": {"seat": "per_line", "floor_walk": False}},
         "by_line_count": {2: "landing_frame", 3: "actuator_voices", 4: "actuator_voices"}}


def _raw(**changes: object) -> dict:
    raw = yaml.safe_load(yaml.safe_dump(_GOOD))
    raw.update(changes)
    return raw


def check_the_shipped_rows_are_heads_branches() -> None:
    """Shared seat and the floor walk for the frame ONLY -- the two flags HEAD's `voice_count == 2` branches read."""
    frame = ls.LineSource(row=ls.ROW_LANDING_FRAME, seat=ls.SEAT_SHARED, floor_walk=True)
    voices = ls.LineSource(row=ls.ROW_ACTUATOR_VOICES, seat=ls.SEAT_PER_LINE, floor_walk=False)
    assert {n: ls.line_source(voice_count=n) for n in ls.line_counts()} == {2: frame, 3: voices, 4: voices}
    assert ls.parse_line_sources(raw=_raw(), source="good") == {2: frame, 3: voices, 4: voices}


def check_the_yaml_and_the_registry_agree_both_ways() -> None:
    """A row the registry has no walk for, and a walk the file names no row for, are both refused."""
    extra = _raw()
    extra["rows"]["choir"] = {"seat": "per_line", "floor_walk": False}
    with pytest.raises(AssertionError, match="the registry's walks"):
        ls.parse_line_sources(raw=extra, source="extra row")
    missing = _raw()
    del missing["rows"]["actuator_voices"]
    missing["by_line_count"] = {2: "landing_frame"}
    with pytest.raises(AssertionError, match="the registry's walks"):
        ls.parse_line_sources(raw=missing, source="missing row")


@pytest.mark.parametrize("mutate, match", [
    (lambda r: r.update(by_line_count={2: "landing_frame", 4: "actuator_voices"}), "without a gap"),
    (lambda r: r.update(by_line_count={3: "actuator_voices", 4: "actuator_voices"}), "without a gap"),
    (lambda r: r.update(by_line_count={1: "landing_frame", 2: "landing_frame"}), "without a gap"),
    (lambda r: r.update(by_line_count={2: "landing_frame", 3: "choir"}), "not in rows"),
    (lambda r: r.update(by_line_count={2: "landing_frame", 3: ["actuator_voices"]}), "not in rows"),
    (lambda r: r.update(by_line_count={}), "without a gap"),
    (lambda r: r.update(by_line_count={2: "landing_frame", 3: "landing_frame"}), "cannot yield"),
    (lambda r: r.update(by_line_count={2: "actuator_voices"}), "cannot yield"),
    (lambda r: r.update(by_line_count={"two": "landing_frame"}), "integer line counts"),
    (lambda r: r.update(extra=1), "keys"),
    (lambda r: r["rows"]["landing_frame"].update(hold=True), "keys"),
    (lambda r: r["rows"]["landing_frame"].update(seat="both"), "is not one of"),
    (lambda r: r["rows"]["actuator_voices"].update(floor_walk="no"), "true or false"),
], ids=["gap at 3", "no 2", "count under 2", "unknown row id", "a list for a row id", "no counts",
        "three-line landing frame", "two-line actuator voices", "non-integer count", "unknown key",
        "unknown row key", "seat outside its enum", "floor_walk not a bool"])
def check_a_malformed_file_is_refused(mutate: Callable[[dict], None], match: str) -> None:
    raw = _raw()
    mutate(raw)
    with pytest.raises(AssertionError, match=match):
        ls.parse_line_sources(raw=raw, source="bad")


def check_a_duplicate_key_is_refused() -> None:
    """PyYAML keeps the LAST of a repeated key silently: the file's gate refuses it, naming the line."""
    text = CADENCE_LINE_SOURCES_PATH.read_text(encoding="utf-8").replace(
        "  4: actuator_voices", "  4: actuator_voices\n  3: landing_frame")
    duplicate_line = text.splitlines().index("  3: landing_frame") + 1
    with pytest.raises(AssertionError, match=rf"dup line {duplicate_line}: duplicate key 3"):
        unique_yaml(text=text, source="dup")
    assert unique_yaml(text=CADENCE_LINE_SOURCES_PATH.read_text(encoding="utf-8"), source="shipped") is not None


def check_a_merge_key_is_not_a_duplicate() -> None:
    """`<<: *anchor` is PyYAML's merge, not a key: the gate leaves it to PyYAML, and an explicit key overriding
    a merged one stands. A nested duplicate is still refused."""
    text = "base: &b {seat: shared, floor_walk: true}\nrow: {<<: *b, seat: per_line}\n"
    assert unique_yaml(text=text, source="merge") == {"base": {"seat": "shared", "floor_walk": True},
                                                      "row": {"seat": "per_line", "floor_walk": True}}
    with pytest.raises(AssertionError, match="nested line 3: duplicate key 'seat'"):
        unique_yaml(text="row:\n  seat: shared\n  seat: per_line\n", source="nested")


def check_a_count_no_row_is_given_for_is_refused_by_name() -> None:
    with pytest.raises(AssertionError, match="no close line-source row for 5 lines"):
        ls.line_source(voice_count=5)


@pytest.mark.parametrize("voice_count, walk", [(2, draw_outer_frame), (3, draw_voices), (4, draw_voices)])
def check_the_draw_goes_through_the_row(voice_count: int, walk: Callable[..., RetrievedFinal]) -> None:
    """`draw_retrieved_final` is the row's walk, draw for draw."""
    request = dict(mode="major", metre=(4, 4), subdivision=_SIXTEENTH, variant=3, tonic_pc=0,
                   compasses=((53, 89),) + ((29, 65),) * (voice_count - 1))
    extra = {} if walk is draw_outer_frame else {"voice_count": voice_count}
    assert draw_retrieved_final(voice_count=voice_count, **request) == walk(**request, **extra)
