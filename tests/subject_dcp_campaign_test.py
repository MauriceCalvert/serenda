"""Tests for the campaign helpers (subject_dcp_run.frame_dirname /
load_frame_configs).

The frame folder name encodes metre + bars so configs never collide, and the
loader is a falsifiable guard on external YAML: every malformed frame is
rejected with the offending index, never silently coerced.
"""
from pathlib import Path

import pytest

from subject_generator.subject_dcp_campaign import frame_dirname, load_frame_configs


def check_frame_dirname_encodes_metre_and_bars() -> None:
    assert frame_dirname(metre=(4, 4), bars=2, harmonic_rhythm="half_bar") == "4-4_2bar_half_bar"
    assert frame_dirname(metre=(3, 4), bars=1, harmonic_rhythm="bar") == "3-4_1bar_bar"


def _write(tmp_path: Path, body: str) -> Path:
    p: Path = tmp_path / "frames.yaml"
    p.write_text(body, encoding="utf-8")
    return p


def check_loads_a_valid_frame_list(tmp_path: Path) -> None:
    cfgs = load_frame_configs(_write(tmp_path,
        "- {bars: 1, harmonic_rhythm: bar, metre: [4, 4], mode: both}\n"
        "- {bars: 2, harmonic_rhythm: half_bar, metre: [4, 4]}\n"))
    assert len(cfgs) == 2, cfgs
    assert cfgs[0]["bars"] == 1 and cfgs[0]["harmonic_rhythm"] == "bar", cfgs


def check_rejects_empty_list(tmp_path: Path) -> None:
    with pytest.raises(AssertionError):
        load_frame_configs(_write(tmp_path, "[]\n"))


def check_rejects_bad_harmonic_rhythm(tmp_path: Path) -> None:
    with pytest.raises(AssertionError):
        load_frame_configs(_write(tmp_path,
            "- {bars: 2, harmonic_rhythm: whole_note, metre: [4, 4]}\n"))


def check_rejects_beat_harmonic_rhythm(tmp_path: Path) -> None:
    # `beat` is EXCISED as a mineable subject frame (operator 2026-08-19: a subject
    # is bar-rate). The loader must now reject it like any other invalid HR.
    with pytest.raises(AssertionError):
        load_frame_configs(_write(tmp_path,
            "- {bars: 1, harmonic_rhythm: beat, metre: [4, 4]}\n"))


def check_rejects_nonpositive_bars(tmp_path: Path) -> None:
    with pytest.raises(AssertionError):
        load_frame_configs(_write(tmp_path,
            "- {bars: 0, harmonic_rhythm: bar, metre: [4, 4]}\n"))


def check_rejects_malformed_metre(tmp_path: Path) -> None:
    with pytest.raises(AssertionError):
        load_frame_configs(_write(tmp_path,
            "- {bars: 2, harmonic_rhythm: bar, metre: [4]}\n"))
