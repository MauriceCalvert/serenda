"""Checks for the rules that turn a generated patch's measurements into its regions' values
(`publisher.patch_calibration`).

The one that cost a landing: the level used to be keyed by SAMPLE, so a sample filling two dynamic
slots sat at the later slot's level in both -- 18 pianissimo-slot regions of the Philharmonia
cello played at the mezzo-piano level. Every region is levelled to its OWN slot, and the check
below fails under the old rule."""
import pytest

from publisher.patch_calibration import (
    Articulation, PatchCalibration, SampleReading, clamped, placement, region_trims, slot_levels)

_TEMPLATE: str = "t-{key}-{length}-{dynamic}.wav"
_SHORT: Articulation = Articulation(name="short", switch=25, lengths=("025", "05"))
_SLOTS: tuple[str, ...] = ("pp", "mp", "f")
_SHA: str = "0" * 64


def _cal(loudness: dict[str, float], *, slots: tuple[str, ...] = _SLOTS, low: int = 60,
         high: int = 62, cents: float = 0.0, played: dict[str, float] | None = None,
         max_trim_db: float = 12.0) -> PatchCalibration:
    regions = placement(set(loudness), template=_TEMPLATE, articulations=(_SHORT,), slots=slots,
                        low=low, high=high)
    return PatchCalibration(
        patch="t.sfz", sample_name=_TEMPLATE, low=low, high=high, window_s=0.15, pre_roll_s=0.08,
        slot_step_db=2.0, max_trim_db=max_trim_db, slots=slots, articulations=(_SHORT,),
        samples={n: SampleReading(cents=cents, offset=0, loudness_db=db, sha256=_SHA)
                 for n, db in loudness.items()},
        played=played or {}, regions=regions)


# Key 61 recorded no mezzo-piano, so its pianissimo take fills that slot too.
_LADDER: dict[str, float] = {
    "t-60-025-pp.wav": -40.0, "t-60-025-mp.wav": -35.0, "t-60-025-f.wav": -30.0,
    "t-61-025-pp.wav": -42.0, "t-61-025-f.wav": -28.0,
    "t-62-025-pp.wav": -38.0, "t-62-025-mp.wav": -33.0, "t-62-025-f.wav": -32.0,
}


def check_placement_takes_the_own_dynamic_then_the_nearest_quieter_first() -> None:
    places = placement(set(_LADDER) | {"t-60-05-pp.wav"}, template=_TEMPLATE,
                       articulations=(_SHORT,), slots=_SLOTS, low=60, high=62)
    assert len(places) == 3 * 3, "one region per key per slot"
    by: dict[tuple[int, str], str] = {(p.key, p.slot): p.sample for p in places}
    assert by[(60, "pp")] == "t-60-025-pp.wav", "the articulation's first length wins"
    assert by[(61, "mp")] == "t-61-025-pp.wav", "a tie between neighbours goes to the quieter"


def check_a_key_with_no_sample_is_refused() -> None:
    # MUST-REJECT: a hole in the grid is never filled from another key.
    with pytest.raises(AssertionError, match="no sample at all for MIDI 61"):
        placement({"t-60-025-pp.wav", "t-62-025-pp.wav"}, template=_TEMPLATE,
                  articulations=(_SHORT,), slots=("pp",), low=60, high=62)


def check_slot_levels_are_the_median_of_each_slot() -> None:
    assert slot_levels(_cal(_LADDER)) == {"pp": -40.0, "mp": -35.0, "f": -30.0}


def check_each_region_is_levelled_to_its_own_slot() -> None:
    # FALSIFYING: under the per-sample rule the 61 pianissimo take carried ONE volume, the later
    # (mezzo-piano) slot's +7, in both of its slots.
    volumes: dict[str, float] = {t.place.slot: t.volume_db for t in region_trims(_cal(_LADDER))
                                 if t.place.sample == "t-61-025-pp.wav"}
    assert volumes == {"pp": 2.0, "mp": 7.0}


def check_a_ladder_that_does_not_ascend_is_lifted() -> None:
    flat: dict[str, float] = {"t-60-025-pp.wav": -40.0, "t-60-025-mp.wav": -39.0}
    assert slot_levels(_cal(flat, slots=("pp", "mp"), high=60)) == {"pp": -40.0, "mp": -38.0}


def check_the_trim_is_bounded() -> None:
    # A take 20 dB under its slot is a different recording (a swell), not a level outlier.
    swell: dict[str, float] = {"t-60-025-pp.wav": -40.0, "t-61-025-pp.wav": -60.0,
                               "t-62-025-pp.wav": -38.0}
    cal: PatchCalibration = _cal(swell, slots=("pp",))
    assert [t.volume_db for t in region_trims(cal) if t.place.key == 61] == [12.0]
    assert [(p.sample, round(wanted, 1)) for p, wanted in clamped(cal)] == [
        ("t-61-025-pp.wav", 20.0)]


def check_tune_cancels_the_measured_pitch() -> None:
    assert {t.tune_cents for t in region_trims(_cal(_LADDER, cents=-12.4))} == {12}


def check_the_pitch_as_played_overrides_the_pitch_as_prepared() -> None:
    played: dict[str, float] = {name: 3.6 for name in _LADDER}
    assert {t.tune_cents for t in region_trims(_cal(_LADDER, cents=-12.4, played=played))} == {-4}


def check_a_partial_played_reading_is_refused() -> None:
    # MUST-REJECT: a patch half tuned by the render and half by the preparation is no patch.
    with pytest.raises(AssertionError, match="every measured sample or none"):
        _cal(_LADDER, played={"t-60-025-pp.wav": 1.0})
