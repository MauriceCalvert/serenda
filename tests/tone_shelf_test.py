"""The tone shelf: an instrument mix's `high_shelf` (mix.mix_tone_shelf) and the JSFX the render appends for it
(publisher.tone_shelf, tools/reaper_render._with_shelf). Operator, by ear, 2026-10-03: the soprano recorder
"-6 dB AND DULLER".

MUST REJECT: a shelf missing a key or carrying an unknown one; a non-number; a frequency outside the JSFX's slider
range; a 0 dB shelf (no shelf); a gain outside the slider range. HOLD: the soprano recorder states -4 dB at 3 kHz, an
instrument stating none renders exactly as before (the same node), and a shelf is appended LAST in the voice's FX
chain, after the sampler, with its two sliders, and installed where REAPER loads it.
"""
import sys
import types
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import reaper_render as rr  # noqa: E402
from mix.instrument_mix import load_instrument_mix
from mix.mix_tone_shelf import HighShelf, build_high_shelf
from publisher.tone_shelf import JSFX_NAME, JSFX_SOURCE
from tests.reaper_render_test import _BASE


def check_the_soprano_recorder_states_no_shelf() -> None:
    """Its 2026-10-03 shelf went when the recorder patches were regulated (data/tuning/regulation/)."""
    assert load_instrument_mix("recorder_soprano").high_shelf is None
    assert load_instrument_mix("recorder_alto").high_shelf is None


@pytest.mark.parametrize("raw", [
    {"freq_hz": 3000},                                   # a key missing
    {"freq_hz": 3000, "gain_db": -4, "q": 0.7},          # an unknown key
    {"freq_hz": "3k", "gain_db": -4},                    # not a number
    {"freq_hz": 100, "gain_db": -4},                     # below the slider range
    {"freq_hz": 3000, "gain_db": 0},                     # no shelf at all
    {"freq_hz": 3000, "gain_db": -20},                   # beyond the slider range
])
def check_refuses_a_malformed_shelf(raw: dict) -> None:
    with pytest.raises(AssertionError):
        build_high_shelf(raw, "probe")


def check_the_shelf_follows_the_sampler_only_when_stated(tmp_path: Path) -> None:
    (tmp_path / "Effects").mkdir()
    (tmp_path / "reaper.ini").write_text("", encoding="utf-8")
    host = types.SimpleNamespace(executable=str(tmp_path / "reaper.exe"))
    prototype = rr._first_track_of(rr.parse_rpp(_BASE))
    before = rr.serialize(prototype)
    assert rr._with_shelf(prototype, None, host) is prototype
    track = rr._with_shelf(prototype, HighShelf(freq_hz=3000.0, gain_db=-4.0), host)
    assert rr.serialize(prototype) == before
    lines = [line.strip() for line in rr.serialize(track)]
    vst, js = lines.index(next(x for x in lines if x.startswith("<VST"))), lines.index(f'<JS "{JSFX_NAME}" ""')
    assert vst < js and lines[js + 1].split()[:2] == ["3000.000000", "-4.000000"]
    assert (tmp_path / "Effects" / JSFX_NAME).read_bytes() == JSFX_SOURCE.read_bytes()
