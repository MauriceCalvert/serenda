"""Checks for `publisher.regulation_record` -- a rank's regulation committed as repo data
(operator 2026-09-25: "commit the trims as data too").

The positives: a record round-trips through its file, its trims are its target's regulation of its
stored loudness (median or register curve), a fresh identical measurement agrees, and every
committed record reads. The reject fixtures (E007): a hand-edited trim, a malformed hash, a
backward window, a sample listed twice or keyless, a missing field; and every disagreement a fresh
measurement can have is named -- another source patch, another window, another target, another
sample set, a sample that measures differently.
"""
from dataclasses import replace
from pathlib import Path

import pytest
import yaml

from publisher.sfz_regulate import Rise
from publisher.regulation_record import (
    RegulationRecord, disagreements, read_regulation_record, regulation_record,
    write_regulation_record,
)

_ROOT: Path = Path(__file__).resolve().parent.parent
_SHA: str = "ab" * 32


_KEYS: dict[str, int] = {"C1.wav": 36, "D1.wav": 38, "E5.wav": 88}


def _record(target: str = "median", **loudness: float) -> RegulationRecord:
    measured: dict[str, float] = loudness or {"C1.wav": -14.0, "D1.wav": -15.0, "E5.wav": -17.0}
    return regulation_record(source="Organ (up to key 96).sfz", source_sha256=_SHA,
                             window_s=(0.2, 0.95), target=target,
                             keys={s: _KEYS[s] for s in measured}, loudness=measured)


def _written(tmp_path: Path, edit=None) -> Path:
    path: Path = tmp_path / "rank.yaml"
    write_regulation_record(_record(), path)
    if edit is not None:
        data: dict = yaml.safe_load(path.read_text(encoding="utf-8"))
        edit(data)
        path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return path


def check_a_record_round_trips_through_its_file(tmp_path: Path) -> None:
    assert read_regulation_record(_written(tmp_path)) == _record()


def check_the_trims_are_the_median_regulation_of_the_stored_loudness() -> None:
    record = _record(**{"C1.wav": -14.00049, "D1.wav": -15.0, "E5.wav": -17.0})
    assert record.loudness_lufs["C1.wav"] == -14.0
    assert record.trims_db == {"C1.wav": -1.0, "D1.wav": 0.0, "E5.wav": 2.0}


def check_a_fresh_identical_measurement_agrees() -> None:
    assert disagreements(_record(), _record()) == []


def check_a_curve_record_round_trips_through_its_file(tmp_path: Path) -> None:
    path: Path = tmp_path / "rank.yaml"
    write_regulation_record(_record("curve"), path)
    assert read_regulation_record(path) == _record("curve")


_RISE: Rise = Rise(rise_db=6.0, anchor_lufs=-14.5)


def _rise_record() -> RegulationRecord:
    measured: dict[str, float] = {"C1.wav": -14.0, "D1.wav": -15.0, "E5.wav": -17.0}
    return regulation_record(source="Recorder.sfz", source_sha256=_SHA, window_s=(0.2, 0.95), target="rise",
                             keys=_KEYS, loudness=measured, rise=_RISE)


def check_a_rise_record_round_trips_through_its_file(tmp_path: Path) -> None:
    path: Path = tmp_path / "rank.yaml"
    write_regulation_record(_rise_record(), path)
    assert read_regulation_record(path) == _rise_record()


def check_a_rise_record_without_its_terms_is_refused(tmp_path: Path) -> None:
    """MUST-REJECT: a rise target whose anchor and slope were dropped cannot be checked."""
    path: Path = tmp_path / "rank.yaml"
    write_regulation_record(_rise_record(), path)
    data: dict = yaml.safe_load(path.read_text(encoding="utf-8"))
    del data["rise"]
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    with pytest.raises(AssertionError, match="holds exactly"):
        read_regulation_record(path)


def check_a_moved_anchor_is_named() -> None:
    moved: RegulationRecord = regulation_record(
        source="Recorder.sfz", source_sha256=_SHA, window_s=(0.2, 0.95), target="rise", keys=_KEYS,
        loudness=_rise_record().loudness_lufs, rise=Rise(rise_db=6.0, anchor_lufs=-12.0))
    assert any(d.startswith("rise is") for d in disagreements(_rise_record(), moved))


def check_the_committed_organ_record_reads() -> None:
    record = read_regulation_record(_ROOT / "data" / "tuning" / "regulation" / "renaissance_organ.yaml")
    assert record.source == "Renaissance Organ - Full (up to key 96).sfz"
    assert (record.target, len(record.trims_db)) == ("median", 27)


@pytest.mark.parametrize("name", sorted(
    p.name for p in (_ROOT / "data" / "tuning" / "regulation").glob("*.yaml")))
def check_every_committed_record_reads(name: str) -> None:
    assert read_regulation_record(_ROOT / "data" / "tuning" / "regulation" / name).trims_db


def check_a_hand_edited_trim_is_refused(tmp_path: Path) -> None:
    """MUST-REJECT: a record is a measurement; the treble voiced up by hand is not one."""
    def louder_treble(data: dict) -> None:
        data["samples"][2]["trim_db"] = 3.0
    with pytest.raises(AssertionError, match="edited by hand"):
        read_regulation_record(_written(tmp_path, louder_treble))


@pytest.mark.parametrize("field, value, match", [
    ("source_sha256", "not-a-hash", "64 lowercase hex"),
    ("window_s", [0.95, 0.2], "two ascending"),
    ("samples", [], "must list"),
])
def check_a_malformed_field_is_refused(tmp_path: Path, field: str, value: object, match: str) -> None:
    def spoil(data: dict) -> None:
        data[field] = value
    with pytest.raises(AssertionError, match=match):
        read_regulation_record(_written(tmp_path, spoil))


def check_a_sample_listed_twice_is_refused(tmp_path: Path) -> None:
    def twice(data: dict) -> None:
        data["samples"].append(dict(data["samples"][0]))
    with pytest.raises(AssertionError, match="listed twice"):
        read_regulation_record(_written(tmp_path, twice))


def check_a_keyless_sample_is_refused(tmp_path: Path) -> None:
    def keyless(data: dict) -> None:
        del data["samples"][1]["key"]
    with pytest.raises(AssertionError, match="its key a MIDI number"):
        read_regulation_record(_written(tmp_path, keyless))


def check_a_missing_field_is_refused(tmp_path: Path) -> None:
    def drop(data: dict) -> None:
        del data["window_s"]
    with pytest.raises(AssertionError, match="holds exactly"):
        read_regulation_record(_written(tmp_path, drop))


def check_every_disagreement_is_named() -> None:
    """MUST-REJECT, each: the library patch changed, the window changed, a sample appeared or
    went, a sample measures differently."""
    record = _record()
    assert "source_sha256" in disagreements(record, replace(_record(), source_sha256="cd" * 32))[0]
    assert "window_s" in disagreements(record, replace(_record(), window_s=(0.1, 0.95)))[0]
    assert "target" in disagreements(record, _record("curve"))[0]
    assert "the patch plays" in disagreements(record, _record(**{"C1.wav": -14.0, "D1.wav": -15.0}))[-1]
    moved = disagreements(record, _record(**{"C1.wav": -14.0, "D1.wav": -15.5, "E5.wav": -17.0}))
    assert moved == ["D1.wav measures -15.500 LUFS, the record -15.000"]
