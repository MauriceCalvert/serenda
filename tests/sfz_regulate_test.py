"""Checks for `publisher.sfz_regulate` -- an SFZ rank regulated so every sample sounds equally loud
(operator 2026-09-25: the Renaissance Organ's "high notes are very quiet compared to the bass
drone").

The positives: the trims bring every sample to the median, each lands on every region playing its
sample (the upward extension's copy included), a region with no volume= gains one, and every other
line is kept. The reject fixtures (E007): a region whose sample was not measured, a trim for a
sample no region plays, an empty measurement and a patch with no region.
"""
import pytest

from publisher.sfz_blocks import sfz_blocks, sfz_opcodes
from publisher.sfz_regulate import regulate, regulation_trims

# The VCSL Renaissance Organ's shape: one velocity-flat group, one opcode a line, the top sample
# played by its own region and by the upward extension's copy of it; the middle one has no volume.
_PATCH: str = (
    "// Generation Options: --volume 6\n\n<group>\nampeg_release=0.300000\namp_veltrack=0\n\n"
    "<region>\nsample=Ren/C1.wav\npitch_keycenter=36\nlokey=36\nhikey=37\nvolume=6.510000\n\n"
    "<region>\nsample=Ren/D1.wav\npitch_keycenter=38\nlokey=38\nhikey=39\n\n"
    "<region>\nsample=Ren/E5.wav\npitch_keycenter=88\nlokey=88\nhikey=89\ntune=4\nvolume=4.317221\n\n"
    "<region>\nsample=Ren/E5.wav\npitch_keycenter=88\nlokey=90\nhikey=96\ntune=4\nvolume=4.317221\n"
)
_LEVELS: dict[str, float] = {"Ren/C1.wav": -14.0, "Ren/D1.wav": -15.0, "Ren/E5.wav": -17.0}


def _volumes(text: str) -> list[tuple[str, float]]:
    return [(sfz_opcodes(b)["sample"], float(sfz_opcodes(b)["volume"]))
            for b in sfz_blocks(text)[1:] if b[0] == "<region>"]


def check_the_trims_bring_every_sample_to_the_median() -> None:
    assert regulation_trims(_LEVELS) == {"Ren/C1.wav": -1.0, "Ren/D1.wav": 0.0, "Ren/E5.wav": 2.0}


def check_every_region_of_a_sample_takes_its_trim() -> None:
    """HOLD: C1 down 1 dB, D1 gains volume=0, and BOTH regions playing E5 (its own and the
    extension's) up 2 dB."""
    out: str = regulate(_PATCH, regulation_trims(_LEVELS), "regulated")
    assert _volumes(out) == [("Ren/C1.wav", 5.51), ("Ren/D1.wav", 0.0), ("Ren/E5.wav", 6.317221),
                             ("Ren/E5.wav", 6.317221)]


def check_every_other_line_is_kept() -> None:
    out: str = regulate(_PATCH, regulation_trims(_LEVELS), "regulated\nsecond")
    lines: list[str] = out.split("\n")
    assert lines[:2] == ["// regulated", "// second"]
    kept: list[str] = [ln for ln in _PATCH.split("\n") if ln and not ln.startswith("volume=")]
    assert all(ln in lines for ln in kept)
    assert len([ln for ln in lines if ln.startswith("volume=")]) == 4


def check_a_region_whose_sample_was_not_measured_is_refused() -> None:
    with pytest.raises(AssertionError, match="no measured level"):
        regulate(_PATCH, {"Ren/C1.wav": 0.0, "Ren/E5.wav": 0.0}, "regulated")


def check_a_trim_for_a_sample_no_region_plays_is_refused() -> None:
    with pytest.raises(AssertionError, match="another patch"):
        regulate(_PATCH, {**regulation_trims(_LEVELS), "Other/C1.wav": 1.0}, "regulated")


def check_an_empty_measurement_is_refused() -> None:
    with pytest.raises(AssertionError, match="no sample was measured"):
        regulation_trims({})


def check_a_patch_with_no_region_is_refused() -> None:
    with pytest.raises(AssertionError, match="nothing to regulate"):
        regulate("<group>\namp_veltrack=0\n", {"a.wav": 0.0}, "regulated")
