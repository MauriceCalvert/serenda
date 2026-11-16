"""The mined journey-vocabulary loader.

Integration: it loads the real emitted vocabulary and exposes the measured alphabet
(predominant is budgeted larger than the dominant -- the key finding). Falsifiable: a
missing block, an out-of-range share, or a dwell that does not sum to ~1 must each raise.
"""

from pathlib import Path

import pytest

from planner.journey_vocabulary import JourneyVocabulary, load_journey_vocabulary

_MINED: Path = (
    Path(__file__).resolve().parents[1] / "data" / "mined" / "preludes" / "prelude_journey.yaml"
)

_GOOD_YAML: str = """\
station_proportions:
  tonic:       {median_low: 0.44, p10: 0.35, p90: 0.55}
  predominant: {median_low: 0.26, p10: 0.20, p90: 0.35}
  dominant:    {median_low: 0.16, p10: 0.10, p90: 0.26}
  other:       {median_low: 0.10, p10: 0.03, p90: 0.18}
  tonicisation: {median_low: 0.0, p10: 0.0, p90: 0.01}
key_area_dwell_bars:
  I: {bars: 500, share: 0.6}
  V: {bars: 250, share: 0.3}
  iv: {bars: 90, share: 0.1}
itinerary_backbones:
  - {count: 5, shape: "I -> V -> I"}
size:
  key_areas_per_prelude_median_low: 13
  bars_per_area_median_low: 2
arrival_approach:
  arrivals:       40
  dominant_root:  {n: 8, share: 0.2000}
  applied:        {n: 6, share: 0.1500}
"""


def check_loads_the_mined_vocabulary() -> None:
    v = load_journey_vocabulary(_MINED)
    assert isinstance(v, JourneyVocabulary)
    # the empirical finding: predominant is a bigger budget than the dominant
    assert v.station_budget["predominant"].median > v.station_budget["dominant"].median
    assert 0.4 < v.station_budget["tonic"].median < 0.5
    assert "iv" in v.key_area_dwell and "V" in v.key_area_dwell
    # S4's confirmed key areas (dcml_programme.md S4: an area holds at least two bars and must sound its key)
    # collapse the window flicker that gave 13 two-bar areas: the median prelude now dwells 6 bars an area.
    assert v.typical_bars_per_area == 6
    assert any(b.tokens[0] in ("I", "i") and b.tokens[-1] in ("I", "i") for b in v.backbones)
    assert 0.10 < v.applied_arrival_share < 0.20        # 75 of 539 arrivals approached by an applied dominant


def check_loads_a_well_formed_fixture(tmp_path: Path) -> None:
    p = tmp_path / "vocab.yaml"
    p.write_text(_GOOD_YAML, encoding="ascii")
    v = load_journey_vocabulary(p)
    assert v.station_budget["predominant"].median == 0.26
    assert v.backbones[0].tokens == ("I", "V", "I")


def check_rejects_a_missing_or_inconsistent_arrival_approach(tmp_path: Path) -> None:
    p = tmp_path / "bad.yaml"
    p.write_text(_GOOD_YAML.replace("arrival_approach:", "wrong_key:"), encoding="ascii")
    with pytest.raises(AssertionError, match="arrival_approach missing"):
        load_journey_vocabulary(p)
    p.write_text(_GOOD_YAML.replace("{n: 6, share: 0.1500}", "{n: 6, share: 0.3000}"), encoding="ascii")
    with pytest.raises(AssertionError, match="disagrees"):
        load_journey_vocabulary(p)


def check_rejects_missing_station_proportions(tmp_path: Path) -> None:
    p = tmp_path / "bad.yaml"
    p.write_text(_GOOD_YAML.replace("station_proportions:", "wrong_key:"), encoding="ascii")
    with pytest.raises(AssertionError, match="station_proportions"):
        load_journey_vocabulary(p)


def check_rejects_out_of_range_share(tmp_path: Path) -> None:
    p = tmp_path / "bad.yaml"
    p.write_text(_GOOD_YAML.replace("share: 0.6", "share: 1.4"), encoding="ascii")
    with pytest.raises(AssertionError, match="not a fraction"):
        load_journey_vocabulary(p)


def check_rejects_dwell_not_summing_to_one(tmp_path: Path) -> None:
    p = tmp_path / "bad.yaml"
    # drop the 0.3 dominant share so the remaining shares sum to 0.7
    p.write_text(_GOOD_YAML.replace("  V: {bars: 250, share: 0.3}\n", ""), encoding="ascii")
    with pytest.raises(AssertionError, match="sum to"):
        load_journey_vocabulary(p)


def check_missing_vocabulary_file_names_the_miner(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="mine_prelude_journey"):
        load_journey_vocabulary(tmp_path / "does_not_exist.yaml")
