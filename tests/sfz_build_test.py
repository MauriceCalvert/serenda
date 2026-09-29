"""Checks for writing a calibrated SFZ patch (`publisher.sfz_build`).

The values a region carries are decided by the calibration record (`publisher.patch_calibration`,
checked in `tests/patch_calibration_test.py`); what must hold HERE is that they are written as
decided, and that the dynamic bands cover the whole controller -- which is not academic: bands
that all began inside the span left the instrument silent to any caller that sends no CC, and the
temperament probe read 40 of 40 notes as silence before it was found."""
import pytest

from publisher.sfz_build import Region, bands, patch_text

_CC: int = 1


def _region(**over: object) -> Region:
    fields: dict = dict(sample="cello-60-1-forte.wav", key=60, tune_cents=-12, volume_db=4.0,
                        fade_in=(0, 0), fade_out=None)
    fields.update(over)
    return Region(**fields)   # type: ignore[arg-type]


def _text(region: Region) -> str:
    return patch_text(header=["probe"], groups=[(["ampeg_attack=0"], [region])], dynamic_cc=_CC)


def check_a_region_is_written_as_calibrated() -> None:
    text: str = _text(_region(tune_cents=-12, volume_db=-2.26))
    assert "tune=-12" in text and "volume=-2.26" in text
    assert "tune=7" in _text(_region(tune_cents=7))
    assert "volume=0\n" in _text(_region(volume_db=0.0))


def check_a_region_starts_at_its_offset() -> None:
    assert "offset=4410" in _text(_region(offset=4410))
    assert "offset" not in _text(_region(offset=0)), "a start at the sample's own is no opcode"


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
        patch_text(header=["probe"], groups=[([], [])], dynamic_cc=_CC)


def check_a_patch_without_groups_is_refused() -> None:
    with pytest.raises(AssertionError):
        patch_text(header=["probe"], groups=[], dynamic_cc=_CC)
