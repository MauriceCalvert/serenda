"""A generated patch's calibration record, as a committed file (``data/tuning/calibration/``).

**A record is a measurement, not a voicing.** Reading one refuses anything its own rules would not
make of its measurements: a region placed other than the placement rule places it over the
recorded samples, a region added or dropped (the grid must be every articulation x key x slot),
a sample measured and never placed, and a slot level, volume or tune that is not what
``publisher.patch_calibration`` derives from the stored readings. So a hand edit of a derived
value cannot pass, and the derived values are stored at all only so a reviewer can read them.

The measurements themselves are checked by measuring again with their own instrument: the
builder re-measures the samples (``disagreements``) and refuses to write a patch from a record
the samples no longer answer; the render probe re-reads ``played``.
"""
import re
from dataclasses import asdict
from pathlib import Path

import yaml

from publisher.patch_calibration import (
    Articulation, PatchCalibration, RegionPlace, SampleReading, placement, region_trims,
    slot_levels)

_FIELDS: tuple[str, ...] = (
    "patch", "sample_name", "low", "high", "window_s", "pre_roll_s", "slot_step_db",
    "max_trim_db", "slots", "articulations", "slot_levels_db", "samples", "played", "regions")
_SAMPLE_FIELDS: tuple[str, ...] = ("cents", "offset", "loudness_db", "sha256")
_PLACE_FIELDS: tuple[str, ...] = ("switch", "key", "slot", "sample")
_REGION_FIELDS: tuple[str, ...] = (*_PLACE_FIELDS, "volume_db", "tune_cents")
_SHA256: re.Pattern[str] = re.compile(r"[0-9a-f]{64}")
_PLACEHOLDERS: tuple[str, ...] = ("{key}", "{length}", "{dynamic}")
# Loudness is re-measured with numpy/soundfile, whose last bits may differ machine to machine.
_LOUDNESS_TOLERANCE_DB: float = 0.01
_HAND_EDIT: str = "edited by hand, or its rules changed -- re-measure with the builder's --measure"


def _fields(value: object, names: tuple[str, ...], what: str) -> dict:
    assert isinstance(value, dict) and set(value) == set(names), (
        f"{what} must hold exactly {list(names)}, not "
        f"{list(value) if isinstance(value, dict) else value!r}")
    return value


def _many(value: object, kind: type, what: str) -> list | dict:
    assert isinstance(value, kind), f"{what} must be a {kind.__name__}, not {value!r}"
    return value


def _name(value: object, what: str) -> str:
    """A non-empty file-name part: never a path, since a name is joined to a directory."""
    assert isinstance(value, str) and value and value not in (".", "..") and not (
        set(value) & {"/", "\\"}), f"{what} {value!r} must be a plain file-name part"
    return value


def _number(value: object, what: str) -> float:
    assert isinstance(value, (int, float)) and not isinstance(value, bool), (
        f"{what} {value!r} is not a number")
    return float(value)


def _whole(value: object, what: str) -> int:
    assert isinstance(value, int) and not isinstance(value, bool), f"{what} {value!r} is not whole"
    return value


def _sample(name: str, raw: object) -> SampleReading:
    fields: dict = _fields(raw, _SAMPLE_FIELDS, f"sample {name}")
    assert isinstance(fields["sha256"], str) and _SHA256.fullmatch(fields["sha256"]), (
        f"sample {name}: sha256 {fields['sha256']!r} is not 64 lowercase hex characters")
    return SampleReading(cents=_number(fields["cents"], f"{name} cents"),
                         offset=_whole(fields["offset"], f"{name} offset"),
                         loudness_db=_number(fields["loudness_db"], f"{name} loudness_db"),
                         sha256=fields["sha256"])


def _articulation(raw: object) -> Articulation:
    fields: dict = _fields(raw, ("name", "switch", "lengths"), "an articulation")
    return Articulation(name=_name(fields["name"], "articulation"),
                        switch=_whole(fields["switch"], "switch"),
                        lengths=tuple(_name(n, "length") for n in _many(fields["lengths"], list,
                                                                        "lengths")))


def _calibration(doc: dict, where: Path) -> PatchCalibration:
    template: str = _name(doc["sample_name"], "sample_name")
    assert all(template.count(p) == 1 for p in _PLACEHOLDERS) and template.count("{") == 3 and (
        template.count("}") == 3), (
        f"{where}: sample_name {template!r} must name {_PLACEHOLDERS} once each")
    slots: tuple[str, ...] = tuple(_name(s, "slot") for s in _many(doc["slots"], list, "slots"))
    assert slots and len(set(slots)) == len(slots), f"{where}: slots {slots} must be unique"
    articulations: tuple[Articulation, ...] = tuple(
        map(_articulation, _many(doc["articulations"], list, "articulations")))
    assert articulations and len({a.switch for a in articulations}) == len(articulations), (
        f"{where}: every articulation needs a switch key of its own")
    return PatchCalibration(
        patch=_name(doc["patch"], "patch"), sample_name=template, low=_whole(doc["low"], "low"),
        high=_whole(doc["high"], "high"), window_s=_number(doc["window_s"], "window_s"),
        pre_roll_s=_number(doc["pre_roll_s"], "pre_roll_s"),
        slot_step_db=_number(doc["slot_step_db"], "slot_step_db"),
        max_trim_db=_number(doc["max_trim_db"], "max_trim_db"), slots=slots,
        articulations=articulations,
        samples={_name(n, "sample"): _sample(n, r)
                 for n, r in _many(doc["samples"], dict, "samples").items()},
        played={n: _number(c, f"{n} played")
                for n, c in _many(doc["played"], dict, "played").items()},
        regions=tuple(RegionPlace(**{k: _fields(r, _REGION_FIELDS, "a region")[k]
                                     for k in _PLACE_FIELDS})
                      for r in _many(doc["regions"], list, "regions")))


def calibration_text(cal: PatchCalibration) -> str:
    """The record as written: a header, then every field, derived values included."""
    doc: dict = {**{k: v for k, v in asdict(cal).items() if k not in ("regions", "samples")},
                 "slots": list(cal.slots),
                 "articulations": [{**asdict(a), "lengths": list(a.lengths)}
                                   for a in cal.articulations],
                 "slot_levels_db": slot_levels(cal),
                 "samples": {n: asdict(r) for n, r in sorted(cal.samples.items())},
                 "played": dict(sorted(cal.played.items())),
                 "regions": [{**asdict(t.place), "volume_db": t.volume_db,
                              "tune_cents": t.tune_cents} for t in region_trims(cal)]}
    header: str = (f"# The calibration of {cal.patch}: every value its regions carry.\n"
                   "# GENERATED -- the builder's --measure --write writes it, the render probe's\n"
                   "# --write adds `played`. A measurement, not a voicing: never edit by hand.\n")
    # `played` is written block-style, one sample to a line as `samples` is: YAML flows any
    # collection of scalars alone, which would pack hundreds of readings onto a few lines.
    cut: int = _FIELDS.index("played")
    return header + "".join(
        yaml.safe_dump({k: doc[k] for k in fields}, sort_keys=False, width=100,
                       default_flow_style=flow)
        for fields, flow in ((_FIELDS[:cut], None), (("played",), False),
                             (_FIELDS[cut + 1:], None)))


def write_calibration(cal: PatchCalibration, path: Path) -> None:
    path.write_text(calibration_text(cal), encoding="utf-8", newline="\n")


def read_calibration(path: Path) -> PatchCalibration:
    """The record at *path*, refused unless its rules make every derived value it stores."""
    doc: dict = _fields(yaml.safe_load(path.read_text(encoding="utf-8")), _FIELDS, str(path))
    cal: PatchCalibration = _calibration(doc, path)
    assert cal.regions == placement(set(cal.samples), template=cal.sample_name,
                                    articulations=cal.articulations, slots=cal.slots,
                                    low=cal.low, high=cal.high), (
        f"{path}: its regions are not the placement rule's over its samples (one per "
        f"articulation x key {cal.low}-{cal.high} x slot) -- {_HAND_EDIT}")
    unused: set[str] = set(cal.samples) - {r.sample for r in cal.regions}
    assert not unused, f"{path}: samples measured but never placed: {sorted(unused)}"
    assert doc["slot_levels_db"] == slot_levels(cal), f"{path}: slot_levels_db {_HAND_EDIT}"
    stored: list[tuple] = [(r["volume_db"], r["tune_cents"]) for r in doc["regions"]]
    wrong: list[str] = [t.place.sample for t, s in zip(region_trims(cal), stored)
                        if s != (t.volume_db, t.tune_cents)]
    assert not wrong, f"{path}: volume_db/tune_cents of {wrong[:5]} ({len(wrong)}) {_HAND_EDIT}"
    return cal


def disagreements(record: PatchCalibration, fresh: PatchCalibration) -> list[str]:
    """Where a fresh measurement of the samples disagrees with the record: exactly, but for
    loudness, which may move within ``_LOUDNESS_TOLERANCE_DB``. ``played`` is the render probe's
    to check, not the builder's."""
    out: list[str] = [f"{f}: the record holds {getattr(record, f)!r}, the builder "
                      f"{getattr(fresh, f)!r}"
                      for f in ("patch", "sample_name", "low", "high", "window_s", "pre_roll_s",
                                "slot_step_db", "max_trim_db", "slots", "articulations")
                      if getattr(record, f) != getattr(fresh, f)]
    out += [f"{n}: only {'measured now' if n in fresh.samples else 'in the record'}"
            for n in sorted(set(record.samples) ^ set(fresh.samples))]
    for name in sorted(set(record.samples) & set(fresh.samples)):
        was, now = record.samples[name], fresh.samples[name]
        out += [f"{name}: {f} {getattr(was, f)!r} in the record, {getattr(now, f)!r} now"
                for f in ("cents", "offset", "sha256") if getattr(was, f) != getattr(now, f)]
        if abs(was.loudness_db - now.loudness_db) > _LOUDNESS_TOLERANCE_DB:
            out.append(f"{name}: loudness {was.loudness_db:.3f} dB in the record, "
                       f"{now.loudness_db:.3f} now")
    return out
