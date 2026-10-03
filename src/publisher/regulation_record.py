"""A rank's REGULATION as repo data: ``data/tuning/regulation/<name>.yaml``.

The trims ``publisher.sfz_regulate`` applies live in a generated patch on the sample drive, beside
the library's own, where nobody can review them. So they are committed here, with the measurement
they came from: the source patch's file name and hash (trims apply only to the patch they were
measured on), the measurement window (seconds after each region's ``offset``), the TARGET the
rank is regulated to (``median`` or ``curve``, ``sfz_regulate.REGULATION_TARGETS``), and per
sample its key (``pitch_keycenter``), loudness and trim. ``tools/regulate_sfz.py`` writes the
patch FROM this record, and first measures the samples again and refuses unless they agree with
it (``disagreements``): a changed library, patch or window is re-measured deliberately, never
applied on stale numbers.

A record is a measurement, not a voicing: every trim must be what its target makes of the stored
loudness and keys (``regulation_trims``), so a hand-edited trim is refused on read.
"""
import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

import yaml

from publisher.sfz_regulate import Rise, regulation_trims

_HEADER: str = ("# The regulation of an SFZ rank, written by tools/regulate_sfz.py --measure --write.\n"
                "# A measurement: never edit by hand; re-measure instead (publisher.regulation_record).\n")
_FIELDS: set[str] = {"source", "source_sha256", "window_s", "target", "samples"}
_RISE: str = "rise"             # the rise target's own field, present exactly when it is the target
_RISE_TERMS: set[str] = {"rise_db", "anchor_lufs"}
_ROW: set[str] = {"sample", "key", "loudness_lufs", "trim_db"}
_SHA256: re.Pattern[str] = re.compile(r"[0-9a-f]{64}")
_LOUDNESS_DECIMALS: int = 3
_AGREE_DB: float = 0.01      # a fresh measurement of the same samples agrees within this


@dataclass(frozen=True)
class RegulationRecord:
    """What was regulated (*source*, by file name and hash), over which *window_s*, to which
    *target*, and each sample's key and measured loudness with the trim it takes."""
    source: str
    source_sha256: str
    window_s: tuple[float, float]
    target: str
    keys: dict[str, int]
    loudness_lufs: dict[str, float]
    trims_db: dict[str, float]
    rise: Rise | None = None


def regulation_record(*, source: str, source_sha256: str, window_s: tuple[float, float],
                      target: str, keys: Mapping[str, int],
                      loudness: Mapping[str, float], rise: Rise | None = None) -> RegulationRecord:
    """The record of one measurement: loudness rounded as it is stored, trims computed from that."""
    stored: dict[str, float] = {s: round(float(v), _LOUDNESS_DECIMALS) for s, v in loudness.items()}
    return RegulationRecord(source=source, source_sha256=source_sha256, window_s=window_s,
                            target=target, keys=dict(keys), loudness_lufs=stored,
                            trims_db=regulation_trims(stored, keys, target, rise), rise=rise)


def write_regulation_record(record: RegulationRecord, path: Path) -> None:
    document: dict = {"source": record.source, "source_sha256": record.source_sha256,
                      "window_s": list(record.window_s), "target": record.target,
                      "samples": [{"sample": s, "key": record.keys[s], "loudness_lufs": v,
                                   "trim_db": record.trims_db[s]}
                                  for s, v in record.loudness_lufs.items()]}
    if record.rise is not None:
        document = {**{k: v for k, v in document.items() if k != "samples"},
                    _RISE: {"rise_db": record.rise.rise_db, "anchor_lufs": record.rise.anchor_lufs},
                    "samples": document["samples"]}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(_HEADER + yaml.safe_dump(document, sort_keys=False, width=100,
                                             default_flow_style=None), encoding="utf-8")


def read_regulation_record(path: Path) -> RegulationRecord:
    """The record at *path*, validated field by field and checked to be a measurement."""
    data: object = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict) and set(data) == _FIELDS | ({_RISE} if data.get("target") == _RISE else set()), (
        f"{path}: a regulation record holds exactly {sorted(_FIELDS)}, plus {_RISE!r} when (and only when) "
        f"its target is {_RISE}")
    terms: object = data.get(_RISE)
    assert terms is None or (isinstance(terms, dict) and set(terms) == _RISE_TERMS and all(
        isinstance(v, (int, float)) and not isinstance(v, bool) for v in terms.values())), (
        f"{path}: {_RISE!r} must hold the numbers {sorted(_RISE_TERMS)}, got {terms!r}")
    assert isinstance(data["source"], str) and data["source"], f"{path}: `source` must name a patch"
    assert isinstance(data["source_sha256"], str) and _SHA256.fullmatch(data["source_sha256"]), (
        f"{path}: `source_sha256` must be 64 lowercase hex digits")
    window: object = data["window_s"]
    assert isinstance(window, list) and len(window) == 2 and 0 <= window[0] < window[1], (
        f"{path}: `window_s` must be two ascending non-negative seconds, got {window!r}")
    rows: object = data["samples"]
    assert isinstance(rows, list) and rows and all(
        isinstance(r, dict) and set(r) == _ROW and isinstance(r["key"], int) for r in rows), (
        f"{path}: `samples` must list {{sample, key, loudness_lufs, trim_db}} for every sample, "
        f"its key a MIDI number")
    names: list[str] = [r["sample"] for r in rows]
    assert len(set(names)) == len(names), f"{path}: a sample is listed twice"
    record: RegulationRecord = regulation_record(
        source=data["source"], source_sha256=data["source_sha256"],
        window_s=(float(window[0]), float(window[1])), target=data["target"],
        keys={r["sample"]: r["key"] for r in rows},
        loudness={r["sample"]: float(r["loudness_lufs"]) for r in rows},
        rise=None if terms is None else Rise(rise_db=float(terms["rise_db"]), anchor_lufs=float(terms["anchor_lufs"])))
    edited: list[str] = [r["sample"] for r in rows if r["trim_db"] != record.trims_db[r["sample"]]]
    assert not edited, (
        f"{path}: the trims of {edited} are not what the {record.target} target makes of their "
        f"loudness: the record was edited by hand. A record is a measurement -- re-measure with "
        f"tools/regulate_sfz.py")
    return record


def disagreements(record: RegulationRecord, fresh: RegulationRecord) -> list[str]:
    """Every way a *fresh* measurement disagrees with *record*; empty when they agree."""
    out: list[str] = [f"{name} is {getattr(fresh, name)!r}, the record's {getattr(record, name)!r}"
                      for name in ("source", "source_sha256", "window_s", "target", "rise", "keys")
                      if getattr(fresh, name) != getattr(record, name)]
    if set(fresh.loudness_lufs) != set(record.loudness_lufs):
        return [*out, f"the patch plays {sorted(fresh.loudness_lufs)}, the record measured "
                      f"{sorted(record.loudness_lufs)}"]
    return [*out, *(f"{s} measures {v:.3f} LUFS, the record {record.loudness_lufs[s]:.3f}"
                    for s, v in fresh.loudness_lufs.items()
                    if abs(v - record.loudness_lufs[s]) > _AGREE_DB)]
