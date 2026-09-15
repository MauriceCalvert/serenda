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
    assert frame_dirname(metre=(4, 4), bars=2, harmonic_rhythm="half_bar") == "4-4_2bar_half_bar_2v"
    assert frame_dirname(metre=(3, 4), bars=1, harmonic_rhythm="bar") == "3-4_1bar_bar_2v"


def check_frame_dirname_2voice_gets_2v_suffix() -> None:
    # The voice count is ALWAYS suffixed, so 2-voice and 3-voice frames are symmetric and
    # self-labelling: the default (and voice_count=2) key is `_2v`.
    assert frame_dirname(metre=(4, 4), bars=1, harmonic_rhythm="bar") == "4-4_1bar_bar_2v"
    assert frame_dirname(metre=(4, 4), bars=1, harmonic_rhythm="bar", voice_count=2) == "4-4_1bar_bar_2v"


def check_frame_dirname_three_voice_gets_3v_suffix() -> None:
    # A 3-voice sinfonia sweep (design S8) layers onto the SAME metre/bars/hr as the
    # invention, so it must key into its own subfolder rather than overwrite it.
    assert frame_dirname(metre=(4, 4), bars=1, harmonic_rhythm="bar", voice_count=3) == "4-4_1bar_bar_3v"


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


def check_loads_a_three_voice_frame(tmp_path: Path) -> None:
    # A sinfonia frame carries voices: 3 (the layered-CS2 sweep, design S8).
    cfgs = load_frame_configs(_write(tmp_path,
        "- {bars: 1, harmonic_rhythm: bar, metre: [4, 4], mode: both, voices: 3}\n"))
    assert cfgs[0]["voices"] == 3, cfgs


def check_rejects_bad_voices(tmp_path: Path) -> None:
    # voices must be 2 or 3 (a 4-voice sweep is not built); anything else is refused.
    with pytest.raises(AssertionError):
        load_frame_configs(_write(tmp_path,
            "- {bars: 1, harmonic_rhythm: bar, metre: [4, 4], voices: 4}\n"))


def check_loads_a_line_frame(tmp_path: Path) -> None:
    # A LINE frame (sg_engaging_subjects_solution.md 4.6) carries invertible: false.
    cfgs = load_frame_configs(_write(tmp_path,
        "- {bars: 1, harmonic_rhythm: bar, metre: [4, 4], invertible: false}\n"))
    assert cfgs[0]["invertible"] is False, cfgs


def check_rejects_a_non_boolean_invertible(tmp_path: Path) -> None:
    # REJECT: a quoted 'no' is a string, not a flag -- refused, never coerced.
    with pytest.raises(AssertionError, match="invertible"):
        load_frame_configs(_write(tmp_path,
            "- {bars: 1, harmonic_rhythm: bar, metre: [4, 4], invertible: 'no'}\n"))
