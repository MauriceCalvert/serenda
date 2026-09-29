"""Checks for writing a calibrated SFZ patch (`publisher.sfz_build`).

The patch is generated from measurements, so the three things that must hold are: a region
cancels its own measured pitch and level, the correction is BOUNDED (past which a sample is a
different recording, not an outlier), and the dynamic bands cover the whole controller -- the
last of which is not academic: bands that all began inside the span left the instrument
silent to any caller that sends no CC, and the temperament probe read 40 of 40 notes as
silence before it was found."""
import pytest

from publisher.sfz_build import MAX_TRIM_DB, Region, bands, clamped, patch_text

_CC: int = 1


def _region(**over: object) -> Region:
    fields: dict = dict(sample="cello-60-1-forte.wav", key=60, cents=12.0,
                        loudness_db=-30.0, fade_in=(0, 0), fade_out=None)
    fields.update(over)
    return Region(**fields)   # type: ignore[arg-type]


def _text(region: Region, median_db: float = -30.0) -> str:
    return patch_text(header=["probe"], groups=[(["ampeg_attack=0"], [region])],
                      medians={region.sample: median_db}, dynamic_cc=_CC)


def check_a_region_cancels_its_own_measured_pitch() -> None:
    assert "tune=-12" in _text(_region(cents=12.0))
    assert "tune=7" in _text(_region(cents=-7.0))


def check_a_region_is_levelled_to_its_median() -> None:
    assert "volume=4" in _text(_region(loudness_db=-34.0), median_db=-30.0)
    assert "volume=-4" in _text(_region(loudness_db=-26.0), median_db=-30.0)
    assert "volume=0" in _text(_region(loudness_db=-30.0), median_db=-30.0)


def check_the_correction_is_bounded() -> None:
    # REJECTED by the bound rather than obeyed: a sample 25 dB under its median is a
    # different recording (a note played as a slow swell), and a 25 dB lift would shout.
    quiet: Region = _region(loudness_db=-55.0)
    assert f"volume={MAX_TRIM_DB:g}" in _text(quiet, median_db=-30.0)
    assert clamped([quiet], -30.0) == [quiet]
    assert clamped([_region(loudness_db=-35.0)], -30.0) == []


def check_the_quietest_band_arrives_at_zero() -> None:
    # FALSIFIABLE, and it cost a render: with the bottom band fading in at the bottom of the
    # SPAN, an instrument says nothing at all to a caller that sends no controller.
    for count in (2, 3, 4, 5):
        first, _ = bands(count, (20, 110), 12)[0]
        assert first == (0, 0), f"{count} bands start at {first}, silent at CC 0"


def check_the_loudest_band_never_leaves() -> None:
    for count in (1, 2, 4):
        assert bands(count, (20, 110), 12)[-1][1] is None


def check_bands_hand_over_in_order() -> None:
    spread = bands(4, (20, 110), 12)
    outs = [out for _in, out in spread if out is not None]
    ins = [fade for fade, _out in spread][1:]
    assert len(outs) == len(ins) == 3
    assert outs == ins, "a band must leave exactly where the next one arrives"
    assert all(lo < hi for lo, hi in outs), "a crossfade must have width"


def check_one_band_is_the_whole_range() -> None:
    assert bands(1, (20, 110), 12) == [((0, 0), None)]


def check_an_articulation_switch_is_written_once_per_region() -> None:
    text: str = _text(_region(switch_key=25))
    assert text.count("sw_last=25") == 1
    assert "sw_last" not in _text(_region())


def check_a_group_without_regions_is_refused() -> None:
    with pytest.raises(AssertionError):
        patch_text(header=["probe"], groups=[([], [])], medians={}, dynamic_cc=_CC)


def check_a_region_without_a_median_is_refused() -> None:
    # The median is the level the region is calibrated TO; writing one without it would emit
    # an uncalibrated region into a patch whose whole point is calibration.
    with pytest.raises(AssertionError):
        patch_text(header=["probe"], groups=[([], [_region()])], medians={}, dynamic_cc=_CC)
