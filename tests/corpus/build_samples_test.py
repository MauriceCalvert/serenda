"""Falsifiable tests for build_samples (locks the .note format + the --db override).

The pure serialisation helpers moved to `tools.note_format` when build_samples hit the
M008 cap; they are still exercised from here, since what they guarantee is the format of
the file build_samples writes.
"""
import sqlite3
import sys
from fractions import Fraction
from pathlib import Path

import pytest

from corpus.tools.build_samples import _load_notes, build_composer
from corpus.tools.note_format import HEADER, data_lines, header_lines, pitch_name, safe_stem

# The argv validation lives in the CLI entry, which is a tools/ script -- outside the
# distribution on purpose (A010), so the suite puts that flat dir on the path itself.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "corpus"))

from build_samples_cli import main  # noqa: E402


def check_pitch_name_octave() -> None:
    assert pitch_name(60) == "C4"
    assert pitch_name(61) == "C#4"
    assert pitch_name(69) == "A4"


def check_safe_stem_sanitises_and_prefixes_id() -> None:
    s = safe_stem(42, r"E:\Music\Telemann\twv 40,118 - 1.Vivace.mid")
    assert s.startswith("42_"), s
    assert all(ch.isalnum() or ch == "_" for ch in s), s


def check_header_lines_order_and_format() -> None:
    row = {"sourceFile": "x.mid", "Notes": 2326, "Polyphony": 3, "InferPitch": "G",
           "InferMode": "major", "TimeNum": 4, "TimeDen": 4, "Tempo": 99,
           "Tracks": 2, "NumInstruments": 1, "Instruments": "Violin"}
    lines = header_lines(row)
    assert lines[0] == "## sourceFile x.mid", lines
    assert lines[1] == "## notes 2326", lines
    assert lines[2] == "## polyphony 3", lines
    assert lines[3] == "## inferpitch G", lines
    assert "## tracks 2" in lines, lines
    assert lines[-1] == "## instruments Violin", lines
    assert all(line.startswith("## ") for line in lines), lines


def check_data_lines_csv_shape() -> None:
    rows = [(0.0, 0.25, 7, 1, 1.0, 60), (1.5, 0.125, 7, 2, 3.0, 72)]
    out = data_lines(rows)
    assert out[0] == "0,60,0.25,7,,1,1,C4,", out[0]
    assert out[1] == "1.5,72,0.125,7,,2,3,C5,", out[1]
    assert len(HEADER.split(",")) == len(out[0].split(",")), "row width must match header"


def check_data_lines_writes_exact_times_exactly() -> None:
    # A canonical time is a Fraction: written in lowest terms, so Fraction(text) reads back the very value --
    # 1711/480 written ':g' was 3.56458, off the engine's tick grid.
    out = data_lines([(Fraction(3422, 960), Fraction(1, 3), 1, 4, 1.0, 63)])
    assert out[0].startswith("1711/480,63,1/3,1,"), out[0]
    assert Fraction(out[0].split(",")[0]) == Fraction(1711, 480)


def check_data_lines_refuses_a_time_of_another_type() -> None:
    # REJECT: an int (or a Decimal, a str) is neither an exact Fraction nor a legacy float.
    with pytest.raises(AssertionError, match="a Fraction or a float"):
        data_lines([(1, 0.25, 1, 1, 1.0, 60)])


def _fixture_conn() -> sqlite3.Connection:
    """Two pieces; notes inserted OUT of (rawOffset, -midi, rawDur) order so the
    query's ORDER BY is actually exercised. Only tNote+tTrack (what _load_notes reads)."""
    conn = sqlite3.connect(":memory:")
    conn.executescript(
        "CREATE TABLE tTrack (ID INTEGER PRIMARY KEY, piece INTEGER);"
        "CREATE TABLE tNote (track INTEGER, Offset REAL, Duration REAL, bar INTEGER,"
        " beat REAL, midiNote INTEGER, rawOffset INTEGER, rawDuration INTEGER);"
        "INSERT INTO tTrack (ID, piece) VALUES (10, 1), (11, 1), (20, 2);"
    )
    conn.executemany(
        "INSERT INTO tNote (track, Offset, Duration, bar, beat, midiNote, rawOffset, rawDuration)"
        " VALUES (?,?,?,?,?,?,?,?)",
        [
            (10, 0.0, 0.25, 1, 1.0, 60, 0, 240),    # p1 tie@0, lower pitch -> 2nd
            (11, 0.0, 0.25, 1, 1.0, 72, 0, 240),    # p1 tie@0, higher pitch -> 1st
            (10, 1.0, 0.25, 2, 1.0, 67, 960, 240),  # p1 4th (inserted before the 3rd)
            (10, 0.5, 0.25, 1, 3.0, 64, 480, 240),  # p1 3rd
            (20, 1.0, 0.5, 2, 1.0, 59, 960, 480),   # p2 2nd (inserted first)
            (20, 0.0, 0.5, 1, 1.0, 55, 0, 480),     # p2 1st
        ],
    )
    conn.commit()
    return conn


def check_load_notes_full_keeps_every_note_ordered() -> None:
    notes = _load_notes(_fixture_conn(), limit=None, piece_id=None)
    assert set(notes) == {1, 2}, notes
    assert len(notes[1]) == 4 and len(notes[2]) == 2, notes
    # tie at rawOffset 0 in piece 1 resolves by higher midi first (-midiNote)
    assert [midi for *_, midi in notes[1]] == [72, 60, 64, 67], notes[1]


def check_load_notes_limit_caps_per_piece() -> None:
    notes = _load_notes(_fixture_conn(), limit=2, piece_id=None)
    assert len(notes[1]) == 2 and len(notes[2]) == 2, notes
    assert [midi for *_, midi in notes[1]] == [72, 60], notes[1]


def check_load_notes_piece_filter_selects_one() -> None:
    notes = _load_notes(_fixture_conn(), limit=None, piece_id=2)
    assert set(notes) == {2}, notes
    assert [midi for *_, midi in notes[2]] == [55, 59], notes[2]


# -- --db: address a corpus by its own NAME (#0201), never by renaming it (#0200) --

def check_db_override_replaces_the_composer_filename(tmp_path) -> None:
    """--db must select the FILE while the composer still selects the output subdir.
    Rejects the old behaviour: without the override the miss would name telemann.db."""
    with pytest.raises(AssertionError) as e:
        build_composer(str(tmp_path), str(tmp_path), "telemann", 128, None, "other.db")
    msg = str(e.value)
    assert msg.endswith("other.db"), f"--db was ignored, resolved to: {msg}"


def check_without_db_override_the_composer_names_the_file(tmp_path) -> None:
    """The default path is unchanged -- <composer>.db when --db is not given."""
    with pytest.raises(AssertionError, match="telemann.db"):
        build_composer(str(tmp_path), str(tmp_path), "telemann", 128, None, None)


def check_db_requires_exactly_one_composer(monkeypatch, tmp_path) -> None:
    """REJECT: one DB cannot be several composers' source -- silently sampling one
    composer out of another's DB is the wrong-composer trap (#0201)."""
    monkeypatch.setattr("sys.argv", ["build_samples.py", "--db", "telemann.db",
                                     "--corpus", str(tmp_path), "handel", "telemann"])
    with pytest.raises(AssertionError, match="exactly one composer"):
        main()


# -- the bach freeze (canonical_corpus_spec.md section 12): regeneration is refused --

def check_bach_composer_route_is_refused(tmp_path) -> None:
    with pytest.raises(AssertionError, match="FROZEN"):
        build_composer(str(tmp_path), str(tmp_path), "bach", 128, None, None)


def check_bach_db_override_route_is_refused(tmp_path) -> None:
    # the guard keys on the DB file, so aliasing bach.db behind another composer
    # subdir must fail too
    with pytest.raises(AssertionError, match="FROZEN"):
        build_composer(str(tmp_path), str(tmp_path), "telemann", 128, None, "bach.db")
