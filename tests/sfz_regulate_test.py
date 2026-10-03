"""Checks for `publisher.sfz_regulate` -- an SFZ rank regulated so it sounds even from key to key
(operator 2026-09-25: the Renaissance Organ's "high notes are very quiet compared to the bass
drone"; every other keyboard's neighbouring samples jump by 2-7 dB, measured the same day).

The positives: the median target brings every sample to the median; the curve target leaves a rank
already on a parabola untouched, keeps an ARCH (a harpsichord loudest in its middle) where a line
would cut it, and moves one hot sample onto the curve its neighbours draw; each trim lands on every
region playing its sample (the upward extension's copy included), a region with no volume= gains
one, a release region (a harpsichord's damper) is left as recorded, a patch that opens with no
comment is read, and every other line is kept. The reject fixtures (E007): a struck region whose
sample was not measured, a trim for a sample no struck region plays, an empty measurement, a patch
with no region, an unknown target, a sample with a loudness but no key, and a rank so scattered it
has no curve.
"""
import pytest

from publisher.sfz_blocks import sfz_blocks, sfz_opcodes
from publisher.sfz_regulate import Rise, regulate, regulation_trims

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
_KEYS: dict[str, int] = {"Ren/C1.wav": 36, "Ren/D1.wav": 38, "Ren/E5.wav": 88}
# The VCSL harpsichords' shape: no leading comment, a struck group, then a release group whose
# regions play the damper's own recordings.
_HARPSICHORD: str = (
    "<group>\ntrigger=attack\namp_veltrack=0\n"
    "<region>\nsample=Sus/C2.wav\npitch_keycenter=48\nlokey=48\nhikey=49\nvolume=1.000000\n"
    "<region>\nsample=Sus/D2.wav\npitch_keycenter=50\nlokey=50\nhikey=51\nvolume=2.000000\n"
    "<group>\ntrigger=release\namp_veltrack=0\n"
    "<region>\nsample=Rel/C2.wav\nlokey=48\nhikey=51\nvolume=-3.000000\n")
# An arch over two octaves: 12 samples on -30 + 1.0*x - 0.04*x^2, x the key above 48.
_ARCH_KEYS: dict[str, int] = {f"s{k}.wav": k for k in range(48, 72, 2)}
_ARCH: dict[str, float] = {s: round(-30.0 + (k - 48) - 0.04 * (k - 48) ** 2, 3)
                           for s, k in _ARCH_KEYS.items()}


def _volumes(text: str) -> list[tuple[str, float]]:
    return [(sfz_opcodes(b)["sample"], float(sfz_opcodes(b)["volume"]))
            for b in sfz_blocks(text)[1:] if b[0] == "<region>"]


def check_the_median_target_brings_every_sample_to_the_median() -> None:
    assert regulation_trims(_LEVELS, _KEYS, "median") == {
        "Ren/C1.wav": -1.0, "Ren/D1.wav": 0.0, "Ren/E5.wav": 2.0}


def check_the_curve_target_leaves_an_arch_as_it_is() -> None:
    """HOLD: a rank already on its register curve -- loudest in its middle -- moves nowhere; a
    straight line through it would cut the middle and lift both ends by up to 2 dB."""
    assert set(regulation_trims(_ARCH, _ARCH_KEYS, "curve").values()) <= {0.0, -0.0}


def check_the_curve_target_moves_a_hot_sample_onto_its_neighbours_curve() -> None:
    """REJECT, as a regulation must: one sample 3 dB over the arch comes down 3 dB, and the curve
    it is moved onto is its neighbours', not one it dragged toward itself."""
    hot: dict[str, float] = {**_ARCH, "s58.wav": _ARCH["s58.wav"] + 3.0}
    trims: dict[str, float] = regulation_trims(hot, _ARCH_KEYS, "curve")
    assert trims["s58.wav"] == -3.0
    assert all(t == 0.0 for s, t in trims.items() if s != "s58.wav")


def check_every_region_of_a_sample_takes_its_trim() -> None:
    """HOLD: C1 down 1 dB, D1 gains volume=0, and BOTH regions playing E5 (its own and the
    extension's) up 2 dB."""
    out: str = regulate(_PATCH, regulation_trims(_LEVELS, _KEYS, "median"), "regulated")
    assert _volumes(out) == [("Ren/C1.wav", 5.51), ("Ren/D1.wav", 0.0), ("Ren/E5.wav", 6.317221),
                             ("Ren/E5.wav", 6.317221)]


def check_a_release_region_is_left_as_recorded() -> None:
    """HOLD: the struck samples move; the damper's release sample keeps its -3 dB, and needs no
    trim of its own. The patch opens with no comment (the Italian harpsichord does)."""
    out: str = regulate(_HARPSICHORD, {"Sus/C2.wav": 0.5, "Sus/D2.wav": -1.0}, "regulated")
    assert _volumes(out) == [("Sus/C2.wav", 1.5), ("Sus/D2.wav", 1.0), ("Rel/C2.wav", -3.0)]


def check_every_other_line_is_kept() -> None:
    out: str = regulate(_PATCH, regulation_trims(_LEVELS, _KEYS, "median"), "regulated\nsecond")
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
        regulate(_PATCH, {**regulation_trims(_LEVELS, _KEYS, "median"), "Other/C1.wav": 1.0},
                 "regulated")


def check_a_trim_for_a_release_sample_is_refused() -> None:
    with pytest.raises(AssertionError, match="another patch"):
        regulate(_HARPSICHORD, {"Sus/C2.wav": 0.0, "Sus/D2.wav": 0.0, "Rel/C2.wav": 1.0}, "regulated")


def check_an_empty_measurement_is_refused() -> None:
    with pytest.raises(AssertionError, match="no sample was measured"):
        regulation_trims({}, {}, "median")


def check_a_patch_with_no_region_is_refused() -> None:
    with pytest.raises(AssertionError):
        regulate("<group>\namp_veltrack=0\n", {"a.wav": 0.0}, "regulated")


def check_an_unknown_target_or_a_keyless_sample_is_refused() -> None:
    with pytest.raises(AssertionError, match="not one of"):
        regulation_trims(_LEVELS, _KEYS, "trend")
    with pytest.raises(AssertionError, match="but not both"):
        regulation_trims(_LEVELS, {"Ren/C1.wav": 36}, "median")


def check_a_rank_with_no_curve_is_refused() -> None:
    """REJECT: half the samples 6 dB off any parabola -- scatter, not a register to keep."""
    zigzag: dict[str, float] = {s: (-20.0 if i % 2 else -26.0)
                                for i, s in enumerate(_ARCH_KEYS)}
    with pytest.raises(AssertionError, match="no curve"):
        regulation_trims(zigzag, _ARCH_KEYS, "curve")


def check_the_rise_target_lays_the_rank_on_its_line() -> None:
    """The rise line: the anchor at the middle key, half the rise below at the bottom, half above at the top
    (keys 36 / 62 / 88: -17.5 / -14.5 / -11.5 for 6 dB through -14.5)."""
    keys = {"lo.wav": 36, "mid.wav": 62, "hi.wav": 88}
    levels = {"lo.wav": -20.0, "mid.wav": -14.5, "hi.wav": -5.0}
    assert regulation_trims(levels, keys, "rise", Rise(rise_db=6.0, anchor_lufs=-14.5)) == {
        "lo.wav": 2.5, "mid.wav": 0.0, "hi.wav": -6.5}


def check_the_rise_target_refuses_a_missing_rise() -> None:
    with pytest.raises(AssertionError, match="takes its Rise"):
        regulation_trims(_LEVELS, _KEYS, "rise")


def check_another_target_refuses_a_rise() -> None:
    with pytest.raises(AssertionError, match="takes its Rise"):
        regulation_trims(_LEVELS, _KEYS, "median", Rise(rise_db=6.0, anchor_lufs=-14.5))
