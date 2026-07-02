"""Falsifiable tests for build_samples pure helpers (locks the .note format)."""
from tools.build_samples import _HEADER, _data_lines, _header_lines, _pitch_name, _safe_stem


def check_pitch_name_octave() -> None:
    assert _pitch_name(60) == "C4"
    assert _pitch_name(61) == "C#4"
    assert _pitch_name(69) == "A4"


def check_safe_stem_sanitises_and_prefixes_id() -> None:
    s = _safe_stem(42, r"E:\Music\Telemann\twv 40,118 - 1.Vivace.mid")
    assert s.startswith("42_"), s
    assert all(ch.isalnum() or ch == "_" for ch in s), s


def check_header_lines_order_and_format() -> None:
    row = {"sourceFile": "x.mid", "Notes": 2326, "Polyphony": 3, "InferPitch": "G",
           "InferMode": "major", "TimeNum": 4, "TimeDen": 4, "Tempo": 99,
           "Tracks": 2, "NumInstruments": 1, "Instruments": "Violin"}
    lines = _header_lines(row)
    assert lines[0] == "## sourceFile x.mid", lines
    assert lines[1] == "## notes 2326", lines
    assert lines[2] == "## polyphony 3", lines
    assert lines[3] == "## inferpitch G", lines
    assert "## tracks 2" in lines, lines
    assert lines[-1] == "## instruments Violin", lines
    assert all(line.startswith("## ") for line in lines), lines


def check_data_lines_csv_shape() -> None:
    rows = [(0.0, 0.25, 7, 1, 1.0, 60), (1.5, 0.125, 7, 2, 3.0, 72)]
    out = _data_lines(rows)
    assert out[0] == "0,60,0.25,7,,1,1,C4,", out[0]
    assert out[1] == "1.5,72,0.125,7,,2,3,C5,", out[1]
    assert len(_HEADER.split(",")) == len(out[0].split(",")), "row width must match header"
