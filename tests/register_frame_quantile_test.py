"""register_frame_quantile.band_nearest_mode: the valley split, each clause falsified."""
from planner.register_frame_quantile import band_nearest_mode
from planner.register_home_admission import home_sample

# Two register worlds: five lute-like homes ~60, a harpsichord population ~70.
_LUTE: list[float] = [59.6, 60.0, 60.3, 61.2, 62.3]
_HARPSICHORD: list[float] = [67.7, 68.0, 68.5, 69.2, 69.7, 70.6, 70.8, 71.2, 71.5, 72.0, 72.8]


def check_a_valley_between_two_populations_splits() -> None:
    """POSITIVE: the composing band's centre keeps its own world."""
    values = _LUTE + _HARPSICHORD
    assert band_nearest_mode(values=values, band_centre=68.5) == _HARPSICHORD
    assert band_nearest_mode(values=values, band_centre=55.0) == _LUTE


def check_a_lone_outlier_never_becomes_the_split() -> None:
    """MUST REJECT the outlier cut: a single home 3.84 st above the rest is WIDER than the 3.73 st valley a
    valley-filling home leaves -- the 2026-10-09 preludes re-mine (BWV 847 at 76.7, BWV 924a at 66.0). The split
    keeps the valley, so the harpsichord draw never pools the lutes."""
    values = _LUTE + [66.0] + _HARPSICHORD + [76.66]
    kept = band_nearest_mode(values=values, band_centre=68.5)
    assert not any(v < 64 for v in kept), f"a lute home leaked through: {kept}"
    assert 76.66 in kept and 66.0 in kept


def check_only_an_outlier_gap_leaves_the_marginal_whole() -> None:
    """MUST REJECT: a unimodal marginal whose one wide gap isolates a single movement is never split -- a one-
    movement 'mode' would draw that movement for every seed."""
    values = [50.7, 51.2, 51.8, 52.1, 52.7, 53.0, 53.4, 54.2, 57.1]
    assert band_nearest_mode(values=values, band_centre=56.0) == values


def check_a_unimodal_marginal_is_returned_whole() -> None:
    values = [70.4, 70.9, 71.3, 71.6, 72.0, 72.4, 72.9, 73.3]
    assert band_nearest_mode(values=values, band_centre=68.5) == values


def check_home_admission_preserves_a_native_sample_or_its_octave_shape() -> None:
    values = [50.5, 51.5, 52.5]
    assert home_sample(values=values, band_centre=64, low=52, high=66) == values
    assert home_sample(values=values, band_centre=64, low=62, high=66) == [62.5, 63.5, 64.5]
