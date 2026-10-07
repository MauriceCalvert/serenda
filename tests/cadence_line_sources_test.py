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
from cadence.cadence_line_walks import walk_finals
from cadence.cadence_retrieval import draw_outer_frame, draw_retrieved_final, outer_frame_finals, seatable_in
from cadence.cadence_retrieval_voices import draw_voices
from common.artefact_gates import unique_yaml
from common.constants import (CADENCE_LINE_SOURCES_PATH, CLOSE_ROW_ACTUATOR_VOICES, CLOSE_ROW_KEYBOARD_VOICES,
                              CLOSE_ROW_LANDING_FRAME, CLOSE_SEAT_PER_LINE, CLOSE_SEAT_SHARED)
from common.domain import RetrievedFinal

_SIXTEENTH = Fraction(1, 16)
_GOOD = {"rows": {"landing_frame": {"seat": "shared", "floor_walk": True},
                  "actuator_voices": {"seat": "per_line", "floor_walk": False},
                  "keyboard_voices": {"seat": "shared", "floor_walk": True}},
         "by_line_count": {2: "landing_frame", 3: "actuator_voices", 4: "actuator_voices"},
         "one_body_by_line_count": {3: "keyboard_voices", 4: "keyboard_voices"}}


def _raw(**changes: object) -> dict:
    raw = yaml.safe_load(yaml.safe_dump(_GOOD))
    raw.update(changes)
    return raw


def check_the_shipped_rows_are_heads_branches() -> None:
    """Shared seat and the floor walk for the frame ONLY -- the two flags HEAD's `voice_count == 2` branches read."""
    frame = ls.LineSource(row=CLOSE_ROW_LANDING_FRAME, seat=CLOSE_SEAT_SHARED, floor_walk=True)
    voices = ls.LineSource(row=CLOSE_ROW_ACTUATOR_VOICES, seat=CLOSE_SEAT_PER_LINE, floor_walk=False)
    assert {n: ls.line_source(voice_count=n, one_body=False) for n in ls.line_counts()} == {2: frame, 3: voices, 4: voices}
    keyboard = ls.LineSource(row=CLOSE_ROW_KEYBOARD_VOICES, seat=CLOSE_SEAT_SHARED, floor_walk=True)
    assert ls.parse_line_sources(raw=_raw(), source="good") == ({2: frame, 3: voices, 4: voices},
                                                                 {3: keyboard, 4: keyboard})


def check_a_one_body_close_keeps_bachs_spacing() -> None:
    """toccata.md S6g: a 3-4-line close ONE player's hands carry is the keyboard voices -- the same walk, seated as
    one body and floored like the frame; a two-line close keeps the frame either way."""
    keyboard = ls.LineSource(row=CLOSE_ROW_KEYBOARD_VOICES, seat=CLOSE_SEAT_SHARED, floor_walk=True)
    assert ls.line_source(voice_count=3, one_body=True) == keyboard == ls.line_source(voice_count=4, one_body=True)
    assert ls.line_source(voice_count=2, one_body=True) == ls.line_source(voice_count=2, one_body=False)


def check_the_yaml_and_the_registry_agree_both_ways() -> None:
    """A row id no walk is known for, and a known row the file leaves out, are both refused."""
    extra = _raw()
    extra["rows"]["choir"] = {"seat": "per_line", "floor_walk": False}
    with pytest.raises(AssertionError, match="the known close rows"):
        ls.parse_line_sources(raw=extra, source="extra row")
    missing = _raw()
    del missing["rows"]["actuator_voices"]
    missing["by_line_count"] = {2: "landing_frame"}
    missing["one_body_by_line_count"] = {}
    with pytest.raises(AssertionError, match="the known close rows"):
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
    (lambda r: r.update(one_body_by_line_count={5: "keyboard_voices"}), "one_body_by_line_count"),
    (lambda r: r.update(one_body_by_line_count={3: "landing_frame"}), "one_body_by_line_count"),
    (lambda r: r.update(one_body_by_line_count={}), "no line count reaches"),
    (lambda r: r["rows"]["landing_frame"].update(hold=True), "keys"),
    (lambda r: r["rows"]["landing_frame"].update(seat="both"), "is not one of"),
    (lambda r: r["rows"]["actuator_voices"].update(floor_walk="no"), "true or false"),
], ids=["gap at 3", "no 2", "count under 2", "unknown row id", "a list for a row id", "no counts",
        "three-line landing frame", "two-line actuator voices", "non-integer count", "unknown key",
        "a one-body count by_line_count lacks", "a one-body row that cannot yield", "keyboard voices unreached",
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
        ls.line_source(voice_count=5, one_body=False)


@pytest.mark.parametrize("voice_count, walk", [(2, draw_outer_frame), (3, draw_voices), (4, draw_voices)])
def check_the_draw_goes_through_the_row(voice_count: int, walk: Callable[..., RetrievedFinal]) -> None:
    """`draw_retrieved_final` is the row's walk, draw for draw."""
    request = dict(mode="major", metre=(4, 4), subdivision=_SIXTEENTH, variant=3, tonic_pc=0,
                   compasses=((53, 89),) + ((29, 65),) * (voice_count - 1))
    # Major 4/4's natives vary, so the row's draw reads the natives (`cadence_line_walks.widens`).
    extra = ({"authentic_frame": False} if walk is draw_outer_frame
             else {"voice_count": voice_count, "row": CLOSE_ROW_ACTUATOR_VOICES}) | {"widened": False}
    assert draw_retrieved_final(one_body=None, voice_count=voice_count, authentic_frame=False, **request) == walk(**request, **extra)


# ---- the final carries its row (S1.0 C16) ----------------------------------------------------------------------

_LINE = ((Fraction(0), Fraction(1, 4), 60),)


@pytest.mark.parametrize("lines, row, match", [
    (2, CLOSE_ROW_ACTUATOR_VOICES, "2 lines tagged 'actuator_voices'"),
    (3, CLOSE_ROW_LANDING_FRAME, "3 lines tagged 'landing_frame'"),
    (2, "choir", "not a close line-source row"),
], ids=["two lines as actuator voices", "three lines as a landing frame", "unknown row"])
def check_a_final_tagged_with_a_row_its_lines_cannot_come_from_is_refused(lines: int, row: str, match: str) -> None:
    with pytest.raises(AssertionError, match=match):
        RetrievedFinal(bwv="t", source_tonic_pc=0, bars=1, lines=(_LINE,) * lines, line_source=row)


@pytest.mark.parametrize("voice_count, one_body", [(2, False), (3, False), (4, False), (3, True), (4, True)])
def check_each_walk_stamps_its_own_row(voice_count: int, one_body: bool) -> None:
    source = ls.line_source(voice_count=voice_count, one_body=one_body)
    finals = list(walk_finals(source=source, mode="major", metre=(4, 4), subdivision=_SIXTEENTH, variant=0,
                              voice_count=voice_count, authentic_frame=False, widened=False))
    assert finals and {f.line_source for f in finals} == {source.row}
    assert ls.row_source(row=source.row) == source


def check_the_seat_reads_the_finals_row() -> None:
    """A landing frame moves as ONE body: a compass pair in which each line fits alone but no single shift fits
    both refuses it -- the frame's shared seat, read off its row, not off a line count at the call."""
    final = next(outer_frame_finals(mode="major", metre=(4, 4), subdivision=_SIXTEENTH, variant=0,
                                    authentic_frame=False, widened=False))
    top, bottom = final.lines[0], final.lines[-1]
    hi_lo, hi_hi = min(m for _o, _d, m in top), max(m for _o, _d, m in top)
    lo_lo, lo_hi = min(m for _o, _d, m in bottom), max(m for _o, _d, m in bottom)
    apart = ((hi_lo + 12, hi_hi + 12), (lo_lo, lo_hi))       # each line's own octave, one octave apart
    assert seatable_in(final=final, tonic_pc=final.source_tonic_pc, compasses=((hi_lo, hi_hi), (lo_lo, lo_hi)))
    assert not seatable_in(final=final, tonic_pc=final.source_tonic_pc, compasses=apart)


def check_actuator_voices_seat_line_by_line() -> None:
    """The per-line direction: an actuator-voices final whose lines each fit their own compass, but under no
    single shift together, IS seatable -- each line seats alone. A seat hard-coded to the shared convention
    refuses it."""
    final = next(walk_finals(source=ls.line_source(voice_count=3, one_body=False), mode="major", metre=(4, 4), subdivision=_SIXTEENTH,
                             variant=0, voice_count=3, authentic_frame=False, widened=False))
    spans = [(min(m for _o, _d, m in line), max(m for _o, _d, m in line)) for line in final.lines]
    apart = ((spans[0][0] + 12, spans[0][1] + 12),) + tuple(spans[1:])
    assert seatable_in(final=final, tonic_pc=final.source_tonic_pc, compasses=apart)
    frame = next(outer_frame_finals(mode="major", metre=(4, 4), subdivision=_SIXTEENTH, variant=0,
                                    authentic_frame=False, widened=False))
    frame_spans = [(min(m for _o, _d, m in line), max(m for _o, _d, m in line)) for line in frame.lines]
    assert not seatable_in(final=frame, tonic_pc=frame.source_tonic_pc,
                           compasses=((frame_spans[0][0] + 12, frame_spans[0][1] + 12), frame_spans[1]))


def check_keyboard_voices_seat_as_one_body() -> None:
    """toccata.md S6g, the must-reject: the SAME final, stamped as keyboard voices, is refused where its lines each
    fit their own compass but no single shift fits them together -- the shared seat read off its row."""
    walk = dict(mode="major", metre=(4, 4), subdivision=_SIXTEENTH, variant=0, voice_count=3, authentic_frame=False,
                widened=False)
    per_line = next(walk_finals(source=ls.line_source(voice_count=3, one_body=False), **walk))
    one_body = next(walk_finals(source=ls.line_source(voice_count=3, one_body=True), **walk))
    assert one_body.lines == per_line.lines and one_body.line_source == CLOSE_ROW_KEYBOARD_VOICES
    spans = [(min(m for _o, _d, m in line), max(m for _o, _d, m in line)) for line in one_body.lines]
    apart = ((spans[0][0] + 12, spans[0][1] + 12),) + tuple(spans[1:])
    assert seatable_in(final=per_line, tonic_pc=per_line.source_tonic_pc, compasses=apart)
    assert not seatable_in(final=one_body, tonic_pc=one_body.source_tonic_pc, compasses=apart)
    assert seatable_in(final=one_body, tonic_pc=one_body.source_tonic_pc, compasses=tuple(spans))


def check_a_declared_row_no_count_reaches_is_refused() -> None:
    raw = _raw()
    raw["by_line_count"] = {2: "landing_frame"}
    raw["one_body_by_line_count"] = {}
    with pytest.raises(AssertionError, match="no line count reaches row"):
        ls.parse_line_sources(raw=raw, source="unmapped row")


def check_a_row_no_file_gives_is_refused_by_id() -> None:
    with pytest.raises(AssertionError, match="no close line-source row 'choir'"):
        ls.row_source(row="choir")

