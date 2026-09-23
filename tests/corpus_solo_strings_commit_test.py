"""The commit tool that writes the committed BWV 1001-1012 sources (`tools/corpus/solo_strings_commit.py`).

violin_prelude.md S5 (operator rulings 2026-09-23). Must-reject fixtures, each on synthetic notes so
they need no external data:

(a) a repair whose original notes do not match the source       -> refused;
(b) a fold whose passes differ                                   -> refused;
(c) an ornament reduction that changes a written principal note  -> refused;
(d) the unfold of a folded movement reproduces the played source note for note (gates and
    velocities too) -- on synthetic notes, and on the committed 1001/4 against its E: source
    (skipped, naming the path, when the operator's drive is absent);

plus the table's own refusals, and the committed data in the repository: every file has the
manifest's sha and one stream, 1006/1 is 138 full bars with bar 128's eighth semiquaver A5, 1001/1
bar 21 is the NBA's dotted 16th + 64th-note triplet, and the manifest stamps its two tables as git
stores them (an LF and a CRLF checkout of a table give one digest; one changed byte does not).
"""
from __future__ import annotations

import dataclasses
import hashlib
import os
import sys
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from corpus.tools.canonical.canonical_inputs import text_digest_of

_REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_REPO / "tools" / "corpus"))
from solo_strings_audit_midi import SourceNote, locate, read_midi  # noqa: E402
from solo_strings_commit_bars import committed_grid  # noqa: E402
from solo_strings_commit_fold import fold, unfold  # noqa: E402
from solo_strings_commit_merge import merge_streams  # noqa: E402
from solo_strings_commit_meta import conductor  # noqa: E402
from solo_strings_commit_movement import played_source  # noqa: E402
from solo_strings_commit_ops import parse_ops  # noqa: E402
from solo_strings_commit_ornament import reduce_ornaments, verify_marks  # noqa: E402
from solo_strings_commit_repair import apply_repairs  # noqa: E402
from solo_strings_commit_table import Section, load_commit_table  # noqa: E402

_FOLDER = _REPO / "corpus" / "sources" / "bach"
_TABLE = _REPO / "tools" / "corpus" / "solo_strings_commit.yaml"
_PPQ = 480
_STEP = _PPQ // 4                         # a semiquaver


def _n(onset: int, pitch: int, *, gate: int = _STEP, velocity: int = 100, stream: tuple[int, int] = (1, 0)) -> SourceNote:
    return SourceNote(onset=onset, release=onset + gate, pitch=pitch, velocity=velocity, stream=stream)


def _op(**fields: object) -> dict:
    return parse_ops([{"id": "R1", "evidence": "fixture"} | fields], "fixture")[0]


def _section_notes(pitches: list[int], start: int) -> list[SourceNote]:
    return [_n(start + i * _STEP, p) for i, p in enumerate(pitches)]


# ---- (a) a repair whose original notes do not match the source is refused ---------------------------

def check_rejects_a_repair_whose_original_note_is_not_in_the_source() -> None:
    notes = [_n(0, 64), _n(_STEP, 66)]
    with pytest.raises(AssertionError, match="does not describe this source"):
        apply_repairs(notes, (_op(op="replace_pitch", stream=[1, 0], tick=_STEP, **{"from": 65, "to": 67}),))


def check_rejects_a_repair_named_on_the_wrong_stream() -> None:
    notes = [_n(0, 64, stream=(2, 1))]
    with pytest.raises(AssertionError, match="does not describe this source"):
        apply_repairs(notes, (_op(op="delete_note", stream=[1, 0], tick=0, pitch=64),))


def check_rejects_a_span_deletion_whose_count_does_not_match() -> None:
    notes = [_n(i * _STEP, 60, stream=(5, 4)) for i in range(4)]
    with pytest.raises(AssertionError, match="holds 4 notes"):
        apply_repairs(notes, (_op(op="delete_span", stream=[5, 4], span=[0, 10 * _STEP], count=5),))


def check_rejects_a_retime_whose_release_does_not_match() -> None:
    notes = [_n(0, 64)]
    with pytest.raises(AssertionError, match="releases at"):
        apply_repairs(notes, (_op(op="retime", stream=[1, 0], pitch=64, **{"from": [0, 999], "to": [0, 60]}),))


def check_applies_a_matching_repair_and_records_it() -> None:
    notes = [_n(0, 64), _n(_STEP, 66)]
    repaired, records = apply_repairs(notes, (_op(op="replace_pitch", stream=[1, 0], tick=_STEP, **{"from": 66, "to": 67}),))
    assert [n.pitch for n in repaired] == [64, 67] and records[0]["removed"] == records[0]["added"] == 1


# ---- (b) a fold whose passes differ is refused ------------------------------------------------------

def check_rejects_a_fold_whose_passes_differ() -> None:
    lag = 8 * _STEP
    one = _section_notes([60, 62, 64, 65, 67, 69, 71, 72], 0)
    two = _section_notes([60, 62, 64, 65, 67, 69, 71, 74], lag)       # the last note differs: a volta
    merged, _ = merge_streams(one + two)
    with pytest.raises(AssertionError, match="not the same text"):
        fold(merged, (Section("A", 0, lag),))


def check_rejects_fold_sections_that_overlap(tmp_path: Path) -> None:
    table = yaml.safe_load(_TABLE.read_text(encoding="utf-8"))
    row = next(m for m in table["movements"] if m["fold"]["state"] == "folded" and len(m["fold"]["sections"]) == 2)
    first = row["fold"]["sections"][0]
    row["fold"]["sections"][1]["start"] = first["start"] + 2 * first["lag"] - 1
    table["movements"] = [row]
    path = tmp_path / "table.yaml"
    path.write_text(yaml.safe_dump(table), encoding="utf-8")
    with pytest.raises(AssertionError, match="must not overlap"):
        load_commit_table(str(path))


# ---- (c) an ornament reduction that changes a written principal note is refused ---------------------

def _trill() -> list[SourceNote]:
    """E5 trilled from above: F5 E5 F5 E5 F5 E5 as demisemiquavers, then G5."""
    return [_n(i * 60, 77 - i % 2, gate=60) for i in range(6)] + [_n(360, 79)]


def check_rejects_an_ornament_reduction_that_changes_the_written_principal_note() -> None:
    op = _op(op="reduce_ornament", stream=[1, 0], span=[0, 360], written=[[0, 360, 75]])     # D#5: not played
    with pytest.raises(AssertionError, match="never change a written principal note"):
        reduce_ornaments(_trill(), (op,))


def check_rejects_a_reduction_that_would_delete_music_beyond_the_ornament() -> None:
    notes = _trill() + [_n(120, 60)]                                                          # a C4 inside the span
    op = _op(op="reduce_ornament", stream=[1, 0], span=[0, 360], written=[[0, 360, 76]])
    with pytest.raises(AssertionError, match="not an ornament"):
        reduce_ornaments(notes, (op,))


def check_reduces_a_played_trill_to_its_written_note() -> None:
    op = _op(op="reduce_ornament", stream=[1, 0], span=[0, 360], written=[[0, 360, 76]])
    notes, records = reduce_ornaments(_trill(), (op,))
    assert sorted((n.onset, n.release, n.pitch) for n in notes) == [(0, 360, 76), (360, 480, 79)]
    assert len(records[0]["played"]) == 6


def check_rejects_a_mark_over_a_note_the_source_does_not_hold() -> None:
    marks = parse_ops([{"id": "M1", "op": "mark", "tick": 0, "pitch": 70, "kind": "trill", "evidence": "fixture"}], "f")
    with pytest.raises(AssertionError, match="does not hold"):
        verify_marks(_trill(), marks)


# ---- (d) the unfold of a folded movement reproduces the played source note for note ------------------

def check_unfold_reproduces_the_played_source_with_its_performance() -> None:
    lag = 8 * _STEP
    upbeat = [_n(0, 55)]
    a = _section_notes([60, 62, 64, 65, 67, 69, 71, 72], _STEP)
    a2 = [dataclasses.replace(n, onset=n.onset + lag, release=n.release + lag) for n in a]
    a2[3] = dataclasses.replace(a2[3], velocity=70)                            # an echo: performance
    a2[7] = dataclasses.replace(a2[7], release=a2[7].release + _STEP)          # a longer gate
    tail = _section_notes([60, 55, 48], _STEP + 2 * lag)
    played, _ = merge_streams(upbeat + a + a2 + tail)
    folded, records = fold(played, (Section("A", _STEP, lag),))
    assert len(folded) == len(played) - 8 and len(records[0]["pass2_performance"]) == 2
    assert unfold(folded, records) == played


def check_unfold_of_committed_1001_4_reproduces_its_e_source() -> None:
    header, plans = load_commit_table(str(_TABLE))
    plan = next(p for p in plans if (p.number, p.ordinal) == ("1001", 4))
    if not os.path.isfile(plan.source["path"]):
        pytest.skip(f"{plan.source['path']} is not on this machine")
    row = _manifest_rows()[plan.file]
    committed = read_midi((_FOLDER / plan.file).read_bytes())
    data, _ = played_source(plan, {})
    played, _ = merge_streams(list(read_midi(data).notes))
    assert unfold(committed.notes, row["fold"]["sections"]) == played
    assert len(committed.notes) * 2 == len(played)


# ---- the table and the committed data ------------------------------------------------------------------

def check_the_table_refuses_a_file_that_names_another_movement(tmp_path: Path) -> None:
    table = yaml.safe_load(_TABLE.read_text(encoding="utf-8"))
    table["movements"] = [table["movements"][0] | {"file": "bwv1001_02.mid"}]
    path = tmp_path / "table.yaml"
    path.write_text(yaml.safe_dump(table), encoding="utf-8")
    with pytest.raises(AssertionError, match="must read bwv1001_01.mid"):
        load_commit_table(str(path))


def check_the_table_refuses_a_file_with_a_path_component(tmp_path: Path) -> None:
    table = yaml.safe_load(_TABLE.read_text(encoding="utf-8"))
    table["movements"] = [table["movements"][0] | {"file": "../bwv1001_01.mid"}]
    path = tmp_path / "table.yaml"
    path.write_text(yaml.safe_dump(table), encoding="utf-8")
    with pytest.raises(AssertionError, match="bare file name"):
        load_commit_table(str(path))


def check_a_metre_that_would_re_bar_the_music_is_refused() -> None:
    data = (_FOLDER / "bwv1006_01.mid").read_bytes()          # 3/4
    with pytest.raises(AssertionError, match="never re-bars"):
        conductor(data, (2, 2), (), 0)


def _manifest_rows() -> dict[str, dict]:
    doc = yaml.safe_load((_FOLDER / "_manifest.yaml").read_text(encoding="utf-8"))
    return {r["committed"]["file"]: r for r in doc["movements"]}


def check_every_committed_file_has_its_manifest_sha_and_one_stream() -> None:
    rows = _manifest_rows()
    _, plans = load_commit_table(str(_TABLE))
    assert set(rows) == {p.file for p in plans} and len(rows) == 73
    assert {f.name for f in _FOLDER.glob("*.mid")} == set(rows)
    for name, row in rows.items():
        data = (_FOLDER / name).read_bytes()
        assert hashlib.sha256(data).hexdigest() == row["committed"]["sha256"], name
        assert {n.stream for n in read_midi(data).notes} == {(1, 0)}, name


def check_accepts_committed_1006_1() -> None:
    """MUST-ACCEPT: 138 full bars opening on a quaver rest, and bar 128's eighth semiquaver is A5."""
    data = (_FOLDER / "bwv1006_01.mid").read_bytes()
    source = read_midi(data)
    events, _ = conductor(data, (3, 4), (), 0)
    grid = committed_grid(source.ppq, events)
    assert locate(grid, source.notes[0].onset) == (1, Fraction(1, 2))
    assert locate(grid, source.notes[-1].onset)[0] == 138
    at_seven_quarters = [n.pitch for n in source.notes if locate(grid, n.onset) == (128, Fraction(7, 4))]
    assert at_seven_quarters == [81]


def check_committed_1001_1_bar_21_is_the_nba_triplet() -> None:
    """MUST-ACCEPT (operator ruling 2026-09-23: P1 does not govern a printed triplet): beat 2 of bar 21
    is Bb5 as a dotted 16th, then A5 G5 F#5 as a 64th triplet at 11/8, 17/12, 35/24, then G5 at 3/2 --
    not the MIDI's straight 64ths at 21/16, 11/8, 23/16."""
    data = (_FOLDER / "bwv1001_01.mid").read_bytes()
    source = read_midi(data)
    events, _ = conductor(data, (4, 4), (), 0)
    grid = committed_grid(source.ppq, events)
    line = sorted((locate(grid, n.onset)[1], n.pitch) for n in source.notes
                  if locate(grid, n.onset)[0] == 21 and 1 <= locate(grid, n.onset)[1] < 2 and n.pitch >= 78)
    assert line == [(Fraction(1), 82), (Fraction(11, 8), 81), (Fraction(17, 12), 79), (Fraction(35, 24), 78),
                    (Fraction(3, 2), 79)]


def check_the_manifest_stamps_its_tables_as_git_stores_them(tmp_path: Path) -> None:
    """Chaz B1: the commit and split tables are hashed as git stores text (CRLF read as LF), so a re-run in
    a checkout where git wrote them CRLF writes the same manifest. An LF and a CRLF copy of the commit table
    stamp alike; one changed byte does not."""
    doc = yaml.safe_load((_FOLDER / "_manifest.yaml").read_text(encoding="utf-8"))
    split = _REPO / doc["cello"]["split_table"]
    assert doc["commit_table"]["sha256"] == text_digest_of(str(_TABLE))
    assert doc["cello"]["split_table_sha256"] == text_digest_of(str(split))
    lf = _TABLE.read_bytes().replace(b"\r\n", b"\n")
    crlf = tmp_path / "crlf.yaml"
    crlf.write_bytes(lf.replace(b"\n", b"\r\n"))
    assert text_digest_of(str(crlf)) == doc["commit_table"]["sha256"]
    crlf.write_bytes(lf.replace(b"\n", b"\r\n").replace(b"version: 1", b"version: 2", 1))   # reject
    assert text_digest_of(str(crlf)) != doc["commit_table"]["sha256"]


def check_rejects_a_source_whose_sha_has_changed(tmp_path: Path) -> None:
    """A played source that is no longer the file the table was written against is refused."""
    copy = tmp_path / "Sonata No.1 - 1.Adagio.mid"
    copy.write_bytes((_FOLDER / "bwv1001_01.mid").read_bytes())        # bytes other than the table's source
    table = yaml.safe_load(_TABLE.read_text(encoding="utf-8"))
    table["movements"] = [table["movements"][0]]
    table["movements"][0]["source"]["path"] = str(copy)
    path = tmp_path / "table.yaml"
    path.write_text(yaml.safe_dump(table), encoding="utf-8")
    _, plans = load_commit_table(str(path))
    with pytest.raises(AssertionError, match="the table says"):
        played_source(plans[0], {})
