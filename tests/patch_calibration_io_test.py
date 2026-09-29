"""Checks for a generated patch's calibration record as a file (`publisher.patch_calibration_io`).

A record is a measurement, not a voicing: reading one must refuse every hand edit its rules can
see -- a derived value changed, a region re-pointed, added or dropped, a sample never placed, a
field unknown or missing -- and the builder's re-measurement must name every reading that moved.
Each of those ships here as the input it must reject."""
import dataclasses
from pathlib import Path

import pytest
import yaml

from publisher.patch_calibration import (
    Articulation, PatchCalibration, SampleReading, placement, slot_levels)
from publisher.patch_calibration_io import (
    calibration_text, disagreements, read_calibration, write_calibration)

_ROOT: Path = Path(__file__).resolve().parent.parent
_COMMITTED: Path = _ROOT / "data" / "tuning" / "calibration" / "cello_philharmonia.yaml"
_TEMPLATE: str = "t-{key}-{length}-{dynamic}.wav"
_ARTICULATIONS: tuple[Articulation, ...] = (
    Articulation(name="short bow", switch=25, lengths=("025",)),
    Articulation(name="sustained", switch=24, lengths=("1",)))
_SLOTS: tuple[str, ...] = ("pp", "f")


def _cal() -> PatchCalibration:
    names: list[str] = [f"t-{k}-{n}-{d}.wav" for k in (60, 61) for n in ("025", "1")
                        for d in _SLOTS if (k, d) != (61, "pp")]
    readings: dict[str, SampleReading] = {
        name: SampleReading(cents=-3.5 + i, offset=441 * i, loudness_db=-37.319677657645265 + i,
                            sha256=f"{i:064x}") for i, name in enumerate(sorted(names))}
    return PatchCalibration(
        patch="t.sfz", sample_name=_TEMPLATE, low=60, high=61, window_s=0.15, pre_roll_s=0.08,
        slot_step_db=2.0, max_trim_db=12.0, slots=_SLOTS, articulations=_ARTICULATIONS,
        samples=readings, played={},
        regions=placement(set(names), template=_TEMPLATE, articulations=_ARTICULATIONS,
                          slots=_SLOTS, low=60, high=61))


def _edited(tmp_path: Path, edit) -> Path:
    """The fixture's record with *edit* applied to its parsed document, written back."""
    doc: dict = yaml.safe_load(calibration_text(_cal()))
    edit(doc)
    path: Path = tmp_path / "edited.yaml"
    path.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")
    return path


def check_a_calibration_round_trips_through_its_file(tmp_path: Path) -> None:
    path: Path = tmp_path / "record.yaml"
    write_calibration(_cal(), path)
    back: PatchCalibration = read_calibration(path)
    assert back == _cal()
    assert back.samples["t-60-025-f.wav"].loudness_db == -37.319677657645265, "full precision"
    played: PatchCalibration = dataclasses.replace(_cal(), played={n: 1.25 for n in _cal().samples})
    write_calibration(played, path)
    assert read_calibration(path) == played


@pytest.mark.parametrize("edit, match", [
    (lambda d: d["regions"][0].update(volume_db=d["regions"][0]["volume_db"] + 1.0), "volume_db"),
    (lambda d: d["regions"][0].update(tune_cents=d["regions"][0]["tune_cents"] + 1), "tune_cents"),
    (lambda d: d["slot_levels_db"].update(pp=-10.0), "slot_levels_db"),
], ids=["volume", "tune", "slot-level"])
def check_a_hand_edited_derived_value_is_refused(tmp_path: Path, edit, match: str) -> None:
    # MUST-REJECT: each derived value is what the rules make of the stored readings, or nothing.
    with pytest.raises(AssertionError, match=match):
        read_calibration(_edited(tmp_path, edit))


def _repoint(doc: dict) -> None:
    """Key 61's pianissimo slot re-pointed from its substitute to another take of the key."""
    region: dict = next(r for r in doc["regions"]
                        if (r["key"], r["slot"], r["switch"]) == (61, "pp", 25))
    region["sample"] = "t-61-1-f.wav"


@pytest.mark.parametrize("edit", [
    lambda d: d["regions"].pop(),
    lambda d: d["regions"].append(dict(d["regions"][0])),
    _repoint,
    lambda d: d["regions"][0].update(sample="t-99-025-pp.wav"),
], ids=["dropped", "listed-twice", "re-pointed", "unmeasured-sample"])
def check_a_region_off_the_placement_rule_is_refused(tmp_path: Path, edit) -> None:
    # MUST-REJECT: the grid is complete (every articulation x key x slot, once) and each region
    # holds the sample the placement rule puts there -- a hand re-point with a consistent volume
    # would otherwise pass as a measurement.
    with pytest.raises(AssertionError, match="placement rule"):
        read_calibration(_edited(tmp_path, edit))


def check_a_measured_sample_never_placed_is_refused(tmp_path: Path) -> None:
    extra: dict = {"cents": 0.0, "offset": 0, "loudness_db": -30.0, "sha256": "a" * 64}
    with pytest.raises(AssertionError, match="never placed"):
        read_calibration(_edited(tmp_path, lambda d: d["samples"].update({"t-60-05-pp.wav": extra})))


@pytest.mark.parametrize("edit", [
    lambda d: d.update(extra=1),
    lambda d: d.pop("window_s"),
    lambda d: d["samples"]["t-60-025-f.wav"].update(extra=1),
    lambda d: d["regions"][0].pop("tune_cents"),
], ids=["unknown-field", "missing-field", "unknown-sample-field", "missing-region-field"])
def check_an_unknown_or_missing_field_is_refused(tmp_path: Path, edit) -> None:
    with pytest.raises(AssertionError, match="must hold exactly"):
        read_calibration(_edited(tmp_path, edit))


@pytest.mark.parametrize("edit, match", [
    (lambda d: d["samples"]["t-60-025-f.wav"].update(sha256="ABC"), "64 lowercase hex"),
    (lambda d: d.update(sample_name="t-{key}.wav"), "once each"),
    (lambda d: d.update(patch="../t.sfz"), "plain file-name part"),
    (lambda d: d.update(slots=["pp", "pp"]), "unique"),
    (lambda d: d.update(low="60"), "not whole"),
    (lambda d: d["played"].update({"t-60-025-f.wav": 1.0}), "every measured sample or none"),
], ids=["sha", "template", "path", "slots", "low", "partial-played"])
def check_a_malformed_value_is_refused(tmp_path: Path, edit, match: str) -> None:
    with pytest.raises(AssertionError, match=match):
        read_calibration(_edited(tmp_path, edit))


def check_a_disagreeing_fresh_measurement_is_named() -> None:
    # MUST-REJECT at the builder: a sample whose offset, pitch or file moved, or whose loudness
    # moved past the tolerance, is named; identical input names nothing.
    record: PatchCalibration = _cal()
    assert disagreements(record, record) == []
    name: str = "t-60-025-f.wav"
    for field, value in (("offset", 7), ("cents", 9.9), ("sha256", "f" * 64),
                         ("loudness_db", record.samples[name].loudness_db + 0.02)):
        moved: SampleReading = dataclasses.replace(record.samples[name], **{field: value})
        fresh: PatchCalibration = dataclasses.replace(record, samples={**record.samples,
                                                                       name: moved})
        assert any(name in d for d in disagreements(record, fresh)), field
    within: SampleReading = dataclasses.replace(
        record.samples[name], loudness_db=record.samples[name].loudness_db + 0.005)
    assert disagreements(record, dataclasses.replace(
        record, samples={**record.samples, name: within})) == [], "last-bit loudness passes"
    assert disagreements(record, dataclasses.replace(record, window_s=0.2)) != []


def check_the_committed_cello_record_reads() -> None:
    cal: PatchCalibration = read_calibration(_COMMITTED)
    assert len(cal.regions) == 328 and len(cal.samples) == 309 and len(cal.slots) == 4
    levels: list[float] = list(slot_levels(cal).values())
    assert levels == sorted(levels), "the dynamic ladder ascends"
    assert set(cal.played) == set(cal.samples), (
        "a committed record is PROBED: its patch is tuned by the pitch the render plays")
